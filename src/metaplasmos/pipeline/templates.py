"""
Rendering of the templates of main files, which the assembly of each writer shares.

The module depends on no other unit of the package, so that each writer may use it.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Mapping


@dataclass(frozen=True)
class DocumentMetadata:
    """Description of a document, which each writer writes into the placeholders of its main file.

    Parameters
    ----------
    title, author, date : str | None
        Title, author and date of the document; ``None`` when the spec leaves them out.
    """

    title: str | None = None
    author: str | None = None
    date: str | None = None


@dataclass(frozen=True)
class TemplateContext:
    """Context used for simple placeholder replacement."""

    content: str
    values: Mapping[str, str]

    def as_mapping(self) -> Mapping[str, str]:
        """Return the value of each placeholder, where a value named `content` takes precedence."""
        merged = {"content": self.content}
        merged.update(self.values)
        return merged


def render_template(template_text: str, context: TemplateContext) -> str:
    """
    Render template by replacing {{key}} placeholders with values.
    """
    rendered = template_text
    for key, value in context.as_mapping().items():
        rendered = rendered.replace(f"{{{{{key}}}}}", value)
    return rendered


def load_template(path: Path) -> str:
    """
    Load a template file from disk.
    """
    return path.read_text(encoding="utf-8")
