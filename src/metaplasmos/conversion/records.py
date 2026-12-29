"""Reader of YAML records: a record and its template become Markdown for the Markdown reader.

A producer owns its records and their schema; a consumer names, in ``read.records.templates``,
the template of each type of record, by the contract that the record names in ``_schema``. The
template renders the record into Markdown with Jinja, and the Markdown reader reads the result.
The reader holds no knowledge of any schema of a record.

The template contract ``metaplasmos:record-template@1`` gives a template one variable,
``record``, the parsed YAML mapping, whose fields a template reads as ``record.<name>``, and four
filters:

- ``escape_markdown`` makes a value read as literal text, whatever characters it holds;
- ``heading(level)`` writes a value as a heading at a level of the model;
- ``shift_headings(n)`` lowers by ``n`` levels every heading of a Markdown value;
- ``bullet_list`` writes each item of a sequence as a list item.

Each template opens with the comment ``{# metaplasmos:record-template@1 #}``.

The dialect of the Markdown reader keeps some escapes as raw TeX, such as ``\\[`` and ``\\\\``,
so no Markdown escape makes every character literal. ``escape_markdown`` therefore writes one
private-use character of plane 16 in place of each value, and :func:`restore_literals` replaces
each such character by a literal text node once the Markdown reader has built the model.
"""

from __future__ import annotations

from dataclasses import dataclass, fields, is_dataclass, replace
from importlib.resources import files
from pathlib import Path
import re
from typing import Any, Callable, Mapping, Sequence
from urllib.parse import unquote

from jinja2 import FileSystemLoader, StrictUndefined, TemplateError
from jinja2.sandbox import SandboxedEnvironment
import yaml

from .exceptions import ConversionError
from .labels import slugify
from .nodes import Document, Link, Section, Text, WikiLink
from .read_config import ReadConfig, TemplateSource

TEMPLATE_CONTRACT = "metaplasmos:record-template@1"
"""Contract of the variables and filters that a template of a record may use."""

RECORD_SUFFIXES = frozenset({".yml", ".yaml"})
"""File suffixes of the sources that the reader of records reads instead of the Markdown reader."""

MAX_HEADING_LEVEL = 6
"""Deepest heading that Markdown writes with ``#`` signs."""

# Plane 16 lies outside the markers of the inline reader, which uses U+E001, U+E002 and plane 15.
_MARKER_BASE = 0x100000
_MARKER_LAST = 0x10FFFD
_MARKER = re.compile("[\U00100000-\U0010fffd]")
_DECLARATION = re.compile(r"\A\s*\{#-?\s*(\S+?)\s*-?#\}")
_HEADING = re.compile(r"^(#{1,6})(?=[ \t]|$)")
_FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")


class RecordError(ConversionError):
    """Raised when a record, its template or the rendering of the record fails."""


class _RecordEnvironment(SandboxedEnvironment):
    """Sandboxed environment in which ``mapping.<name>`` reads the field of that name first.

    Jinja reads an attribute before an item, so ``record.items`` would return the method of the
    mapping instead of a field ``items``. The fields hold parsed YAML data, which exposes no
    attribute to the sandbox.
    """

    def getattr(self, obj: Any, attribute: str) -> Any:
        if isinstance(obj, Mapping) and attribute in obj:
            return obj[attribute]
        return super().getattr(obj, attribute)


@dataclass(frozen=True)
class RenderedRecord:
    """Markdown rendered from a record, with the values that stand behind its markers.

    Parameters
    ----------
    markdown : str
        Markdown for the Markdown reader.
    literals : tuple[str, ...]
        Value of each marker that ``escape_markdown`` wrote, in the order of the markers.
    template : Path | None
        File of the template, from a path or from a package, or ``None`` for a source that is
        no record; an output must not overwrite it.
    """

    markdown: str
    literals: tuple[str, ...] = ()
    template: Path | None = None


def is_record(path: Path) -> bool:
    """Return whether the reader of records reads the file, by its suffix.

    Examples
    --------
    >>> is_record(Path("round.yml")), is_record(Path("notes.md"))
    (True, False)
    """
    return path.suffix.lower() in RECORD_SUFFIXES


