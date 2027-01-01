"""Settings of the readers: the block ``read`` of a specification.

Each group of :class:`ReadConfig` changes how a reader builds the document model from the
source, whatever the writer that receives the model. The group ``records`` serves the reader of
YAML records, which renders a record into Markdown for the Markdown reader; every other group
serves the Markdown reader. The settings that fix the output of the LaTeX writer live in
:mod:`metaplasmos.conversion.latex_config`.
"""

from __future__ import annotations

from dataclasses import dataclass, field, fields
import re
from typing import Any, Mapping

from ._settings import (
    SettingsTypeError,
    as_language_tag,
    as_str,
    build_group,
    ensure_known_keys,
    ensure_mapping,
    group_to_dict,
)


@dataclass(frozen=True)
class ParsingConfig:
    """Treatment of the source before the blocks are read."""

    strip_yaml_front_matter: bool = False


@dataclass(frozen=True)
class ReadHeadingConfig:
    """Projection of the headings of one source into the model of one part.

    Parameters
    ----------
    anchor_level : int
        Level of the source heading that becomes level 1 of the model; a heading above it
        also becomes level 1.
    drop_first_heading : bool
        Whether the first heading leaves the body. The first heading stays the title of the
        document in both cases.
    """

    anchor_level: int = 1
    drop_first_heading: bool = False

    def relative_level(self, source_level: int) -> int:
        """Return the level of a heading relative to the anchor, from 1."""
        return max(source_level - self.anchor_level + 1, 1)


@dataclass(frozen=True)
class ReadInlineConfig:
    """Markers of the marked spans, and the reading of straight double quotes.

    Parameters
    ----------
    marked_spans : Mapping[str, str]
        Marker of each marked span, by the name under which a writer renders the span.
    straight_quotes : bool
        Whether a text between two straight double quotes, ``"text"``, is a quotation.
    """

    marked_spans: Mapping[str, str] = field(default_factory=lambda: {"highlight": "=="})
    straight_quotes: bool = False


@dataclass(frozen=True)
class ReadParagraphConfig:
    """Reading of the lead-in that opens a paragraph.

    Parameters
    ----------
    lead_ins : bool
        Whether strong emphasis that opens a paragraph is the lead-in of the paragraph, such as
        ``**Method.** We measure``.
    lead_in_terminators : tuple[str, ...]
        Marks that end the label of a lead-in, inside or after the emphasis, or after its
        qualifier. Strong emphasis that ends with another mark of ``.:;?!`` is not a lead-in, and
        strong emphasis without a mark is a lead-in only when the line ends after it or a
        qualifier follows it.
    lead_in_qualifiers : tuple[str, ...]
        Regular expressions of a qualifier written in parentheses after a lead-in, such as
        ``draft`` in ``**Method** (draft).``; each pattern matches the whole text between the
        parentheses, and its first group, if any, is the qualifier.

    Raises
    ------
    ValueError
        If a terminator is empty or holds only spaces.
    """

    lead_ins: bool = False
    lead_in_terminators: tuple[str, ...] = (".",)
    lead_in_qualifiers: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        for terminator in self.lead_in_terminators:
            if not terminator.strip():
                raise ValueError(
                    f"read.paragraphs.lead_in_terminators: {terminator!r} is not a mark"
                )


@dataclass(frozen=True)
class ReadCitationConfig:
    """Reading of citation keys written in brackets without ``@``, such as ``[doe2020]``."""

    bare_key_pattern: str | None = None


@dataclass(frozen=True)
class ReadCrossReferenceConfig:
    """Prefixes of the labels that a cross-reference ``@prefix:name`` may target."""

    prefixes: tuple[str, ...] = ()


@dataclass(frozen=True)
class ReadCodeBlockConfig:
    """Languages whose fenced code blocks hold raw TeX instead of code."""

    raw_tex_languages: tuple[str, ...] = ()

    def is_raw_tex(self, language: str | None) -> bool:
        """Return whether the code block of a language holds raw TeX, ignoring case."""
        if language is None:
            return False
        return language.casefold() in {value.casefold() for value in self.raw_tex_languages}


@dataclass(frozen=True)
class ReadLabelConfig:
    """Separator of the identifiers derived from heading texts and internal link targets."""

    label_separator: str = "-"


@dataclass(frozen=True)
class ReadWikiLinkConfig:
    """Separator of the identifiers derived from the targets of wiki links."""

    label_separator: str = "-"


