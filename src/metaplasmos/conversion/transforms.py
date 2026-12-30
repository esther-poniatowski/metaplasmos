"""
Transformation pipeline for AST manipulation, and the selection of a part of a document.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Iterable, Protocol

from .exceptions import SelectionError
from .nodes import Document, Node, Section


class Transform(Protocol):
    """Callable transform that returns a new Document."""

    def __call__(self, document: Document) -> Document: ...


def apply_transforms(document: Document, transforms: Iterable[Transform]) -> Document:
    """Apply transforms sequentially to the document."""
    current = document
    for transform in transforms:
        current = transform(current)
    return current


@dataclass(frozen=True)
class HeadingSelection:
    """Heading of a source that a part keeps, together with its subtree.

    Parameters
    ----------
    path : tuple[str, ...]
        Texts of the headings from the outermost one to the selected one, as Obsidian joins
        them with ``#`` in a link to a nested heading. Each text after the first names a
        heading below the previous one, at any depth.
    level : int | None
        Level that the selected heading takes, from 1 for the top section; ``None`` keeps the
        level of the heading in the source.
    """

    path: tuple[str, ...]
    level: int | None = 1

    @property
    def label(self) -> str:
        """Heading path as a spec writes it."""
        return "#".join(self.path)


def select_heading(document: Document, selection: HeadingSelection) -> Document:
    """Keep one heading of a document and its subtree, and shift their levels.

    The subtree of a heading runs to the next heading whose level number is less than or equal
    to its own. Every heading of the subtree shifts by the number of levels that brings the
    selected heading to ``selection.level``.

    Parameters
    ----------
    document : Document
        Document read without its title, before its first heading is taken.
    selection : HeadingSelection
        Heading path and level of the part.

    Returns
    -------
    Document
        Document that holds the selected heading and its subtree.

    Raises
    ------
    SelectionError
        If no heading or more than one heading matches the path.

    Examples
    --------
    >>> from metaplasmos.conversion.parser import MarkdownParser
    >>> body = MarkdownParser().read_body("# A\\n\\n## B\\n\\nText.\\n\\n## C\\n")
    >>> part = select_heading(body, HeadingSelection(("A", "B")))
    >>> [(node.level, node.text) for node in part.children if isinstance(node, Section)]
    [(1, 'B')]
    """
    children = document.children
    matches = sorted(set(_match(children, 0, len(children), selection.path)))
    if not matches:
        raise SelectionError(f"no heading matches the path {selection.label!r}")
    if len(matches) > 1:
        raise SelectionError(
            f"{len(matches)} headings match the path {selection.label!r}; "
            "name an enclosing heading to tell them apart"
        )
    start = matches[0]
    kept = children[start : _subtree_end(children, start)]
    if selection.level is not None:
        heading = children[start]
        assert isinstance(heading, Section)
        shift = selection.level - heading.level
        kept = [_shift(node, shift) for node in kept]
    return replace(document, children=list(kept))


def _match(children: list[Node], start: int, end: int, path: tuple[str, ...]) -> list[int]:
    """Return the positions of the headings in ``children[start:end]`` that the path names."""
    found: list[int] = []
    for index in range(start, end):
        node = children[index]
        if not isinstance(node, Section) or node.text != path[0]:
            continue
        if len(path) == 1:
            found.append(index)
        else:
            found.extend(_match(children, index + 1, _subtree_end(children, index), path[1:]))
    return found


def _subtree_end(children: list[Node], start: int) -> int:
    """Return the position after the subtree of the heading at ``start``."""
    heading = children[start]
    assert isinstance(heading, Section)
    for index in range(start + 1, len(children)):
        node = children[index]
        if isinstance(node, Section) and node.level <= heading.level:
            return index
    return len(children)


def _shift(node: Node, shift: int) -> Node:
    """Shift the level of a heading; leave any other block unchanged."""
    if isinstance(node, Section) and shift:
        return replace(node, level=node.level + shift)
    return node