class RecordsReader:
    """Render YAML records into Markdown through the templates of ``read.records``.

    Parameters
    ----------
    settings : ReadConfig
        Settings of the readers; the filters read its headings, and its group ``records``
        names the templates.
    base_dir : Path | None
        Folder against which a relative template path resolves, such as the folder of the
        specification; ``None`` keeps the path as written.
    """

    def __init__(self, settings: ReadConfig, base_dir: Path | None = None) -> None:
        self._settings = settings
        self._base_dir = base_dir

    def render(self, path: Path) -> RenderedRecord:
        """Render the record of a file into Markdown with the template of its contract.

        Raises
        ------
        RecordError
            If the file holds no mapping with a string ``_schema``, if no template is named for
            its contract, if the template does not declare the template contract, or if the
            rendering fails.
        """
        record = self._load(path)
        _reject_markers(record, f"{path}: the record")
        contract = record["_schema"]
        source = self._settings.records.templates.get(contract)
        if source is None:
            raise RecordError(
                f"{path}: no template for the contract {contract!r} in read.records.templates"
            )
        folder, name, template_file = self._locate(source, path)
        literals: list[str] = []
        environment = self._environment(folder, literals)
        try:
            text = environment.loader.get_source(environment, name)[0]  # type: ignore[union-attr]
            _check_declaration(text, name)
            _reject_markers(text, f"template {name}")
            markdown = environment.get_template(name).render(record=record)
        except RecordError as error:
            raise RecordError(f"{path}: {error}") from error
        except (TemplateError, TypeError, ValueError) as error:
            raise RecordError(f"{path}: template {name}: {error}") from error
        _check_markers(markdown, len(literals), path)
        return RenderedRecord(markdown=markdown, literals=tuple(literals), template=template_file)

    def _load(self, path: Path) -> dict[str, Any]:
        """Read a record: a mapping that names its contract in ``_schema``."""
        try:
            record = yaml.safe_load(path.read_text(encoding="utf-8"))
        except yaml.YAMLError as error:
            raise RecordError(f"{path}: invalid YAML: {error}") from error
        if not isinstance(record, dict):
            raise RecordError(f"{path}: a record is a YAML mapping")
        if not isinstance(record.get("_schema"), str):
            raise RecordError(f"{path}: a record names its contract in a string _schema")
        return record

    def _locate(self, source: TemplateSource, record_path: Path) -> tuple[Path, str, Path]:
        """Return the folder of a template, its name in that folder and its file."""
        if source.package is None:
            template = Path(source.path)
            if not template.is_absolute() and self._base_dir is not None:
                template = self._base_dir / template
            template = template.resolve()
            if not template.is_file():
                raise RecordError(f"{record_path}: template not found: {template}")
            return template.parent, template.name, template
        try:
            root = files(source.package)
        except ModuleNotFoundError as error:
            raise RecordError(
                f"{record_path}: package {source.package!r} of a template is not installed"
            ) from error
        if not isinstance(root, Path):
            raise RecordError(
                f"{record_path}: package {source.package!r} is not a folder on disk, so its "
                "templates cannot be read"
            )
        template = root.joinpath(source.path)
        if not template.is_file():
            raise RecordError(
                f"{record_path}: template {source.path!r} not found in package {source.package!r}"
            )
        return template.parent, template.name, template

    def _environment(self, folder: Path, literals: list[str]) -> SandboxedEnvironment:
        """Return a sandboxed environment with the filters of the template contract."""
        environment = _RecordEnvironment(
            loader=FileSystemLoader(folder),
            undefined=StrictUndefined,
            autoescape=False,
            keep_trailing_newline=True,
        )
        filters: dict[str, Callable[..., str]] = {
            "escape_markdown": lambda value: _escape(value, literals),
            "heading": lambda value, level: _heading(
                value, level, self._settings.headings.anchor_level
            ),
            "shift_headings": _shift_headings,
            "bullet_list": _bullet_list,
        }
        environment.filters.update(filters)
        return environment


