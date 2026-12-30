"""
Public API helpers for the metaplasmos package.

This module exposes simple, stable entry points for common conversion workflows.
"""

from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path
import stat
import tempfile
from typing import Any, Iterable, Mapping

from metaplasmos.config.params import (
    DEFAULT_CALLOUT_BODY_FONT,
    DEFAULT_CALLOUT_TITLE_FONT,
    DEFAULT_DOCUMENT_FONT,
    SpecParams,
)
from metaplasmos.conversion import (
    ConversionConfig,
    ConversionError,
    MarkdownToLaTeXConverter,
    OverwriteError,
    SelectionError,
    Transform,
)
from metaplasmos.conversion.engine import OutputFormat
from metaplasmos.conversion.read_config import ReadConfig
from metaplasmos.conversion.records import RecordsReader, RenderedRecord, is_record
from metaplasmos.pipeline import AssemblyPlan, render_assembly
from metaplasmos.utils.io import load_yaml_spec

# ---------------------------------------------------------------------------
# String / file conversion (Fix 1: single authoritative path)
# ---------------------------------------------------------------------------


def convert_string(
    source: str,
    config: ConversionConfig | Mapping[str, object] | None = None,
    overrides: Mapping[str, object] | None = None,
    transforms: list[Transform] | None = None,
    to: OutputFormat = "latex",
) -> str:
    """
    Convert a Markdown string to LaTeX, or to Obsidian Markdown with ``to="markdown"``.

    This is the canonical public entry point. All other helpers ultimately
    delegate to :meth:`MarkdownToLaTeXConverter.convert_string`.
    """
    conversion_config = _coerce_config(config)
    converter = MarkdownToLaTeXConverter(config=conversion_config, transforms=transforms)
    return converter.convert_string(source, overrides, to=to)


def check_overwrites(outputs: Iterable[Path], inputs: Iterable[Path], force: bool = False) -> None:
    """
    Refuse an output that would overwrite an input of the conversion, unless ``force`` is set.

    A generated ``.tex`` file is derived and may be overwritten freely. An input, such as the
    Markdown source, a record, the template of a record, the spec, the template or a conversion
    config, cannot be regenerated.

    Raises
    ------
    OverwriteError
        If an output resolves to an input and ``force`` is ``False``; the message names the file.
    """
    if force:
        return
    protected = {path.resolve() for path in inputs}
    for output in outputs:
        if output.resolve() in protected:
            raise OverwriteError(
                f"refusing to overwrite the input {output}, which metaplasmos does not generate; "
                "pass --force to overwrite it"
            )


def convert_file(
    input_path: Path,
    output_path: Path | None = None,
    config: ConversionConfig | Mapping[str, object] | None = None,
    overrides: Mapping[str, object] | None = None,
    transforms: list[Transform] | None = None,
    *,
    force: bool = False,
    to: OutputFormat = "latex",
    base_dir: Path | None = None,
) -> str:
    """
    Convert a Markdown file or a YAML record to LaTeX, or to Obsidian Markdown.

    A file with the suffix ``.yml`` or ``.yaml`` is a record, which the template named for its
    contract in ``read.records.templates`` renders into Markdown.

    Parameters
    ----------
    base_dir : Path | None
        Folder against which a relative template path of ``read.records`` resolves, such as the
        folder of the configuration file; ``None`` keeps the path as written.

    Returns
    -------
    str
        Converted text.

    Raises
    ------
    OverwriteError
        If ``output_path`` is ``input_path`` or the template of the record, and ``force`` is
        ``False``.
    RecordError
        If the record or its template cannot be rendered.
    """
    conversion_config = _coerce_config(config)
    settings = conversion_config.with_overrides(overrides) if overrides else conversion_config
    source = _read_source(input_path, settings.read, base_dir)
    if output_path is not None:
        check_overwrites([output_path], _source_inputs(input_path, source), force)
    converter = MarkdownToLaTeXConverter(config=conversion_config, transforms=transforms)
    text = converter.convert_string(source.markdown, overrides, to=to, literals=source.literals)

    if output_path is not None:
        output_path.write_text(text, encoding="utf-8")

    return text


