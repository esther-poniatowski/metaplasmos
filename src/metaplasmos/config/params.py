"""
Module= `metaplasmos.config.params`

Structured representations of specification parameters for the metaplasmos package.

A spec lists its documents, and each document lists its parts. A part converts one source,
whole or reduced to a selected heading, into one output file. The paths of the outputs are
written without a suffix, and each writer appends its own. The forms of each writer, such as the
template of a title file and the assembly of a main file, sit in the group ``write.<writer>`` of
the spec, of a document or of a part, and merge key by key in this order.

Notes
-----
All classes are implemented using the `attrs` library for conciseness, immutability, and built-in
type validation. Construction from raw dictionaries is supported via class methods.

See Also
--------
attrs. https://www.attrs.org/en/stable/
    Library for creating classes with automatic attribute management and validation.
"""
from pathlib import Path
from typing import Any, List, Mapping, TypeAlias, cast

import attr
from metaplasmos.config.exceptions import SpecValidationError
from metaplasmos.conversion._settings import deep_merge
from metaplasmos.conversion.config import merge_settings
from metaplasmos.conversion.engine import OutputFormat
from metaplasmos.conversion.latex_assembly import LaTeXAssembly
from metaplasmos.conversion.markdown_assembly import (
    MarkdownAssembly,
    embed_relpath,
    link_breaking_characters,
)
from metaplasmos.conversion.transforms import HeadingSelection
from metaplasmos.pipeline.templates import DocumentMetadata

Assembly: TypeAlias = LaTeXAssembly | MarkdownAssembly
"""Form of the main file of one writer."""

OUTPUT_SUFFIXES: Mapping[OutputFormat, str] = {"latex": ".tex", "markdown": ".md"}
"""Suffix that each writer appends to the path of an output, by writer."""

WRITERS: tuple[OutputFormat, ...] = tuple(OUTPUT_SUFFIXES)
"""Writers that the key ``format`` of a document may name."""

DEFAULT_FORMAT: tuple[OutputFormat, ...] = ("latex",)
"""Writers of a document without ``format``."""

DEFAULT_MAIN_OUTPUT = "main"
"""Path of the main file of a document without ``main_output``, inside its output folder."""

LATEX_ASSEMBLY_KEYS = frozenset(
    {
        "template",
        "template_vars",
        "bibliography",
        "document_font",
        "callout_title_font",
        "callout_body_font",
    }
)
"""Keys of the group ``write.latex.assembly``, which only the main LaTeX file uses."""

MARKDOWN_ASSEMBLY_KEYS = frozenset({"template", "template_vars"})
"""Keys of the group ``write.markdown.assembly``, which only the main Markdown note uses."""

TITLE_FILE_KEYS = frozenset({"template"})
"""Keys of the group ``write.<writer>.title_file``, which only the title file of a part uses."""

SPEC_KEYS = frozenset({"output_dir", "read", "write", "language", "documents"})
DOCUMENT_KEYS = frozenset(
    {
        "output_dir",
        "format",
        "title",
        "author",
        "date",
        "main_output",
        "read",
        "write",
        "language",
        "parts",
    }
)
PART_KEYS = frozenset(
    {"file", "output", "title_output", "select", "read", "write", "language"}
)

_FORMER_SPEC_KEYS = frozenset({"chapters", "title", "author", "date"})
"""Top-level keys of the format before the list of documents."""


@attr.s(auto_attribs=True, frozen=True)
class TitleOutput:
    """
    Title file of a part, which holds the first heading of the part.

    Parameters
    ----------
    output : Path
        Path of the title file without the suffix of a writer.
    templates : Mapping[str, str]
        Template of each writer of the document that writes the title file, from its group
        ``write.<writer>.title_file``, in which ``{title}`` stands for the first heading of the
        part written by that writer.
    """

    output: Path
    templates: Mapping[str, str]