def restore_literals(
    document: Document, literals: Sequence[str], settings: ReadConfig
) -> Document:
    """Replace each marker of ``escape_markdown`` by its value, read as literal text.

    A text node that holds markers becomes the text before each marker, a literal text node
    with the value, and the text after it. A marker in any other text of the model becomes its
    value. A heading, a link to a heading and a wikilink whose text held a marker take the
    identifier that the Markdown reader derives from the restored text.

    Parameters
    ----------
    document : Document
        Model that the Markdown reader built from a rendered record.
    literals : Sequence[str]
        Value of each marker, as :class:`RenderedRecord` holds them.
    settings : ReadConfig
        Settings of the readers, whose separators the derived identifiers use.

    Returns
    -------
    Document
        Model without markers.
    """
    if not literals:
        return document
    restored = _restore(document, tuple(literals), settings)
    assert isinstance(restored, Document)
    return restored


def _restore(value: Any, literals: tuple[str, ...], settings: ReadConfig) -> Any:
    """Restore the markers inside one value of the model, at any depth."""
    if isinstance(value, str):
        return _substitute(value, literals)
    if isinstance(value, Text):
        if not _MARKER.search(value.text):
            return value
        return Text(_substitute(value.text, literals), literal=True)
    if isinstance(value, (list, tuple)):
        items: list[Any] = []
        for item in value:
            if isinstance(item, Text) and _MARKER.search(item.text):
                items.extend(_split_text(item, literals))
            else:
                items.append(_restore(item, literals, settings))
        return items if isinstance(value, list) else tuple(items)
    if isinstance(value, Mapping):
        return {key: _restore(item, literals, settings) for key, item in value.items()}
    if is_dataclass(value) and not isinstance(value, type):
        changes = {
            item.name: _restore(getattr(value, item.name), literals, settings)
            for item in fields(value)
        }
        changes.update(_identifiers(value, changes, settings))
        return replace(value, **changes)
    return value


def _identifiers(node: Any, changes: Mapping[str, Any], settings: ReadConfig) -> dict[str, Any]:
    """Return the identifiers that the Markdown reader derives from the restored text of a node.

    The derivations follow those of the inline reader: a heading and a link to ``#heading`` take
    the separator of ``read.labels``, and a wikilink takes that of ``read.wiki_links``.
    """
    labels = settings.labels.label_separator
    if isinstance(node, Section) and _MARKER.search(node.text):
        return {"identifier": slugify(changes["text"], labels)}
    if isinstance(node, Link) and node.url.startswith("#") and _MARKER.search(node.url):
        return {"identifier": slugify(unquote(changes["url"][1:]), labels)}
    if isinstance(node, WikiLink) and _MARKER.search(node.target):
        return {"identifier": slugify(changes["target"], settings.wiki_links.label_separator)}
    return {}


def _split_text(node: Text, literals: tuple[str, ...]) -> list[Text]:
    """Split a text node at its markers into its own texts and literal values."""
    parts: list[Text] = []
    position = 0
    for match in _MARKER.finditer(node.text):
        if match.start() > position:
            parts.append(Text(node.text[position : match.start()], literal=node.literal))
        parts.append(Text(literals[ord(match.group(0)) - _MARKER_BASE], literal=True))
        position = match.end()
    if position < len(node.text):
        parts.append(Text(node.text[position:], literal=node.literal))
    return parts


def _substitute(text: str, literals: tuple[str, ...]) -> str:
    """Replace each marker of a string by its value."""
    return _MARKER.sub(lambda match: literals[ord(match.group(0)) - _MARKER_BASE], text)


def _check_declaration(text: str, name: str) -> None:
    """Require the comment that declares the template contract at the start of a template."""
    match = _DECLARATION.match(text)
    if match is None:
        raise RecordError(
            f"template {name} must open with the comment {{# {TEMPLATE_CONTRACT} #}}"
        )
    if match.group(1) != TEMPLATE_CONTRACT:
        raise RecordError(
            f"template {name} declares {match.group(1)}, but this reader implements "
            f"{TEMPLATE_CONTRACT}"
        )


def _reject_markers(value: Any, owner: str) -> None:
    """Reject a private-use character of plane 16 in any string of a record or a template."""
    if isinstance(value, str):
        match = _MARKER.search(value)
        if match is not None:
            raise RecordError(
                f"{owner} holds the private-use character U+{ord(match.group(0)):X}, which the "
                "reader reserves"
            )
    elif isinstance(value, Mapping):
        for key, item in value.items():
            _reject_markers(key, owner)
            _reject_markers(item, owner)
    elif isinstance(value, (list, tuple)):
        for item in value:
            _reject_markers(item, owner)


