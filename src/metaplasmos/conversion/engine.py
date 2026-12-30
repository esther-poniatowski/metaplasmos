"""Conversion engine entry points."""

from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Literal, Mapping, Sequence

from .config import ConversionConfig
from .generator import LaTeXGenerator
from .markdown_writer import MarkdownWriter
from .nodes import Document
from .parser import MarkdownParser
from .records import restore_literals
from .registry import TransformRegistry, get_default_registry
from .transforms import HeadingSelection, Transform, apply_transforms, select_heading


OutputFormat = Literal["latex", "markdown"]
"""Output format of a conversion: LaTeX, or Obsidian Markdown."""


@dataclass(frozen=True)
class ConversionResult:
    """Rendered body and first-heading metadata from one parsed document."""

    latex: str
    first_heading: str | None


class MarkdownToLaTeXConverter:
    """Main converter orchestrating the transformation."""

    def __init__(
        self,
        parser: MarkdownParser | None = None,
        generator: LaTeXGenerator | None = None,
        config: ConversionConfig | None = None,
        transforms: list[Transform] | None = None,
        transform_names: list[str] | None = None,
        transform_registry: TransformRegistry | None = None,
    ) -> None:
        self._config = config or ConversionConfig()
        self._parser = parser or MarkdownParser()
        self._generator = generator or LaTeXGenerator(self._config.latex)
        self._transform_registry = transform_registry or get_default_registry()
        self._transforms = transforms or []
        if transform_names:
            self._transforms = [
                *self._transforms,
                *self._transform_registry.resolve(transform_names),
            ]

    def convert_string(
        self,
        source: str,
        overrides: Mapping[str, object] | None = None,
        to: OutputFormat = "latex",
        literals: Sequence[str] = (),
        selection: HeadingSelection | None = None,
    ) -> str:
        """Convert a Markdown string to LaTeX, or read and write it again as Markdown.

        Parameters
        ----------
        source : str
            Markdown source content.
        overrides : Mapping[str, object], optional
            Partial conversion configuration overrides.
        to : OutputFormat
            Output format: ``"latex"``, or ``"markdown"`` for Obsidian Markdown.
        literals : Sequence[str]
            Values behind the markers of a rendered record, as
            :class:`~metaplasmos.conversion.records.RenderedRecord` holds them; empty for a
            Markdown source.
        selection : HeadingSelection, optional
            Heading that the conversion keeps with its subtree; ``None`` keeps the whole source.

        Returns
        -------
        str
            Converted text.

        Raises
        ------
        SelectionError
            If ``selection`` names no heading of the source, or more than one.
        """
        if to == "markdown":
            return self.convert_markdown(source, overrides, literals, selection)
        return self.convert_result(source, overrides, literals, selection).latex

    def convert_markdown(
        self,
        source: str,
        overrides: Mapping[str, object] | None = None,
        literals: Sequence[str] = (),
        selection: HeadingSelection | None = None,
    ) -> str:
        """Read a Markdown source and write its model as Obsidian Markdown."""
        config = self._config.with_overrides(overrides) if overrides else self._config
        ast = self._read(source, config, literals, selection)
        if self._transforms:
            ast = apply_transforms(ast, self._transforms)
        return ast.accept(MarkdownWriter(config.markdown))

    def convert_result(
        self,
        source: str,
        overrides: Mapping[str, object] | None = None,
        literals: Sequence[str] = (),
        selection: HeadingSelection | None = None,
    ) -> ConversionResult:
        """Convert source once and return its body with rendered heading metadata."""
        if overrides:
            config = self._config.with_overrides(overrides)
        else:
            config = self._config
        generator = LaTeXGenerator(config.latex) if overrides else self._generator
        ast = self._read(source, config, literals, selection)
        # The title comes from the model as read, before the transforms, so that a transform
        # that rebuilds the document keeps it.
        title = ast.title
        if self._transforms:
            ast = apply_transforms(ast, self._transforms)
        first_heading = generator.render_inlines(title) if title is not None else None
        latex = ast.accept(generator)
        for substitution in config.latex.substitutions:
            latex = re.sub(substitution.pattern, substitution.replacement, latex)
        return ConversionResult(latex=latex, first_heading=first_heading)

    def _read(
        self,
        source: str,
        config: ConversionConfig,
        literals: Sequence[str],
        selection: HeadingSelection | None,
    ) -> Document:
        """Read a Markdown source into the model, reduced to the selected part if one is given.

        The selection matches the headings after the literal values of a record are restored,
        and before the first heading titles the document, so that the first heading of a
        selected part is the selected heading.
        """
        body = restore_literals(self._parser.read_body(source, config.read), literals, config.read)
        if selection is not None:
            body = select_heading(body, selection)
        return self._parser.take_first_heading(body, config.read)


def convert_string(
    source: str,
    config: ConversionConfig | None = None,
    overrides: Mapping[str, object] | None = None,
) -> str:
    """Convenience helper for converting Markdown to LaTeX.

    This is a thin wrapper that delegates to
    :meth:`MarkdownToLaTeXConverter.convert_string`, the single authoritative
    conversion path.  Prefer ``metaplasmos.api.convert_string`` for new code.
    """
    converter = MarkdownToLaTeXConverter(config=config)
    return converter.convert_string(source, overrides)