@attr.s(auto_attribs=True, frozen=True)
class Part:
    """
    One source of a document, whole or selected, converted into one output file.

    Parameters
    ----------
    source : Path
        Path of the source: a Markdown file, or a YAML record.
    output : Path
        Path of the output without the suffix of a writer.
    settings : dict
        Overrides of the reader and writer settings for this part: its blocks ``read`` and
        ``write``, without the forms of the writers.
    title : TitleOutput | None
        Title file of the part, or ``None`` without ``title_output``.
    selection : HeadingSelection | None
        Heading of the source that the part keeps with its subtree, from the key ``select``;
        ``None`` keeps the whole source.
    """

    source: Path
    output: Path
    settings: dict
    title: TitleOutput | None
    selection: HeadingSelection | None = None

    @classmethod
    def from_dict(
        cls,
        part_dict: dict,
        output_dir: Path,
        *,
        base_dir: Path | None = None,
        forms: Mapping[str, Any] | None = None,
        formats: tuple[OutputFormat, ...] = DEFAULT_FORMAT,
    ) -> "Part":
        """
        Create a part from its entry in the list ``parts`` of a document.

        Parameters
        ----------
        part_dict : dict
            Entry of the part in the specification.
        output_dir : Path
            Output folder of the document.
        base_dir : Path | None
            Folder of the specification, against which a relative source resolves.
        forms : Mapping[str, Any] | None
            Forms of each writer that the document gives its parts, by writer and group, before
            the forms of the part override them.
        formats : tuple[OutputFormat, ...]
            Writers of the document, whose title templates the part uses.

        Returns
        -------
        Part
            Fully initialized part.

        Raises
        ------
        ~metaplasmos.config.exceptions.SpecValidationError
            If the entry holds an unknown key, lacks its source, writes an output path with
            the suffix of a writer, or declares a title file without a title template.
        """
        if not isinstance(part_dict, dict):
            raise SpecValidationError("Part entries must be dictionaries.")
        if "file" not in part_dict or not isinstance(part_dict["file"], str):
            raise SpecValidationError("Each part requires a string 'file' path.")
        unknown = sorted(key for key in part_dict if key not in PART_KEYS)
        if unknown:
            raise SpecValidationError(f"Unknown part key(s): {', '.join(unknown)}")

        source_ref = Path(part_dict["file"])
        settings, part_forms = _split_forms(_settings_blocks(part_dict, "Part"), "part")
        for writer, groups in part_forms.items():
            if "assembly" in groups:
                raise SpecValidationError(
                    f"write.{writer}.assembly belongs to a spec or a document, not to a part."
                )
        output_ref = _output_ref(part_dict, "output")
        output = (
            _resolve_output_path(output_ref, output_dir)
            if output_ref is not None
            else output_dir / _default_output_relpath(source_ref)
        )
        merged_forms = deep_merge(forms or {}, part_forms)
        return cls(
            source=_resolve_spec_path(source_ref, base_dir),
            output=output,
            settings=settings,
            title=_title_output(part_dict, output_dir, merged_forms, formats),
            selection=_selection(part_dict.get("select")),
        )