def _check_markers(markdown: str, count: int, path: Path) -> None:
    """Reject a private-use character of plane 16 that ``escape_markdown`` did not write.

    A template can still produce such a character from an expression, such as a string escape,
    after the scans of the record and of the template text.
    """
    for match in _MARKER.finditer(markdown):
        if ord(match.group(0)) - _MARKER_BASE >= count:
            raise RecordError(
                f"{path}: the record or its template holds the private-use character "
                f"U+{ord(match.group(0)):X}, which the reader reserves"
            )


def _scalar(value: Any, filter_name: str) -> str:
    """Return a scalar value of a record as text, rejecting an absent or composite value."""
    if value is None or isinstance(value, (Mapping, list, tuple, set)):
        raise RecordError(f"{filter_name} needs a string or a number, not {value!r}")
    return str(value)


def _escape(value: Any, literals: list[str]) -> str:
    """Write the marker of a value, which reads as literal text."""
    index = len(literals)
    if _MARKER_BASE + index > _MARKER_LAST:
        raise RecordError("escape_markdown holds too many values for one record")
    literals.append(_scalar(value, "escape_markdown"))
    return chr(_MARKER_BASE + index)


def _heading(value: Any, level: Any, anchor_level: int) -> str:
    """Write a heading at a level of the model, under the anchor of ``read.headings``.

    Examples
    --------
    >>> _heading("Method", 2, anchor_level=2)
    '### Method'
    """
    if not isinstance(level, int) or isinstance(level, bool) or level < 1:
        raise RecordError(f"heading needs a level from 1, not {level!r}")
    signs = level + anchor_level - 1
    if signs > MAX_HEADING_LEVEL:
        raise RecordError(
            f"heading level {level} needs {signs} signs under anchor level {anchor_level}, "
            f"beyond {MAX_HEADING_LEVEL}"
        )
    text = _scalar(value, "heading")
    if "\n" in text:
        raise RecordError(f"heading needs a text of one line, not {text!r}")
    return f"{'#' * signs} {text}"


def _shift_headings(value: Any, levels: Any) -> str:
    """Lower every heading of a Markdown value by a number of levels, outside code fences.

    Examples
    --------
    >>> _shift_headings("# Aim\\ntext\\n## Scope", 1)
    '## Aim\\ntext\\n### Scope'
    """
    if not isinstance(levels, int) or isinstance(levels, bool) or levels < 0:
        raise RecordError(f"shift_headings needs a number of levels from 0, not {levels!r}")
    lines = _scalar(value, "shift_headings").split("\n")
    fence: str | None = None
    for index, line in enumerate(lines):
        opening = _FENCE.match(line)
        if opening is not None:
            marker = opening.group(1)
            if fence is None:
                fence = marker
            elif marker[0] == fence[0] and len(marker) >= len(fence):
                fence = None
            continue
        heading = _HEADING.match(line) if fence is None else None
        if heading is None:
            continue
        signs = len(heading.group(1)) + levels
        if signs > MAX_HEADING_LEVEL:
            raise RecordError(
                f"shift_headings by {levels} takes the heading {line.strip()!r} beyond level "
                f"{MAX_HEADING_LEVEL}"
            )
        lines[index] = "#" * signs + line[len(heading.group(1)) :]
    return "\n".join(lines)


def _bullet_list(items: Any) -> str:
    """Write each item of a sequence as a list item, with its continuation lines indented.

    Examples
    --------
    >>> _bullet_list(["one", "two\\nlines"])
    '- one\\n- two\\n  lines'
    """
    if items is None or isinstance(items, (str, Mapping)) or not isinstance(items, (list, tuple)):
        raise RecordError(f"bullet_list needs a sequence, not {items!r}")
    written: list[str] = []
    for item in items:
        first, *rest = _scalar(item, "bullet_list").split("\n")
        written.append("\n".join([f"- {first}", *(f"  {line}" if line else "" for line in rest)]))
    return "\n".join(written)
