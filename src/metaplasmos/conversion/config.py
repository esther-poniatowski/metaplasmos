"""Settings of one conversion: the blocks ``read`` and ``write`` and the key ``language``.

A specification, each of its documents and parts, and the configuration file of
``convert-file`` share one schema::

    read:          # how the Markdown source is read into the document model
      headings: {anchor_level: 2}
    write:
      latex:       # how the LaTeX writer writes the model
        headings: {commands: {1: chapter}}
    language: fr   # selects the values of the wording slots of record templates

:class:`ConversionConfig` holds both blocks; the reader receives :attr:`ConversionConfig.read`
and the LaTeX writer :attr:`ConversionConfig.latex`.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping
import warnings

from ._settings import as_language_tag, deep_merge, ensure_known_keys, ensure_mapping
from .latex_config import LaTeXConfig, ParagraphConfig
from .markdown_config import MarkdownConfig
from .read_config import ReadConfig, ReadParagraphConfig

WRITERS = ("latex", "markdown")
"""Output formats that the block ``write`` admits, each with the settings of its writer."""

WHOLE_ENTRIES = (
    ("read", "records", "templates", "*"),
    ("read", "records", "wording", "*", "values_file"),
)
"""Settings that a lower block replaces whole instead of merging key by key.

An entry of ``read.records.templates`` and a ``values_file`` of ``read.records.wording`` each
name one file, either as a path or as a package and a path. A merge key by key would join the
package of an inherited entry to the path of a lower one, and so read a file of the consumer
from the package of a producer.
"""


def merge_settings(base: Mapping[str, Any], override: Mapping[str, Any]) -> dict[str, Any]:
    """Merge the settings of a lower level into those of a higher one.

    Each key merges key by key, except the entries of :data:`WHOLE_ENTRIES`, which the lower
    block replaces whole.

    Examples
    --------
    >>> inherited = {"read": {"records": {"templates": {"x@1": {"package": "p", "path": "a"}}}}}
    >>> merge_settings(inherited, {"read": {"records": {"templates": {"x@1": {"path": "b"}}}}})
    {'read': {'records': {'templates': {'x@1': {'path': 'b'}}}}}
    """
    return deep_merge(base, override, whole=WHOLE_ENTRIES)


@dataclass(frozen=True)
class ConversionConfig:
    """Settings of the reader and of each writer.

    Examples
    --------
    >>> config = ConversionConfig.from_dict({"read": {"headings": {"anchor_level": 2}}})
    >>> config.read.headings.anchor_level, config.latex.headings.fallback_command
    (2, 'paragraph')
    """

    read: ReadConfig = field(default_factory=ReadConfig)
    latex: LaTeXConfig = field(default_factory=LaTeXConfig)
    markdown: MarkdownConfig = field(default_factory=MarkdownConfig)
    language: str | None = None
    """Language tag of BCP 47 that selects the values of the wording slots, such as ``fr``;
    ``None`` prints the defaults of each template."""

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> ConversionConfig:
        """Read the blocks ``read`` and ``write`` and the key ``language``.

        An absent key keeps its default.

        Raises
        ------
        ValueError
            If a block holds an unknown key, such as the former block ``conversion``.
        TypeError
            If a value has the wrong type.
        """
        data = ensure_mapping(data, "settings")
        ensure_known_keys(data, allowed={"read", "write", "language"}, context="settings")
        write = ensure_mapping(data.get("write"), "write")
        ensure_known_keys(write, allowed=set(WRITERS), context="write")
        config = cls(
            read=ReadConfig.from_dict(data.get("read")),
            latex=LaTeXConfig.from_dict(write.get("latex")),
            markdown=MarkdownConfig.from_dict(write.get("markdown")),
            language=(
                None
                if data.get("language") is None
                else as_language_tag(data["language"], "language")
            ),
        )
        _warn_on_lead_in_templates(
            config.read.paragraphs, config.latex.paragraphs, bool(config.read.records.templates)
        )
        return config

    def to_dict(self) -> dict[str, Any]:
        """Write the settings as the plain values of the blocks ``read`` and ``write``."""
        written: dict[str, Any] = {
            "read": self.read.to_dict(),
            "write": {"latex": self.latex.to_dict(), "markdown": self.markdown.to_dict()},
        }
        if self.language is not None:
            written["language"] = self.language
        return written

    def with_overrides(self, overrides: Mapping[str, Any] | None) -> ConversionConfig:
        """Return the settings where the overrides replace the current values, key by key."""
        if not overrides:
            return self
        return ConversionConfig.from_dict(merge_settings(self.to_dict(), overrides))


def _warn_on_lead_in_templates(
    read: ReadParagraphConfig, write: ParagraphConfig, records_named: bool
) -> None:
    """Warn of lead-in templates of ``write.latex.paragraphs`` that the reading leaves unused.

    Two cases print a document in two styles or ignore a template without an error: one template
    of a pair set while the other keeps its default, when qualifiers are read; and a template for
    a terminator that the reader never keeps, neither listed in ``read.paragraphs`` nor the
    ``default_terminator`` of the lead-ins written without one. The second case is not
    checked while the settings name a record template, since the filter ``lead_in`` of a
    record may pass any terminator.
    """
    if not read.lead_ins:
        return
    context = "write.latex.paragraphs"
    if read.lead_in_qualifiers:
        default = ParagraphConfig()
        plain_set = write.lead_in_template != default.lead_in_template
        qualified_set = write.qualified_lead_in_template != default.qualified_lead_in_template
        if plain_set != qualified_set:
            kept = "qualified_lead_in_template" if plain_set else "lead_in_template"
            warnings.warn(
                f"{context}.{kept} keeps its default while the other lead-in template is set, "
                "so plain and qualified lead-ins print in two styles",
                stacklevel=3,
            )
        plain_keys = set(write.terminator_templates)
        qualified_keys = set(write.qualified_terminator_templates)
        for terminator in sorted(plain_keys ^ qualified_keys):
            missing = (
                "qualified_terminator_templates"
                if terminator in plain_keys
                else "terminator_templates"
            )
            warnings.warn(
                f"{context}.{missing} has no entry {terminator!r}, so plain and qualified "
                f"lead-ins ending with {terminator!r} print in two styles",
                stacklevel=3,
            )
    if records_named:
        return
    kept_terminators = {*read.lead_in_terminators, write.default_terminator}
    for key in ("terminator_templates", "qualified_terminator_templates"):
        for terminator in getattr(write, key):
            if terminator not in kept_terminators:
                warnings.warn(
                    f"{context}.{key}.{terminator}: read.paragraphs.lead_in_terminators does not "
                    f"list {terminator!r}, so no lead-in uses this template",
                    stacklevel=3,
                )
