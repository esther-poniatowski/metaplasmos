"""Assembly of the main Markdown note of a document: the group ``write.markdown.assembly``.

The main note embeds the part files of the document, in the order of the parts, inside a
template whose ``{{key}}`` placeholders the renderer of :mod:`metaplasmos.pipeline.templates`
fills. Each embed is a Markdown link ``![](PATH)``, in which PATH is the path of the part
relative to the main note, so that the note keeps its embeds wherever its folder moves. A
path that holds a character of :data:`LINK_BREAKING_CHARACTERS` has no embed.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import os
from pathlib import Path
from typing import Mapping, Sequence

from metaplasmos.pipeline.templates import (
    DocumentMetadata,
    TemplateContext,
    load_template,
    render_template,
)

LINK_BREAKING_CHARACTERS: frozenset[str] = frozenset("#^[]|")
"""Characters that Obsidian reads in a link as syntax, so that no link reaches a note whose path
holds one: ``#`` opens a heading, ``^`` a block, ``[`` and ``]`` a link, and ``|`` an alias.
Obsidian decodes no escape of them."""

_PATH_ESCAPES = {" ": "%20"}
"""Characters of a path that a Markdown link destination cannot hold as written, with their
escapes: a space ends the destination."""


def link_breaking_characters(path: Path) -> list[str]:
    """Return the characters of a path that no link of Obsidian can reach, in sorted order.

    Examples
    --------
    >>> link_breaking_characters(Path("notes/a#b|c.md"))
    ['#', '|']
    """
    return sorted(set(path.as_posix()) & LINK_BREAKING_CHARACTERS)


def embed_path(path: Path) -> str:
    """Write a relative path as the destination of a Markdown link.

    Raises
    ------
    ValueError
        If the path holds a character of :data:`LINK_BREAKING_CHARACTERS`.

    Examples
    --------
    >>> embed_path(Path("part one/notes (2).md"))
    'part%20one/notes%20(2).md'
    """
    unreachable = link_breaking_characters(path)
    if unreachable:
        raise ValueError(
            f"no link of Obsidian reaches {path.as_posix()!r}, which holds {' '.join(unreachable)}"
        )
    text = path.as_posix()
    for char, escape in _PATH_ESCAPES.items():
        text = text.replace(char, escape)
    return text


def embed_relpath(part: Path, main_output: Path) -> Path:
    """Return the path of a part file relative to the folder of the main note."""
    return Path(os.path.relpath(Path(part).resolve(), main_output.parent.resolve()))


def build_embeds(part_outputs: Sequence[Path], *, main_output: Path) -> str:
    """Return one embed per part file, with its path relative to the main note.

    Two embeds are separated by a blank line, so that each embed forms its own paragraph.

    Examples
    --------
    >>> parts = [Path("out/a.md"), Path("out/sub/b.md")]
    >>> print(build_embeds(parts, main_output=Path("out/main.md")))
    ![](a.md)
    <BLANKLINE>
    ![](sub/b.md)
    """
    embeds = [f"![]({embed_path(embed_relpath(part, main_output))})" for part in part_outputs]
    return "\n\n".join(embeds)


@dataclass(frozen=True)
class MarkdownAssembly:
    """Form of the main Markdown note of a document.

    Parameters
    ----------
    template : Path
        Markdown template that contains the placeholder ``{{content}}``.
    template_vars : Mapping[str, str]
        Further placeholders of the template, by name.
    """

    template: Path
    template_vars: Mapping[str, str] = field(default_factory=dict)

    def values(self, metadata: DocumentMetadata) -> dict[str, str]:
        """Return the value of each placeholder other than ``{{content}}``.

        The title, the author and the date are written as plain text; an absent value gives
        an empty text.
        """
        values = {
            "title": metadata.title or "",
            "author": metadata.author or "",
            "date": metadata.date or "",
        }
        values.update(self.template_vars)
        return values

    def render(
        self, part_outputs: Sequence[Path], main_output: Path, metadata: DocumentMetadata
    ) -> str:
        """Render the main note that embeds the part files, without writing it."""
        content = build_embeds(part_outputs, main_output=main_output)
        context = TemplateContext(content=content, values=self.values(metadata))
        return render_template(load_template(self.template), context)
