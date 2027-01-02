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

The contract ``metaplasmos:record-template@2`` adds the variable ``parameters``. A template
declares its parameters in a second comment, ``{# parameters: ... #}``, whose YAML maps each
name to ``{default: <value>, choices: [<value>, ...]}``; a parameter without ``default`` is
required. The spec sets the values in ``read.records.parameters.<contract>.<name>``, and the
reader binds each declared parameter to its value or its default before the template renders.

The contract ``metaplasmos:record-template@3`` adds the global ``wording``, whose slots a
comment ``{# wording: ... #}`` declares, and makes ``parameters`` a global, so that a macro
imported without context reads both. :mod:`metaplasmos.conversion.record_templates` reads the
declarations, and :mod:`metaplasmos.conversion.wording` checks and prints the values. The
contract also adds three filters, whose punctuation is wording:

- ``join_list`` joins texts with the slot ``list_separator``;
- ``collapse_ranges`` prints each range of consecutive items as its ends, around the slot
  ``range_separator``;
- ``lead_in(terminator, qualifier=none)`` declares the label of a lead-in, which
  :func:`restore_literals` builds into the model.

The dialect of the Markdown reader keeps some escapes as raw TeX, such as ``\\[`` and ``\\\\``,
so no Markdown escape makes every character literal. ``escape_markdown`` therefore writes one
private-use character of plane 16 in place of each value, and :func:`restore_literals` replaces
each such character by a literal text node once the Markdown reader has built the model.
"""

from __future__ import annotations

from dataclasses import dataclass, fields, is_dataclass, replace
from pathlib import Path
import re
from typing import Any, Callable, Iterable, Mapping, Sequence
from urllib.parse import unquote

from jinja2 import FileSystemLoader, StrictUndefined
from jinja2.sandbox import SandboxedEnvironment
import yaml

from ..utils.sequences import collapse_ranges, join_texts
from .exceptions import RecordError
from .labels import slugify
from .nodes import Document, Inline, LeadIn, Link, Paragraph, Section, Text, WikiLink
from .parser import LABEL_MARKS
from .read_config import ReadConfig, Scalar, WordingEntry
from .record_templates import (
    CONTRACT_FILTERS,
    TEMPLATE_CONTRACT,
    TEMPLATE_CONTRACT_V1,
    TEMPLATE_CONTRACT_V2,
    TEMPLATE_CONTRACTS,
    TemplateDeclarations,
    TemplateParameter,
    locate,
    read_declarations,
)
from .wording import TableSlot, Wording, check_values, load_values, resolve

__all__ = [
    "RECORD_SUFFIXES",
    "TEMPLATE_CONTRACT",
    "TEMPLATE_CONTRACTS",
    "TEMPLATE_CONTRACT_V1",
    "TEMPLATE_CONTRACT_V2",
    "RecordError",
    "RecordsReader",
    "RenderedRecord",
    "TemplateParameter",
    "is_record",
    "restore_literals",
]

RECORD_SUFFIXES = frozenset({".yml", ".yaml"})
"""File suffixes of the sources that the reader of records reads instead of the Markdown reader."""

MAX_HEADING_LEVEL = 6
"""Deepest heading that Markdown writes with ``#`` signs."""

# Plane 16 lies outside the markers of the inline reader, which uses U+E001, U+E002 and plane 15.
# The reader reserves the whole plane, so that a marker added later needs no new rejection.
_MARKER_BASE = 0x100000
_MARKER_LAST = 0x10FFFD
_MARKER = re.compile("[\U00100000-\U0010fffd]")
_RESERVED = re.compile("[\U00100000-\U0010ffff]")
# The two noncharacters of plane 16 enclose the label that the filter lead_in declares; two
# literal markers follow the closing one, for the terminator and the qualifier.
_LEAD_IN_OPEN = "\U0010fffe"
_LEAD_IN_CLOSE = "\U0010ffff"
_LEAD_IN_MARKERS = re.compile("[\U0010fffe\U0010ffff]")
_HEADING = re.compile(r"^(#{1,6})(?=[ \t]|$)")
_FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")


class _Parameters(dict[str, Scalar]):
    """Values of the parameters of one template, which name the template in their errors."""

    def __init__(self, values: Mapping[str, Scalar], template: str) -> None:
        super().__init__(values)
        self.template = template

    def undeclared(self, name: Any) -> RecordError:
        """Return the error for a read of a parameter that the declaration does not list."""
        return RecordError(
            f"template {self.template} reads parameters.{name}, which its declaration does "
            f"not list; it declares: {', '.join(sorted(self)) or 'none'}"
        )


class _RecordEnvironment(SandboxedEnvironment):
    """Sandboxed environment in which ``mapping.<name>`` reads the field of that name first.

    Jinja reads an attribute before an item, so ``record.items`` would return the method of the
    mapping instead of a field ``items``. The fields hold parsed YAML data, which exposes no
    attribute to the sandbox. A read of an undeclared parameter or slot raises an error that
    names it, also under ``default`` or ``is defined``, once the template runs that read.
    """

    def getattr(self, obj: Any, attribute: str) -> Any:
        if isinstance(obj, Wording):
            return obj.read(attribute)
        if isinstance(obj, _Parameters) and attribute not in obj and not hasattr(dict, attribute):
            raise obj.undeclared(attribute)
        if isinstance(obj, Mapping) and attribute in obj:
            return obj[attribute]
        return super().getattr(obj, attribute)

    def getitem(self, obj: Any, argument: Any) -> Any:
        if isinstance(obj, Wording):
            return obj.read(argument)
        if isinstance(obj, TableSlot):
            return obj.lookup(argument)
        if isinstance(obj, _Parameters) and argument not in obj:
            raise obj.undeclared(argument)
        return super().getitem(obj, argument)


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
        Folder against which a relative path of a template or of a file of values resolves,
        such as the folder of the specification; ``None`` keeps the path as written.
    language : str | None
        Language tag that selects the values of the wording slots; ``None`` prints the defaults.
    """

    def __init__(
        self, settings: ReadConfig, base_dir: Path | None = None, language: str | None = None
    ) -> None:
        self._settings = settings
        self._base_dir = base_dir
        self._language = language

    def render(self, path: Path) -> RenderedRecord:
        """Render the record of a file into Markdown with the template of its contract.

        Raises
        ------
        RecordError
            If the file holds no mapping with a string ``_schema``, if no template is named for
            its contract, if the template does not declare a template contract, if the values
            of ``read.records.parameters`` or ``read.records.wording`` do not match the
            declarations of the template, or if the rendering fails. A missing file raises
            :class:`~metaplasmos.conversion.exceptions.TemplateNotFoundError`, and a missing
            package :class:`~metaplasmos.conversion.exceptions.PackageNotFoundError`.
        """
        record = self._load(path)
        _reject_markers(record, f"{path}: the record")
        contract = record["_schema"]
        source = self._settings.records.templates.get(contract)
        if source is None:
            raise RecordError(
                f"{path}: no template for the contract {contract!r} in read.records.templates"
            )
        try:
            template_file = locate(source, self._base_dir, "template")
        except RecordError as error:
            raise type(error)(f"{path}: {error}") from error
        name = template_file.name
        literals: list[str] = []
        environment = self._environment(template_file.parent, literals)
        try:
            declarations = read_declarations(environment, name)
            for file in declarations.files:
                loader = environment.loader
                assert loader is not None
                text = loader.get_source(environment, file)[0]
                _reject_markers(text, f"template {file}")
            context: dict[str, Any] = {"record": record}
            self._bind(declarations, contract, name, environment, context, literals)
            markdown = environment.get_template(name).render(**context)
        except RecordError as error:
            raise type(error)(f"{path}: {error}") from error
        except Exception as error:
            # A template runs arbitrary expressions, such as a call of str.format, a division
            # or a recursive macro, so any class of exception can arise; a list of classes
            # misses some.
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

    def _bind(
        self,
        declarations: TemplateDeclarations,
        contract: str,
        name: str,
        environment: SandboxedEnvironment,
        context: dict[str, Any],
        literals: list[str],
    ) -> None:
        """Give the template the parameters and the wording of its contract.

        Under ``@2``, ``parameters`` joins the context of the render; under ``@3``, it is a
        global, beside ``wording``, so that a macro imported without context reads both.
        """
        version = declarations.contract
        values = self._settings.records.parameters.get(contract, {})
        _reject_markers(dict(values), f"read.records.parameters.{contract}")
        entry = self._settings.records.wording.get(contract)
        if version == TEMPLATE_CONTRACT_V1 and values:
            raise RecordError(
                f"read.records.parameters.{contract}: template {name} declares {version}, "
                f"whose templates take no parameter. A lower level clears inherited values "
                f"with read.records.parameters.{contract}: null"
            )
        if (
            version != TEMPLATE_CONTRACT
            and entry is not None
            and (entry.values or entry.values_file)
        ):
            raise RecordError(
                f"read.records.wording.{contract}: template {name} declares {version}, whose "
                f"templates take no wording. A lower level clears inherited values with "
                f"read.records.wording.{contract}: null"
            )
        if version == TEMPLATE_CONTRACT_V1:
            return
        parameters = _bind_parameters(declarations.parameters, values, contract, name)
        if version == TEMPLATE_CONTRACT_V2:
            context["parameters"] = parameters
            return
        environment.globals["parameters"] = parameters
        wording = self._wording(declarations, entry, contract, literals)
        environment.globals["wording"] = wording
        environment.filters.update(_filters_of_wording(wording, literals))

    def _wording(
        self,
        declarations: TemplateDeclarations,
        entry: WordingEntry | None,
        contract: str,
        literals: list[str],
    ) -> Wording:
        """Return the global ``wording``, once every value of the contract passes its checks."""
        declaration = declarations.wording
        assert declaration is not None
        name = declarations.files[0]
        value_set = load_values(entry, contract, self._base_dir)
        _reject_markers(dict(value_set.values), f"read.records.wording.{contract}")
        check_values(declaration, value_set, contract, name)
        printed = resolve(declaration, value_set.values, self._language, contract, name)
        return Wording(declaration.slots, printed, name, lambda text: _escape(text, literals))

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
        assert set(filters) == {
            name for name, first in CONTRACT_FILTERS.items() if first == TEMPLATE_CONTRACT_V1
        }
        environment.filters.update(filters)
        return environment


def _filters_of_wording(wording: Wording, literals: list[str]) -> dict[str, Callable[..., Any]]:
    """Return the filters of the contract ``@3``, whose punctuation comes from the wording.

    The separators print as the markers of the values of ``list_separator`` and
    ``range_separator``, so that they read as literal text.
    """
    list_separator = str(wording.read("list_separator"))
    range_separator = str(wording.read("range_separator"))

    def join_list(items: Any) -> str:
        return join_texts(_items(items, "join_list"), list_separator)

    def collapse(
        items: Any,
        group: str | None = None,
        ordinal: str | None = None,
        name: str | None = None,
        minimum: int = 3,
    ) -> list[str]:
        return collapse_ranges(
            _items(items, "collapse_ranges"), range_separator, group, ordinal, name, minimum
        )

    def lead_in(value: Any, terminator: Any, qualifier: Any = None) -> str:
        return _lead_in(value, terminator, qualifier, literals)

    filters: dict[str, Callable[..., Any]] = {
        "join_list": join_list,
        "collapse_ranges": collapse,
        "lead_in": lead_in,
    }
    assert set(filters) == {
        name for name, first in CONTRACT_FILTERS.items() if first == TEMPLATE_CONTRACT
    }
    return filters


def restore_literals(document: Document, literals: Sequence[str], settings: ReadConfig) -> Document:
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

    A paragraph that opens with a label of the filter ``lead_in`` first becomes a paragraph that
    opens with a :class:`LeadIn`, with the terminator and the qualifier that the filter stored.

    Raises
    ------
    RecordError
        If a lead-in of ``lead_in`` does not open a paragraph, if its label does not close every
        emphasis and link that it opens, if its label is empty or ends with whitespace, with its
        terminator or with a mark of :data:`~metaplasmos.conversion.parser.LABEL_MARKS`, or if a
        character of plane 16 remains in the restored model, so that no reserved character
        reaches an output.
    """
    if not literals:
        return document
    values = tuple(literals)
    declared = _build_lead_ins(document, values)
    if _reserved_character(declared, _LEAD_IN_MARKERS) is not None:
        raise RecordError(
            "a lead-in of the filter lead_in must open a paragraph: at the top level, in a list "
            "item, in a quotation or in a callout, not in a heading, a table cell, a link, code "
            "or the middle of a paragraph"
        )
    restored = _restore(declared, values, settings)
    assert isinstance(restored, Document)
    remaining = _reserved_character(restored)
    if remaining is not None:
        raise RecordError(
            f"the converted record still holds the character U+{ord(remaining):X}, which the "
            "reader reserves"
        )
    return restored


# The walk returns once per kind of value of the model.
def _restore(  # pylint: disable=too-many-return-statements
    value: Any, literals: tuple[str, ...], settings: ReadConfig
) -> Any:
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


def _build_lead_ins(value: Any, literals: tuple[str, ...]) -> Any:
    """Turn each paragraph that opens with a label of ``lead_in`` into one with a lead-in."""
    if isinstance(value, Paragraph):
        return _declared_lead_in(value, literals)
    if isinstance(value, list):
        return [_build_lead_ins(item, literals) for item in value]
    if isinstance(value, tuple):
        return tuple(_build_lead_ins(item, literals) for item in value)
    if is_dataclass(value) and not isinstance(value, type):
        changes = {
            item.name: _build_lead_ins(getattr(value, item.name), literals)
            for item in fields(value)
        }
        return replace(value, **changes)
    return value


def _declared_lead_in(paragraph: Paragraph, literals: tuple[str, ...]) -> Paragraph:
    """Return a paragraph whose opening label of ``lead_in`` becomes a :class:`LeadIn`.

    The filter writes the opening marker, the label, the closing marker, and the markers of the
    terminator and of the qualifier. The closing marker must lie at the top level of the
    paragraph, so that the label closes every emphasis and link that it opens.
    """
    children = paragraph.children
    first = children[0] if children else None
    if not (isinstance(first, Text) and first.text.startswith(_LEAD_IN_OPEN)):
        return paragraph
    items: list[Inline] = [Text(first.text[1:], literal=first.literal), *children[1:]]
    label: list[Inline] = []
    for index, node in enumerate(items):
        if not (isinstance(node, Text) and _LEAD_IN_CLOSE in node.text):
            label.append(node)
            continue
        before, after = node.text.split(_LEAD_IN_CLOSE, 1)
        if before:
            label.append(Text(before, literal=node.literal))
        terminator, qualifier = (_literal_at(after, position, literals) for position in (0, 1))
        tail = after[2:].lstrip(" \t")
        rest: list[Inline] = [Text(tail, literal=node.literal)] if tail else []
        _check_label(label, terminator, literals)
        lead_in = LeadIn(
            children=label,
            qualifier=qualifier or None,
            qualifier_text=qualifier or None,
            terminator=terminator,
        )
        return replace(paragraph, children=[lead_in, *rest, *items[index + 1 :]])
    raise RecordError(
        "the label of the filter lead_in must close every emphasis and link that it opens"
    )


def _literal_at(text: str, position: int, literals: tuple[str, ...]) -> str:
    """Return the value of the literal marker at a position of a text, as ``lead_in`` wrote it."""
    if position >= len(text) or _MARKER.fullmatch(text[position]) is None:
        raise RecordError(
            "a lead-in of the filter lead_in lost its terminator or its qualifier; print the "
            "output of the filter whole"
        )
    index = ord(text[position]) - _MARKER_BASE
    if index >= len(literals):
        raise RecordError("a lead-in of the filter lead_in holds an unknown marker")
    return literals[index]


def _check_label(label: list[Inline], terminator: str, literals: tuple[str, ...]) -> None:
    """Reject an empty label, and a label that ends with whitespace, its terminator or a mark."""
    texts = [_substitute(node.text, literals) for node in label if isinstance(node, Text)]
    if len(texts) == len(label) and not "".join(texts).strip():
        raise RecordError("the filter lead_in needs a nonempty label")
    ending = _final_text(label)
    if ending is None:
        return
    ending = _substitute(ending, literals)
    if ending[-1:].isspace():
        raise RecordError(f"the label {ending!r} of the filter lead_in ends with whitespace")
    if terminator and ending.endswith(terminator):
        raise RecordError(
            f"the label {ending!r} of the filter lead_in already ends with its terminator "
            f"{terminator!r}"
        )
    if ending[-1:] and ending[-1] in LABEL_MARKS:
        raise RecordError(
            f"the label {ending!r} of the filter lead_in ends with the mark {ending[-1]!r}, "
            f"which would print beside the terminator; pass that mark as the terminator"
        )


def _final_text(nodes: Sequence[Any]) -> str | None:
    """Return the text of the last text node at the end of inlines, or ``None`` for none."""
    if not nodes:
        return None
    last = nodes[-1]
    if isinstance(last, Text):
        return last.text
    children = getattr(last, "children", None)
    return _final_text(children) if isinstance(children, list) else None


def _reserved_character(value: Any, pattern: re.Pattern[str] = _RESERVED) -> str | None:
    """Return the first character of a pattern of plane 16 in any string of a model, or
    ``None``."""
    if isinstance(value, str):
        match = pattern.search(value)
        return None if match is None else match.group(0)
    if isinstance(value, (list, tuple)):
        items: Any = value
    elif isinstance(value, Mapping):
        items = [*value.keys(), *value.values()]
    elif is_dataclass(value) and not isinstance(value, type):
        items = [getattr(value, item.name) for item in fields(value)]
    else:
        return None
    for item in items:
        found = _reserved_character(item, pattern)
        if found is not None:
            return found
    return None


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


def _bind_parameters(
    declared: Mapping[str, TemplateParameter],
    values: Mapping[str, Scalar],
    contract: str,
    template: str,
) -> _Parameters:
    """Return the value of each declared parameter: the value of the spec, else the default.

    Raises
    ------
    RecordError
        If the spec sets an undeclared parameter, leaves a required one unset, or sets a value
        of another kind than the default or outside the choices.
    """
    key = f"read.records.parameters.{contract}"
    declared_names = ", ".join(sorted(declared)) or "none"
    bound: dict[str, Scalar] = {}
    for name in values:
        if name not in declared:
            raise RecordError(
                f"{key}.{name}: template {template} declares no parameter {name}; it declares: "
                f"{declared_names}. A lower level clears inherited values with {key}: null"
            )
    for name, parameter in declared.items():
        if name not in values:
            if parameter.required:
                raise RecordError(
                    f"template {template}: parameter {name} is required; set {key}.{name}"
                )
            bound[name] = parameter.default  # type: ignore[assignment]
            continue
        value = values[name]
        if parameter.choices and value not in parameter.choices:
            choices = ", ".join(repr(item) for item in parameter.choices)
            raise RecordError(f"{key}.{name} must be one of {choices}, not {value!r}")
        if parameter.default is not None and _kind(value) != _kind(parameter.default):
            raise RecordError(
                f"{key}.{name} must be a {_kind(parameter.default)}, as its default, "
                f"not {value!r}"
            )
        bound[name] = value
    return _Parameters(bound, template)


def _kind(value: Scalar) -> str:
    """Return the kind of a scalar: a boolean, a number or a string.

    Examples
    --------
    >>> _kind(True), _kind(2), _kind(0.5), _kind("a")
    ('boolean', 'number', 'number', 'string')
    """
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, (int, float)):
        return "number"
    return "string"


def _reject_markers(value: Any, owner: str) -> None:
    """Reject a character of plane 16 in any string of a record or a template."""
    if isinstance(value, str):
        match = _RESERVED.search(value)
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
    """Reject a character of plane 16 that ``escape_markdown`` did not write.

    A template can still produce such a character from an expression, such as a string escape,
    after the scans of the record and of the template text. The two markers of ``lead_in`` pass
    when the render wrote a literal, since each call of the filter writes two and
    :func:`restore_literals` then stops the run at a marker outside a declared lead-in; without
    a literal, :func:`restore_literals` reads no marker, so a lead-in marker is rejected here.
    """
    for match in _RESERVED.finditer(markdown):
        if count and _LEAD_IN_MARKERS.fullmatch(match.group(0)):
            continue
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
    """Write the marker of a value, which reads as literal text.

    A marker inside the value, such as that of a wording value or of an earlier
    ``escape_markdown``, is replaced by its own value first, so that the stored value holds no
    marker and a literal text passed again stays the same literal text.
    """
    index = len(literals)
    if _MARKER_BASE + index > _MARKER_LAST:
        raise RecordError("escape_markdown holds too many values for one record")
    text = _scalar(value, "escape_markdown")
    for match in _RESERVED.finditer(text):
        if ord(match.group(0)) - _MARKER_BASE >= index:
            raise RecordError(
                f"escape_markdown received the character U+{ord(match.group(0)):X}, which the "
                "reader reserves"
            )
    literals.append(_substitute(text, tuple(literals)))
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
    written: list[str] = []
    for item in _items(items, "bullet_list"):
        first, *rest = _scalar(item, "bullet_list").split("\n")
        written.append("\n".join([f"- {first}", *(f"  {line}" if line else "" for line in rest)]))
    return "\n".join(written)


def _items(value: Any, filter_name: str) -> list[Any]:
    """Return the items of a list, a tuple or the output of a filter such as ``map``.

    A string, a mapping and a set are rejected: the first two are no list of items, and a set
    holds its items in an arbitrary order.

    Examples
    --------
    >>> _items((item for item in "ab"), "join_list")
    ['a', 'b']
    """
    if isinstance(value, (str, bytes, Mapping, set, frozenset)) or not isinstance(value, Iterable):
        raise RecordError(
            f"{filter_name} needs a sequence: a list, a tuple or the output of a filter such as "
            f"map, not {value!r}"
        )
    return list(value)


def _lead_in(value: Any, terminator: Any, qualifier: Any, literals: list[str]) -> str:
    """Write a label with the markers that :func:`restore_literals` reads as a lead-in.

    The terminator and the qualifier are stored as literal values, so that a wording value or a
    text passes as either; an empty terminator lets the writer print ``default_terminator``.
    """
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        raise RecordError(f"lead_in needs a label that is a string or a number, not {value!r}")
    label = str(value)
    for match in _RESERVED.finditer(label):
        if ord(match.group(0)) - _MARKER_BASE >= len(literals):
            raise RecordError(
                f"the label of lead_in holds the character U+{ord(match.group(0)):X}, which the "
                "reader reserves; a lead-in cannot hold another lead-in"
            )
    if "\n" in _substitute(label, tuple(literals)):
        raise RecordError("lead_in needs a label on one line")
    if not isinstance(terminator, str):
        raise RecordError(f"lead_in needs a terminator that is a string, not {terminator!r}")
    if qualifier is not None and not isinstance(qualifier, str):
        raise RecordError(f"lead_in needs a qualifier that is a string, not {qualifier!r}")
    markers = _escape(terminator, literals) + _escape(qualifier or "", literals)
    written_terminator, written_qualifier = literals[-2], literals[-1]
    if "\n" in written_terminator:
        raise RecordError("lead_in needs a terminator on one line")
    if qualifier is not None and (not written_qualifier.strip() or "\n" in written_qualifier):
        raise RecordError("lead_in needs a nonempty qualifier on one line")
    return f"{_LEAD_IN_OPEN}{label}{_LEAD_IN_CLOSE}{markers}"