@attr.s(auto_attribs=True, frozen=True)
class DocumentParams:
    """
    One document of a spec: its parts, its settings, its metadata and its main file.

    Parameters
    ----------
    output_dir : Path
        Output folder of the document, by default the output folder of the spec.
    parts : List[Part]
        Parts of the document, in their order.
    settings : dict
        Reader and writer settings of every part: the blocks ``read`` and ``write`` of the
        spec, overridden key by key by those of the document, without the forms of the writers.
    formats : tuple[OutputFormat, ...]
        Writers of the document, from the key ``format``, in their order; each writes every
        part.
    main_output : Path | None
        Path of the main file of each assembling writer, without its suffix; ``None`` when no
        writer of the format has an assembly template.
    assemblies : Mapping[OutputFormat, Assembly]
        Form of the main file of each writer of the format whose group ``assembly`` sets a
        template, in the order of the format.
    title : str | None
        Title of the document, written into the main file of each writer.
    author : str | None
        Author of the document, written into the main file of each writer.
    date : str | None
        Date of the document, written into the main file of each writer.
    """

    output_dir: Path
    parts: List[Part]
    settings: dict
    formats: tuple[OutputFormat, ...]
    main_output: Path | None
    assemblies: Mapping[OutputFormat, Assembly]
    title: str | None
    author: str | None
    date: str | None

    @property
    def metadata(self) -> DocumentMetadata:
        """Title, author and date of the document, as the main file of each writer takes them."""
        return DocumentMetadata(title=self.title, author=self.author, date=self.date)

    @classmethod
    def from_dict(
        cls,
        document_dict: dict,
        *,
        output_dir: Path,
        settings: dict,
        forms: Mapping[str, Any],
        base_dir: Path | None = None,
    ) -> "DocumentParams":
        """
        Create a document from its entry in the list ``documents`` of a spec.

        Parameters
        ----------
        document_dict : dict
            Entry of the document in the specification.
        output_dir : Path
            Output folder of the spec, which a document without ``output_dir`` takes.
        settings : dict
            Blocks ``read`` and ``write`` of the spec, without the forms of the writers.
        forms : Mapping[str, Any]
            Forms of each writer at the spec level, by writer and group.
        base_dir : Path | None
            Folder of the specification, against which a relative path resolves.

        Returns
        -------
        DocumentParams
            Fully initialized document.

        Raises
        ------
        ~metaplasmos.config.exceptions.SpecValidationError
            If the entry holds an unknown key, lacks its list ``parts``, holds a value of a
            wrong type, or names a main file without an assembly template of its format.
        """
        if not isinstance(document_dict, dict):
            raise SpecValidationError("Document entries must be dictionaries.")
        unknown = sorted(key for key in document_dict if key not in DOCUMENT_KEYS)
        if unknown:
            raise SpecValidationError(f"Unknown document key(s): {', '.join(unknown)}")
        if "parts" not in document_dict:
            raise SpecValidationError("Each document requires a list 'parts'.")
        output_dir_raw = document_dict.get("output_dir")
        if output_dir_raw is not None:
            if not isinstance(output_dir_raw, str):
                raise SpecValidationError("Document output_dir must be a string.")
            output_dir = _resolve_spec_path(Path(output_dir_raw), base_dir)
        own_settings, own_forms = _split_forms(
            _settings_blocks(document_dict, "Document"), "document"
        )
        document_forms = deep_merge(forms, own_forms)
        formats = _formats(document_dict.get("format"))
        # A writer outside the format ignores its forms, so an assembly set for other
        # documents gives this document no main file of that writer.
        assemblies = {
            writer: assembly
            for writer in formats
            if (assembly := _assembly(writer, document_forms.get(writer, {}), base_dir))
            is not None
        }
        main_ref = _output_ref(document_dict, "main_output")
        if main_ref is not None and not assemblies:
            raise SpecValidationError(
                "Document main_output requires the assembly template of a writer of its format."
            )
        main_output = None
        if assemblies:
            main_output = _resolve_output_path(main_ref or Path(DEFAULT_MAIN_OUTPUT), output_dir)
        values = {
            "title": document_dict.get("title"),
            "author": document_dict.get("author"),
            "date": document_dict.get("date"),
        }
        for label, value in values.items():
            if value is not None and not isinstance(value, str):
                raise SpecValidationError(f"{label} must be a string.")
        parts_raw = document_dict["parts"]
        if not isinstance(parts_raw, list):
            raise SpecValidationError("parts must be a list.")
        parts = [
            Part.from_dict(
                part, output_dir, base_dir=base_dir, forms=document_forms, formats=formats
            )
            for part in parts_raw
        ]
        if "markdown" in assemblies and main_output is not None:
            _check_embeddable(parts, main_output)
        return cls(
            output_dir=output_dir,
            parts=parts,
            settings=merge_settings(settings, own_settings),
            formats=formats,
            main_output=main_output,
            assemblies=assemblies,
            **values,
        )