@dataclass(frozen=True)
class TemplateSource:
    """Location of the template of one type of record.

    Parameters
    ----------
    path : str
        Path of the template: relative to the folder of the specification, or, with
        ``package``, relative to the root of that installed package.
    package : str | None
        Name of the installed package that holds the template, such as the producer of the
        record; ``None`` for a file of the consumer.
    """

    path: str
    package: str | None = None

    @classmethod
    def from_value(cls, value: Any, context: str) -> TemplateSource:
        """Read a path, or a mapping ``{package: <name>, path: <file>}``.

        Raises
        ------
        ValueError
            If the mapping holds another key, or lacks one of its two keys.
        TypeError
            If the value is neither a string nor a mapping of strings.
        """
        if isinstance(value, str):
            return cls(path=value)
        if not isinstance(value, Mapping):
            raise SettingsTypeError(f"{context} must be a path or a mapping {{package, path}}")
        mapping = value
        ensure_known_keys(mapping, allowed={"package", "path"}, context=context)
        if "package" not in mapping or "path" not in mapping:
            raise ValueError(f"{context} needs both keys package and path")
        return cls(
            path=as_str(mapping["path"], f"{context}.path"),
            package=as_str(mapping["package"], f"{context}.package"),
        )

    def to_value(self) -> str | dict[str, str]:
        """Write the location as :meth:`from_value` reads it."""
        if self.package is None:
            return self.path
        return {"package": self.package, "path": self.path}


def _as_template_sources(value: Any, context: str) -> dict[str, TemplateSource]:
    """Read the map from the contract of a record to the location of its template."""
    mapping = ensure_mapping(value, context)
    return {
        str(contract): TemplateSource.from_value(item, f"{context}.{contract}")
        for contract, item in mapping.items()
    }


Scalar = str | int | float | bool
"""Value of a template parameter: a YAML string, number or boolean."""


def _as_parameters(value: Any, context: str) -> dict[str, dict[str, Scalar]]:
    """Read the values of the template parameters, by record contract and parameter name.

    An entry ``null`` clears the values that a contract inherits from a higher level.
    """
    mapping = ensure_mapping(value, context)
    parameters: dict[str, dict[str, Scalar]] = {}
    for contract, values in mapping.items():
        values_context = f"{context}.{contract}"
        parameters[str(contract)] = {
            str(name): _as_scalar(item, f"{values_context}.{name}")
            for name, item in ensure_mapping(values, values_context).items()
        }
    return parameters


def _as_scalar(value: Any, context: str) -> Scalar:
    """Read a string, a number or a boolean."""
    if not isinstance(value, (str, int, float, bool)):
        raise SettingsTypeError(f"{context} must be a string, a number or a boolean")
    return value


WORDING_ENTRY_KEYS = frozenset({"values", "values_file", "interface"})
"""Keys of the entry of one contract in ``read.records.wording``."""


@dataclass(frozen=True)
class WordingEntry:
    """Values of the wording slots of the template of one contract.

    Parameters
    ----------
    values : Mapping[str, Mapping[str, Any]]
        Value of each slot, by language tag then slot name: a string for a text slot, a mapping
        of identifiers to words for a table slot. The reader checks each value against the
        slots that the template declares.
    values_file : TemplateSource | None
        File of values, as a path relative to the folder of the specification or a file of a
        package; the values of the entry override its values, slot by slot.
    interface : str | None
        Slot interface that the values fill, such as ``example-glossary@1``; the reader rejects
        the values when the template declares another interface.
    """

    values: Mapping[str, Mapping[str, Any]] = field(default_factory=dict)
    values_file: TemplateSource | None = None
    interface: str | None = None


def as_wording_values(value: Any, context: str) -> dict[str, dict[str, Any]]:
    """Read values by language tag and slot name, where ``null`` clears a value.

    A null language, slot or table entry is left out, so that the value below it applies: the
    value of the file of values, then the default of the template.

    Examples
    --------
    >>> as_wording_values({"fr": {"see": "Voir", "kinds": {"noun": "nom", "verb": None}}}, "v")
    {'fr': {'see': 'Voir', 'kinds': {'noun': 'nom'}}}
    """
    values: dict[str, dict[str, Any]] = {}
    for language, slots in ensure_mapping(value, context).items():
        if slots is None:
            continue
        tag = as_language_tag(language, f"{context}.{language}")
        slot_context = f"{context}.{language}"
        read: dict[str, Any] = {}
        for slot, item in ensure_mapping(slots, slot_context).items():
            if item is None:
                continue
            if isinstance(item, Mapping):
                read[str(slot)] = {key: word for key, word in item.items() if word is not None}
            else:
                read[str(slot)] = item
        values[tag] = read
    return values


def _as_wording(value: Any, context: str) -> dict[str, WordingEntry]:
    """Read the values of the wording slots, by record contract.

    An entry ``null`` clears the values that a contract inherits from a higher level.
    """
    entries: dict[str, WordingEntry] = {}
    for contract, entry in ensure_mapping(value, context).items():
        if entry is None:
            continue
        entry_context = f"{context}.{contract}"
        mapping = ensure_mapping(entry, entry_context)
        ensure_known_keys(mapping, allowed=set(WORDING_ENTRY_KEYS), context=entry_context)
        values_file = mapping.get("values_file")
        interface = mapping.get("interface")
        entries[str(contract)] = WordingEntry(
            values=as_wording_values(mapping.get("values"), f"{entry_context}.values"),
            values_file=(
                None
                if values_file is None
                else TemplateSource.from_value(values_file, f"{entry_context}.values_file")
            ),
            interface=(
                None if interface is None else as_str(interface, f"{entry_context}.interface")
            ),
        )
    return entries


