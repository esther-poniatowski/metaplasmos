"""
Public API helpers for the metaplasmos package.

This module exposes simple, stable entry points for common conversion workflows.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import partial
import os
from pathlib import Path
import stat
import tempfile
from typing import Any, Callable, Iterable, Mapping, TypeVar

from metaplasmos.config.params import OUTPUT_SUFFIXES, DocumentParams, SpecParams
from metaplasmos.conversion import (
    ConversionConfig,
    ConversionError,
    MarkdownToLaTeXConverter,
    OverwriteError,
    SelectionError,
    Transform,
)
from metaplasmos.conversion.config import merge_settings
from metaplasmos.conversion.engine import OutputFormat
from metaplasmos.conversion.exceptions import RecordError
from metaplasmos.conversion.records import RecordsReader, RenderedRecord, is_record
from metaplasmos.utils.io import load_yaml_spec

T = TypeVar("T")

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


# The arguments form the public signature; a change of their number breaks callers.
def convert_file(  # pylint: disable=too-many-arguments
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
    source = _read_source(input_path, settings, base_dir)
    if output_path is not None:
        check_overwrites([output_path], _source_inputs(input_path, source), force)
    converter = MarkdownToLaTeXConverter(config=conversion_config, transforms=transforms)
    text = _named_errors(
        input_path,
        source,
        lambda: converter.convert_string(
            source.markdown, overrides, to=to, literals=source.literals
        ),
    )

    if output_path is not None:
        output_path.write_text(text, encoding="utf-8")

    return text


# ---------------------------------------------------------------------------
# Spec-based batch conversion (Fix 2: decomposed into three layers)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class WriterOutputs:
    """Files that one writer writes for one document.

    Parameters
    ----------
    part_outputs : list[Path]
        Part files, in the order of the parts.
    auxiliary_outputs : list[Path]
        Title files of the parts.
    main_output : Path | None
        Main file, or ``None`` when the writer assembles none.
    """

    part_outputs: list[Path]
    auxiliary_outputs: list[Path]
    main_output: Path | None


@dataclass(frozen=True)
class DocumentResult:
    """Files that a spec build writes for one document, by writer in the order of its format."""

    outputs: dict[OutputFormat, WriterOutputs]


@dataclass(frozen=True)
class SpecResult:
    """Result of a spec-based batch conversion: the files of each document, in order."""

    documents: list[DocumentResult]


@dataclass(frozen=True)
class PlannedOutput:
    """One fully rendered file awaiting its filesystem write."""

    path: Path
    text: str


def convert_spec(spec_input: Path | dict[str, Any], *, force: bool = False) -> SpecResult:
    """
    Convert the documents of a YAML specification file (or pre-loaded dict).

    The spec is a job file: the paths written in it are relative to its own folder. Every file
    of every document is rendered and checked before the first one is written.

    Parameters
    ----------
    spec_input : Path | dict
        Either the path to a YAML spec file, or an already-loaded spec dict.
    force : bool
        Allow an output to overwrite an input of the run: a source, the template of a record,
        an assembly template or the spec itself.

    Returns
    -------
    SpecResult
        Paths of the part files, title files and main file that each writer of each document
        writes.

    Raises
    ------
    OverwriteError
        If an output resolves to an input of the run and ``force`` is ``False``; nothing is
        written.
    ConversionError
        If two outputs of the spec share a path; nothing is written.
    """
    if isinstance(spec_input, dict):
        spec = spec_input
        base_dir = None
    else:
        spec = load_yaml_spec(spec_input) or {}
        base_dir = Path(spec_input).resolve().parent
    params = SpecParams.from_spec(spec, base_dir=base_dir)

    planned: list[PlannedOutput] = []
    inputs: list[Path] = []
    documents: list[DocumentResult] = []
    for document in params.documents:
        outputs: dict[OutputFormat, WriterOutputs] = {}
        for writer in document.formats:
            part_outputs, auxiliary_outputs = _convert_parts(
                document, writer, params.base_dir, planned, inputs
            )
            main_output = _plan_main(document, writer, part_outputs, planned)
            outputs[writer] = WriterOutputs(part_outputs, auxiliary_outputs, main_output)
        inputs.extend(assembly.template for assembly in document.assemblies.values())
        documents.append(DocumentResult(outputs))
    _validate_unique_outputs(planned)
    if not isinstance(spec_input, dict):
        inputs.append(Path(spec_input))
    check_overwrites((output.path for output in planned), inputs, force)
    _write_outputs(planned)
    return SpecResult(documents=documents)


def _with_suffix(path: Path, writer: OutputFormat) -> Path:
    """Append the suffix of a writer to an output path, after any suffix that the path keeps."""
    return path.with_name(path.name + OUTPUT_SUFFIXES[writer])


def _convert_parts(
    document: DocumentParams,
    writer: OutputFormat,
    base_dir: Path | None,
    planned: list[PlannedOutput],
    inputs: list[Path],
) -> tuple[list[Path], list[Path]]:
    """Render every part and title file of a document with one writer, without writing.

    Parameters
    ----------
    document : DocumentParams
        Document whose parts are rendered.
    writer : OutputFormat
        Writer of the parts and of their title files.
    base_dir : Path | None
        Folder of the spec, against which a relative template of a record resolves.
    planned : list[PlannedOutput]
        Outputs of the run, to which the rendered files are appended.
    inputs : list[Path]
        Files read by the run, to which each source and the template of each record are
        appended.

    Returns
    -------
    tuple[list[Path], list[Path]]
        Part files, then title files, each with the suffix of the writer.
    """
    config = ConversionConfig.from_dict(document.settings)
    converter = MarkdownToLaTeXConverter(config=config)

    part_outputs: list[Path] = []
    auxiliary_outputs: list[Path] = []
    for part in document.parts:
        settings, part_converter = config, converter
        if part.settings:
            # The part merges into the settings of its document as written, before the defaults
            # fill the absent keys, so that a map of the part replaces the default map, as a map
            # of a document does.
            settings = ConversionConfig.from_dict(merge_settings(document.settings, part.settings))
            part_converter = MarkdownToLaTeXConverter(config=settings)
        source = _read_source(part.source, settings, base_dir)
        inputs.extend(_source_inputs(part.source, source))
        try:
            result = _named_errors(
                part.source,
                source,
                partial(
                    part_converter.convert_result,
                    source.markdown,
                    literals=source.literals,
                    selection=part.selection,
                    to=writer,
                ),
            )
        except SelectionError as error:
            raise SelectionError(f"{part.source}: {error}") from error
        output = _with_suffix(part.output, writer)
        planned.append(PlannedOutput(output, result.text))
        part_outputs.append(output)
        template = part.title.templates.get(writer) if part.title is not None else None
        if part.title is not None and template is not None:
            if result.first_heading is None:
                raise ConversionError(f"{part.source}: a declared title output requires a heading")
            try:
                title_text = template.format(title=result.first_heading)
            except (KeyError, ValueError) as error:
                raise ConversionError(f"{part.source}: invalid title template: {error}") from error
            title_output = _with_suffix(part.title.output, writer)
            planned.append(PlannedOutput(title_output, title_text))
            auxiliary_outputs.append(title_output)
    return part_outputs, auxiliary_outputs


def _read_source(path: Path, settings: ConversionConfig, base_dir: Path | None) -> RenderedRecord:
    """Return the Markdown of a source: the file itself, or a record rendered by its template.

    The key ``language`` of the settings selects the values of the wording slots of a record.
    """
    if is_record(path):
        return RecordsReader(settings.read, base_dir, settings.language).render(path)
    return RenderedRecord(markdown=path.read_text(encoding="utf-8"))


def _named_errors(path: Path, source: RenderedRecord, convert: Callable[[], T]) -> T:
    """Run a conversion, naming the record and its template in an error of the record.

    The checks of a declared lead-in run once the Markdown reader has read the rendered
    record, where the converter knows neither file.
    """
    try:
        return convert()
    except RecordError as error:
        if source.template is None:
            raise
        raise type(error)(f"{path}: template {source.template.name}: {error}") from error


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


def _plan_main(
    document: DocumentParams,
    writer: OutputFormat,
    part_outputs: list[Path],
    planned: list[PlannedOutput],
) -> Path | None:
    """Plan the main file that one writer assembles for a document, if its assembly is set.

    Parameters
    ----------
    document : DocumentParams
        Document whose main file is planned.
    writer : OutputFormat
        Writer of the main file, whose assembly inputs or embeds the part files.
    part_outputs : list[Path]
        Paths of the part files of the writer, in the order of the document.
    planned : list[PlannedOutput]
        Outputs of the run, to which the rendered main file is appended.

    Returns
    -------
    Path | None
        Path of the main file, or ``None`` when the writer has no assembly template.
    """
    assembly = document.assemblies.get(writer)
    if assembly is None or document.main_output is None:
        return None
    main_output = _with_suffix(document.main_output, writer)
    text = assembly.render(part_outputs, main_output, document.metadata)
    planned.append(PlannedOutput(main_output, text))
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
