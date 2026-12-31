"""Settings of one conversion: the blocks ``read`` and ``write`` of a specification.

A specification, each of its documents and parts, and the configuration file of
``convert-file`` share one schema::

    read:          # how the Markdown source is read into the document model
      headings: {anchor_level: 2}
    write:
      latex:       # how the LaTeX writer writes the model
        headings: {commands: {1: chapter}}

:class:`ConversionConfig` holds both blocks; the reader receives :attr:`ConversionConfig.read`
and the LaTeX writer :attr:`ConversionConfig.latex`.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping

from ._settings import deep_merge, ensure_known_keys, ensure_mapping
from .latex_config import LaTeXConfig
from .markdown_config import MarkdownConfig
from .read_config import ReadConfig

WRITERS = ("latex", "markdown")
"""Output formats that the block ``write`` admits, each with the settings of its writer."""

WHOLE_ENTRIES = (("read", "records", "templates", "*"),)
"""Settings that a lower block replaces whole instead of merging key by key.

An entry of ``read.records.templates`` names one file, either as a path or as a package and a
path. A merge key by key would join the package of an inherited entry to the path of a lower
one, and so read a file of the consumer from the package of a producer.
"""


def merge_settings(base: Mapping[str, Any], override: Mapping[str, Any]) -> dict[str, Any]:
    """Merge the blocks ``read`` and ``write`` of a lower level into those of a higher one.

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

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> ConversionConfig:
        """Read the blocks ``read`` and ``write``, where an absent key keeps its default.

        Raises
        ------
        ValueError
            If a block holds an unknown key, such as the former block ``conversion``.
        TypeError
            If a value has the wrong type.
        """
        data = ensure_mapping(data, "settings")
        ensure_known_keys(data, allowed={"read", "write"}, context="settings")
        write = ensure_mapping(data.get("write"), "write")
        ensure_known_keys(write, allowed=set(WRITERS), context="write")
        return cls(
            read=ReadConfig.from_dict(data.get("read")),
            latex=LaTeXConfig.from_dict(write.get("latex")),
            markdown=MarkdownConfig.from_dict(write.get("markdown")),
        )

    def to_dict(self) -> dict[str, Any]:
        """Write the settings as the plain values of the blocks ``read`` and ``write``."""
        return {
            "read": self.read.to_dict(),
            "write": {"latex": self.latex.to_dict(), "markdown": self.markdown.to_dict()},
        }

    def with_overrides(self, overrides: Mapping[str, Any] | None) -> ConversionConfig:
        """Return the settings where the overrides replace the current values, key by key."""
        if not overrides:
            return self
        return ConversionConfig.from_dict(merge_settings(self.to_dict(), overrides))
