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

from ._settings import as_str, build_group, ensure_known_keys, ensure_mapping, group_to_dict


@dataclass(frozen=True)
class ParsingConfig:
    """Treatment of the source before the blocks are read."""

    strip_yaml_front_matter: bool = False


@dataclass(frozen=True)
class ReadHeadingConfig:
    """Projection of the headings of one source into the model of one chapter.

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
        ``**Method.** We measure``; a final period, inside or after the emphasis, belongs to the
        lead-in.
    lead_in_qualifiers : tuple[str, ...]
        Regular expressions of a qualifier written in parentheses after a lead-in, such as
        ``draft`` in ``**Method** (draft).``; each pattern matches the whole text between the
        parentheses, and its first group, if any, is the qualifier.
    """

    lead_ins: bool = False
    lead_in_qualifiers: tuple[str, ...] = ()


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
            raise TypeError(f"{context} must be a path or a mapping {{package, path}}")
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


@dataclass(frozen=True)
class ReadRecordsConfig:
    """Templates of the reader of YAML records.

    Parameters
    ----------
    templates : Mapping[str, TemplateSource]
        Template of each type of record, by the contract that a record names in ``_schema``,
        such as ``example:recipe@1``.
    """

    templates: Mapping[str, TemplateSource] = field(default_factory=dict)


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
            If the block holds an unknown key, or if two marked spans share a marker.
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

_GROUP_COERCERS: dict[str, dict[str, Any]] = {"records": {"templates": _as_template_sources}}
"""Coercers of the fields whose annotation has no default coercer, by group."""