@attr.s(auto_attribs=True, frozen=True)
class SpecParams:
    """
    Structured representation of a YAML specification file.

    Parameters
    ----------
    output_dir : Path
        Output folder of the spec, which each document without its own takes.
    documents : List[DocumentParams]
        Documents of the spec, in their order.
    base_dir : Path | None
        Folder of the specification, against which a relative path of a setting resolves, such
        as a template of ``read.records``; ``None`` keeps such a path as written.
    """

    output_dir: Path
    documents: List[DocumentParams]
    base_dir: Path | None = None

    @classmethod
    def from_spec(cls, spec: dict, *, base_dir: Path | None = None) -> "SpecParams":
        """
        Create a SpecParams object from a YAML specification.

        Parameters
        ----------
        spec : dict
            Dictionary loaded from the YAML specification file.
        base_dir : Path | None
            Folder of the specification.

        Returns
        -------
        SpecParams
            Fully initialized specification object.

        Raises
        ------
        ~metaplasmos.config.exceptions.SpecValidationError
            If the spec is of the former format, or holds an unknown key or an invalid value.
        """
        if not isinstance(spec, dict):
            raise SpecValidationError("Spec must be a dictionary.")
        unknown_keys = sorted(key for key in spec if key not in SPEC_KEYS)
        if unknown_keys and "documents" not in spec and _FORMER_SPEC_KEYS & set(spec):
            raise SpecValidationError(
                f"Unknown spec key(s): {', '.join(unknown_keys)}. A spec of a former format "
                "holds them; the script scripts/migrate_spec.py rewrites it into a list "
                "'documents'."
            )
        if unknown_keys:
            raise SpecValidationError(f"Unknown spec key(s): {', '.join(unknown_keys)}")

        output_dir_raw = spec.get("output_dir", "./tex")
        if not isinstance(output_dir_raw, str):
            raise SpecValidationError("output_dir must be a string.")
        output_dir = _resolve_spec_path(Path(output_dir_raw), base_dir)
        settings, forms = _split_forms(_settings_blocks(spec, "Spec"), "spec")
        documents_raw = spec.get("documents", [])
        if not isinstance(documents_raw, list):
            raise SpecValidationError("documents must be a list.")
        documents = [
            DocumentParams.from_dict(
                document,
                output_dir=output_dir,
                settings=settings,
                forms=forms,
                base_dir=base_dir,
            )
            for document in documents_raw
        ]
        return cls(output_dir=output_dir, documents=documents, base_dir=base_dir)


_FORM_GROUPS: Mapping[str, Mapping[str, frozenset[str]]] = {
    "latex": {"assembly": LATEX_ASSEMBLY_KEYS, "title_file": TITLE_FILE_KEYS},
    "markdown": {"assembly": MARKDOWN_ASSEMBLY_KEYS, "title_file": TITLE_FILE_KEYS},
}
"""Groups of ``write.<writer>`` that hold the forms of each writer, with their keys."""


def _split_forms(settings: dict, owner: str) -> tuple[dict, dict]:
    """Remove the forms of the writers from the settings of an owner and return both.

    The forms describe the files that a spec writes beside the parts, so the conversion
    settings of a part never see them.

    Returns
    -------
    tuple[dict, dict]
        The settings without the forms, then the forms by writer and group name.

    Raises
    ------
    SpecValidationError
        If a group of forms is not a mapping or holds an unknown key.
    """
    write = settings.get("write")
    if not isinstance(write, dict):
        return settings, {}
    new_write = dict(write)
    forms: dict[str, dict[str, dict]] = {}
    for writer, groups in _FORM_GROUPS.items():
        block = write.get(writer)
        if not isinstance(block, dict) or not any(group in block for group in groups):
            continue
        block = dict(block)
        for group, keys in groups.items():
            if group not in block:
                continue
            values = block.pop(group) or {}
            if not isinstance(values, dict):
                raise SpecValidationError(f"write.{writer}.{group} must be a dictionary.")
            unknown = sorted(key for key in values if key not in keys)
            if unknown:
                hint = "; main_output is a key of the document" if "main_output" in unknown else ""
                raise SpecValidationError(
                    f"Unknown {owner} write.{writer}.{group} key(s): {', '.join(unknown)}{hint}"
                )
            forms.setdefault(writer, {})[group] = values
        new_write[writer] = block
    return {**settings, "write": new_write}, forms