# ---------------------------------------------------------------------------
# Spec-based batch conversion (Fix 2: decomposed into three layers)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class SpecResult:
    """Result of a spec-based batch conversion."""

    chapter_outputs: list[Path]
    auxiliary_outputs: list[Path]
    main_output: Path | None


@dataclass(frozen=True)
class PlannedOutput:
    """One fully rendered file awaiting its filesystem write."""

    path: Path
    text: str


def convert_spec(spec_input: Path | dict[str, Any], *, force: bool = False) -> SpecResult:
    """
    Convert chapters from a YAML specification file (or pre-loaded dict).

    The spec is a job file: the paths written in it are relative to its own folder.

    Parameters
    ----------
    spec_input : Path | dict
        Either the path to a YAML spec file, or an already-loaded spec dict.
    force : bool
        Allow an output to overwrite an input of the run: a chapter source, the template or the
        spec itself.

    Returns
    -------
    SpecResult
        Paths of generated chapter files and, optionally, the assembled main file.

    Raises
    ------
    OverwriteError
        If an output resolves to an input of the run and ``force`` is ``False``; nothing is
        written.
    """
    if isinstance(spec_input, dict):
        spec = spec_input
        base_dir = None
    else:
        spec = load_yaml_spec(spec_input) or {}
        base_dir = Path(spec_input).resolve().parent
    params = SpecParams.from_spec(spec, base_dir=base_dir)

    planned, chapter_outputs, auxiliary_outputs, inputs = _convert_chapters(params)
    main_output = _plan_main(params, chapter_outputs, planned)
    _validate_unique_outputs(planned)
    if params.template_path is not None:
        inputs.append(params.template_path)
    if not isinstance(spec_input, dict):
        inputs.append(Path(spec_input))
    check_overwrites((output.path for output in planned), inputs, force)
    _write_outputs(planned)

    return SpecResult(
        chapter_outputs=chapter_outputs,
        auxiliary_outputs=auxiliary_outputs,
        main_output=main_output,
    )


def _convert_chapters(
    params: SpecParams,
) -> tuple[list[PlannedOutput], list[Path], list[Path], list[Path]]:
    """Render every chapter and title fragment without changing output files.

    Returns
    -------
    tuple[list[PlannedOutput], list[Path], list[Path], list[Path]]
        Planned outputs, chapter files, title files, and the files read: each chapter source and
        the template of each record.
    """
    config = ConversionConfig.from_dict(params.settings)
    converter = MarkdownToLaTeXConverter(config=config)

    planned: list[PlannedOutput] = []
    chapter_outputs: list[Path] = []
    auxiliary_outputs: list[Path] = []
    inputs: list[Path] = []
    for chapter in params.chapters:
        settings = config.with_overrides(chapter.settings) if chapter.settings else config
        source = _read_source(chapter.md_path, settings.read, params.base_dir)
        inputs.extend(_source_inputs(chapter.md_path, source))
        try:
            result = converter.convert_result(
                source.markdown, chapter.settings, source.literals, chapter.selection
            )
        except SelectionError as error:
            raise SelectionError(f"{chapter.md_path}: {error}") from error
        planned.append(PlannedOutput(chapter.tex_output, result.latex))
        chapter_outputs.append(chapter.tex_output)
        if chapter.title is not None:
            if result.first_heading is None:
                raise ConversionError(
                    f"{chapter.md_path}: a declared title output requires a heading"
                )
            try:
                title_text = chapter.title.template.format(title=result.first_heading)
            except (KeyError, ValueError) as error:
                raise ConversionError(
                    f"{chapter.md_path}: invalid title template: {error}"
                ) from error
            planned.append(PlannedOutput(chapter.title.output, title_text))
            auxiliary_outputs.append(chapter.title.output)
    return planned, chapter_outputs, auxiliary_outputs, inputs