@dataclass(frozen=True)
class ReadRecordsConfig:
    """Templates of the reader of YAML records, and the values of their parameters and wording.

    Parameters
    ----------
    templates : Mapping[str, TemplateSource]
        Template of each type of record, by the contract that a record names in ``_schema``,
        such as ``example:recipe@1``.
    parameters : Mapping[str, Mapping[str, Scalar]]
        Values of the parameters that the template of each contract declares, by parameter
        name; the reader checks them against the declaration of the template.
    wording : Mapping[str, WordingEntry]
        Values of the wording slots that the template of each contract declares.
    """

    templates: Mapping[str, TemplateSource] = field(default_factory=dict)
    parameters: Mapping[str, Mapping[str, Scalar]] = field(default_factory=dict)
    wording: Mapping[str, WordingEntry] = field(default_factory=dict)


@dataclass(frozen=True)
class ReadConfig:
    """Settings of the readers."""

    parsing: ParsingConfig = field(default_factory=ParsingConfig)
    headings: ReadHeadingConfig = field(default_factory=ReadHeadingConfig)
    paragraphs: ReadParagraphConfig = field(default_factory=ReadParagraphConfig)
    inline: ReadInlineConfig = field(default_factory=ReadInlineConfig)
    citations: ReadCitationConfig = field(default_factory=ReadCitationConfig)
    cross_references: ReadCrossReferenceConfig = field(default_factory=ReadCrossReferenceConfig)
    code_blocks: ReadCodeBlockConfig = field(default_factory=ReadCodeBlockConfig)
    labels: ReadLabelConfig = field(default_factory=ReadLabelConfig)
    wiki_links: ReadWikiLinkConfig = field(default_factory=ReadWikiLinkConfig)
    records: ReadRecordsConfig = field(default_factory=ReadRecordsConfig)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None, context: str = "read") -> ReadConfig:
        """Read the block ``read``, where an absent key keeps its default.

        Raises
        ------
        ValueError
            If the block holds an unknown key, if two marked spans share a marker, or if
            ``records.parameters`` or ``records.wording`` sets values for a contract without
            a template.
        TypeError
            If a value has the wrong type.
        """
        data = ensure_mapping(data, context)
        group_types = {item.name: item for item in fields(cls)}
        ensure_known_keys(data, allowed=set(group_types), context=context)
        groups: dict[str, Any] = {
            name: build_group(
                _GROUP_CLASSES[name], value, f"{context}.{name}", _GROUP_COERCERS.get(name)
            )
            for name, value in data.items()
        }
        config = cls(**groups)
        markers = list(config.inline.marked_spans.values())
        if len(set(markers)) != len(markers) or "" in markers:
            raise ValueError(f"{context}.inline.marked_spans needs distinct, nonempty markers")
        patterns = [*config.paragraphs.lead_in_qualifiers]
        if config.citations.bare_key_pattern is not None:
            patterns.append(config.citations.bare_key_pattern)
        for pattern in patterns:
            try:
                re.compile(pattern)
            except re.error as error:
                raise ValueError(f"{context}: invalid pattern {pattern!r}: {error}") from error
        set_values = [
            ("parameters", contract, bool(values))
            for contract, values in config.records.parameters.items()
        ] + [
            ("wording", contract, bool(entry.values or entry.values_file))
            for contract, entry in config.records.wording.items()
        ]
        for group, contract, is_set in set_values:
            if is_set and contract not in config.records.templates:
                raise ValueError(
                    f"{context}.records.{group}.{contract}: no template for this contract "
                    "in read.records.templates"
                )
        return config

    def to_dict(self) -> dict[str, Any]:
        """Write the settings as the plain values of the block ``read``."""
        return group_to_dict(self)


_GROUP_CLASSES: dict[str, type] = {
    "parsing": ParsingConfig,
    "headings": ReadHeadingConfig,
    "paragraphs": ReadParagraphConfig,
    "inline": ReadInlineConfig,
    "citations": ReadCitationConfig,
    "cross_references": ReadCrossReferenceConfig,
    "code_blocks": ReadCodeBlockConfig,
    "labels": ReadLabelConfig,
    "wiki_links": ReadWikiLinkConfig,
    "records": ReadRecordsConfig,
}

_GROUP_COERCERS: dict[str, dict[str, Any]] = {
    "records": {
        "templates": _as_template_sources,
        "parameters": _as_parameters,
        "wording": _as_wording,
    }
}
"""Coercers of the fields whose annotation has no default coercer, by group."""