def _check_embeddable(parts: List[Part], main_output: Path) -> None:
    """Check that the main Markdown note can embed every part of its document.

    Raises
    ------
    SpecValidationError
        If the path of a part relative to the main note holds a character that no link of
        Obsidian reaches, such as ``#``.
    """
    suffix = OUTPUT_SUFFIXES["markdown"]
    main_note = main_output.with_name(main_output.name + suffix)
    for part in parts:
        relative = embed_relpath(part.output.with_name(part.output.name + suffix), main_note)
        unreachable = link_breaking_characters(relative)
        if unreachable:
            raise SpecValidationError(
                f"Part output {relative.as_posix()!r} holds {' '.join(unreachable)}, which no "
                "embed of the main Markdown note reaches; rename the output."
            )


def _assembly(
    writer: OutputFormat, forms: Mapping[str, Any], base_dir: Path | None
) -> Assembly | None:
    """Read the group ``write.<writer>.assembly`` of a document into the form of its main file.

    Returns
    -------
    Assembly | None
        Form of the main file of the writer, or ``None`` when the group sets no template.

    Raises
    ------
    SpecValidationError
        If the template is not a string path to an existing file, or a value has a wrong type.
    """
    group = forms.get("assembly", {})
    template_raw = group.get("template")
    if template_raw is None:
        return None
    prefix = f"write.{writer}.assembly"
    if not isinstance(template_raw, str):
        raise SpecValidationError(f"{prefix}.template must be a string path.")
    template = _resolve_spec_path(Path(template_raw), base_dir)
    if not template.exists():
        raise SpecValidationError(f"{prefix}.template not found: {template}")
    template_vars = group.get("template_vars")
    if template_vars is None:
        template_vars = {}
    if not isinstance(template_vars, dict):
        raise SpecValidationError(f"{prefix}.template_vars must be a dictionary.")
    variables = {str(key): str(value) for key, value in template_vars.items()}
    if writer == "markdown":
        return MarkdownAssembly(template=template, template_vars=variables)
    bibliography = group.get("bibliography")
    if isinstance(bibliography, list):
        bibliography = "\n".join(str(item) for item in bibliography)
    if bibliography is not None and not isinstance(bibliography, str):
        raise SpecValidationError(f"{prefix}.bibliography must be a string or list of strings.")
    fonts = {
        key: group[key]
        for key in ("document_font", "callout_title_font", "callout_body_font")
        if group.get(key) is not None
    }
    for key, value in fonts.items():
        if not isinstance(value, str):
            raise SpecValidationError(f"{prefix}.{key} must be a string.")
    return LaTeXAssembly(
        template=template, template_vars=variables, bibliography=bibliography or "", **fonts
    )


def _formats(value: object) -> tuple[OutputFormat, ...]:
    """Read the key ``format`` of a document: one writer, or a list of distinct writers.

    Raises
    ------
    SpecValidationError
        If the value names no writer, an unknown writer, or one writer twice.
    """
    if value is None:
        return DEFAULT_FORMAT
    names = [value] if isinstance(value, str) else value
    if not isinstance(names, list) or not names or not all(isinstance(n, str) for n in names):
        raise SpecValidationError(
            f"Document format must be a writer or a non-empty list among {', '.join(WRITERS)}."
        )
    unknown = sorted({name for name in names if name not in WRITERS})
    if unknown:
        raise SpecValidationError(
            f"Unknown document format(s): {', '.join(unknown)}; the writers are "
            f"{', '.join(WRITERS)}."
        )
    if len(set(names)) != len(names):
        raise SpecValidationError("Document format names a writer twice.")
    # Every name is checked against WRITERS above, so each one is an OutputFormat.
    return cast(tuple[OutputFormat, ...], tuple(names))