def _read_source(path: Path, settings: ReadConfig, base_dir: Path | None) -> RenderedRecord:
    """Return the Markdown of a source: the file itself, or a record rendered by its template."""
    if is_record(path):
        return RecordsReader(settings, base_dir).render(path)
    return RenderedRecord(markdown=path.read_text(encoding="utf-8"))


def _source_inputs(path: Path, source: RenderedRecord) -> list[Path]:
    """Return the files that a source reads and that no output may overwrite."""
    return [path] if source.template is None else [path, source.template]


def _write_outputs(planned: list[PlannedOutput]) -> None:
    """Stage every output beside its target, then replace the declared files."""
    staged: list[tuple[Path, Path]] = []
    try:
        for output in planned:
            output.path.parent.mkdir(parents=True, exist_ok=True)
            output_mode = (
                stat.S_IMODE(output.path.stat().st_mode) if output.path.exists() else 0o644
            )
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=output.path.parent,
                prefix=f".{output.path.name}.",
                suffix=".tmp",
                delete=False,
            ) as handle:
                handle.write(output.text)
                os.chmod(handle.name, output_mode)
                staged.append((Path(handle.name), output.path))
        for temporary, target in staged:
            os.replace(temporary, target)
    finally:
        for temporary, _target in staged:
            temporary.unlink(missing_ok=True)


def _validate_unique_outputs(planned: list[PlannedOutput]) -> None:
    """Reject output plans whose declared targets overlap."""
    seen: set[Path] = set()
    for output in planned:
        target = output.path.resolve()
        if target in seen:
            raise ConversionError(f"duplicate output path: {output.path}")
        seen.add(target)


def _build_template_vars(params: SpecParams) -> dict[str, str]:
    """Layer 2: build template variables from spec params (pure).

    Font defaults are drawn from ``SpecParams`` field defaults rather than
    being hardcoded here (Fix 6).
    """
    document_font = params.document_font or DEFAULT_DOCUMENT_FONT
    callout_title_font = params.callout_title_font or DEFAULT_CALLOUT_TITLE_FONT
    callout_body_font = params.callout_body_font or DEFAULT_CALLOUT_BODY_FONT
    template_vars: dict[str, str] = {
        "document_font": document_font,
        "title": f"{{{params.title}}}" if params.title else "",
        "author": f"{{{params.author}}}" if params.author else "",
        "date": f"{{{params.date}}}" if params.date else "",
        "bibliography": params.bibliography or "",
        "callout_title_font": (
            f"\\renewcommand{{\\metaplasmoscallouttitlefont}}{{{callout_title_font}}}"
        ),
        "callout_body_font": (f"\\renewcommand{{\\metaplasmoscalloutbodyfont}}{{{callout_body_font}}}"),
    }
    template_vars.update({str(key): str(value) for key, value in params.template_vars.items()})
    return template_vars


def _plan_main(
    params: SpecParams,
    chapter_outputs: list[Path],
    planned: list[PlannedOutput],
) -> Path | None:
    """Plan the assembled main file from the chapters, if the spec names a template.

    Parameters
    ----------
    params : SpecParams
        Parameters of the batch conversion.
    chapter_outputs : list[Path]
        Paths of the chapter files, in the order of the document.
    planned : list[PlannedOutput]
        Outputs of the run, to which the rendered main file is appended.

    Returns
    -------
    Path | None
        Path of the main file, or ``None`` without a template.
    """
    if params.template_path is None:
        return None
    main_output = params.main_output or (params.output_dir / "main.tex")
    template_vars = _build_template_vars(params)
    plan = AssemblyPlan(
        output_dir=params.output_dir,
        chapter_outputs=chapter_outputs,
        template_path=params.template_path,
        main_output=main_output,
        template_vars=template_vars,
    )
    planned.append(PlannedOutput(main_output, render_assembly(plan)))
    return main_output


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------


def _coerce_config(
    config: ConversionConfig | Mapping[str, object] | None,
) -> ConversionConfig:
    """Return the conversion configuration that an instance, a mapping or ``None`` describes."""
    if config is None:
        return ConversionConfig()
    if isinstance(config, ConversionConfig):
        return config
    return ConversionConfig.from_dict(config)