def _title_output(
    part_dict: dict,
    output_dir: Path,
    forms: Mapping[str, Any],
    formats: tuple[OutputFormat, ...],
) -> TitleOutput | None:
    """Read the title file of a part: its path, and the template of each writer that sets one.

    A writer of the format without a title template writes no title file for the part.

    Raises
    ------
    SpecValidationError
        If the part declares ``title_output`` and no writer of its format has a title
        template, or if a template is not a string with the ``{title}`` placeholder.
    """
    title_ref = _output_ref(part_dict, "title_output")
    if title_ref is None:
        return None
    templates: dict[str, str] = {}
    for writer in formats:
        template = forms.get(writer, {}).get("title_file", {}).get("template")
        if template is None:
            continue
        group = f"write.{writer}.title_file.template"
        if not isinstance(template, str):
            raise SpecValidationError(f"{group} must be a string.")
        if "{title}" not in template:
            raise SpecValidationError(f"{group} must contain the {{title}} placeholder.")
        templates[writer] = template
    if not templates:
        groups = " or ".join(f"write.{writer}.title_file" for writer in formats)
        raise SpecValidationError(f"Part title_output requires the template of {groups}.")
    return TitleOutput(output=_resolve_output_path(title_ref, output_dir), templates=templates)


def _output_ref(data: dict, key: str) -> Path | None:
    """Read an output path of a spec, written without the suffix of a writer.

    Raises
    ------
    SpecValidationError
        If the path is not a string, or ends with the suffix that a writer appends.
    """
    value = data.get(key)
    if value is None:
        return None
    if not isinstance(value, str):
        raise SpecValidationError(f"{key} must be a string path.")
    path = Path(value)
    if path.suffix in OUTPUT_SUFFIXES.values():
        raise SpecValidationError(
            f"{key} {value!r} is written without the suffix {path.suffix!r}, "
            "which the writer appends."
        )
    return path


def _selection(data: object) -> HeadingSelection | None:
    """Read the key ``select`` of a part: a heading path and the level of the heading.

    Raises
    ------
    SpecValidationError
        If the key is not a mapping, holds an unknown key, joins an empty heading text, or
        gives a level other than a positive integer or ``source``.
    """
    if data is None:
        return None
    if not isinstance(data, dict):
        raise SpecValidationError("Part select must be a mapping.")
    unknown = sorted(key for key in data if key not in {"heading", "level"})
    if unknown:
        raise SpecValidationError(f"Unknown part select key(s): {', '.join(unknown)}")
    heading = data.get("heading")
    if not isinstance(heading, str):
        raise SpecValidationError("Part select requires a string 'heading' path.")
    path = tuple(text.strip() for text in heading.split("#"))
    if not all(path):
        raise SpecValidationError(
            f"Part select heading {heading!r} joins an empty heading text with '#'."
        )
    level = data.get("level", 1)
    if level == "source":
        return HeadingSelection(path=path, level=None)
    if isinstance(level, bool) or not isinstance(level, int) or level < 1:
        raise SpecValidationError("Part select level must be a positive integer or 'source'.")
    return HeadingSelection(path=path, level=level)


def _settings_blocks(data: dict, owner: str) -> dict:
    """Return the blocks ``read`` and ``write`` and the key ``language`` of an owner, when present.

    Raises
    ------
    SpecValidationError
        If a block is not a mapping, or if ``language`` is not a string.
    """
    settings: dict = {}
    for block in ("read", "write"):
        value = data.get(block)
        if value is None:
            continue
        if not isinstance(value, dict):
            raise SpecValidationError(f"{owner} block '{block}' must be a dictionary.")
        settings[block] = value
    if "language" in data:
        language = data["language"]
        if language is not None and not isinstance(language, str):
            raise SpecValidationError(f"{owner} key 'language' must be a language tag.")
        settings["language"] = language  # null clears the language of a higher level
    return settings


def _resolve_spec_path(path: Path, base_dir: Path | None) -> Path:
    """Resolve a relative path of a spec against the folder of the spec, if it is known."""
    if path.is_absolute() or base_dir is None:
        return path
    return (base_dir / path).resolve()


def _resolve_output_path(path: Path, output_dir: Path) -> Path:
    """Place a relative path in the output folder, and keep an absolute path."""
    if path.is_absolute():
        return path
    return output_dir / path


def _default_output_relpath(source_ref: Path) -> Path:
    """Derive the output path of a part without a declared output, without a suffix.

    A relative source keeps its folders. An absolute source keeps its file name only.
    """
    if source_ref.is_absolute():
        return Path(source_ref.name).with_suffix("")
    return source_ref.with_suffix("")
