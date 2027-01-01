"""
Module: `metaplasmos.utils.sequences`

Join and collapse sequences of texts with separators that the caller supplies.

The functions know no markup and no language: the caller passes each separator as text, such as
the printed value of a wording slot, and receives texts. They raise ``ValueError`` for an input
that breaks their rules, so that the caller names the template or the setting in its own error.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

__all__ = ["collapse_ranges", "join_texts", "text_of"]


def text_of(value: Any, context: str) -> str:
    """Return a string or a number as text, rejecting a boolean, ``None`` and a composite value.

    Examples
    --------
    >>> text_of("m1", "name"), text_of(12, "name")
    ('m1', '12')
    """
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        raise ValueError(f"{context} must be a string or a number, not {value!r}")
    return str(value)


def join_texts(items: Sequence[Any], separator: str) -> str:
    """Join strings and numbers with a separator.

    Raises
    ------
    ValueError
        If an item is a boolean, ``None`` or a composite value.

    Examples
    --------
    >>> join_texts(["a", "b", 3], ", ")
    'a, b, 3'
    >>> join_texts([], ", ")
    ''
    """
    return separator.join(text_of(item, f"item {index}") for index, item in enumerate(items))


def collapse_ranges(
    items: Sequence[Any],
    separator: str,
    group: str | None = None,
    ordinal: str | None = None,
    name: str | None = None,
    minimum: int = 3,
) -> list[str]:
    """Print each run of at least ``minimum`` consecutive items as its first and last names.

    Items are either all integers, each its own ordinal and name, or all mappings, read through
    the keys ``ordinal`` and ``name`` and, when given, ``group``. A run is a sequence of items of
    one group whose ordinal rises by one from each item to the next, in the order of the items;
    the function neither sorts nor removes duplicates.

    Parameters
    ----------
    items : Sequence[Any]
        Integers, or mappings that hold the keys named by the other arguments.
    separator : str
        Text between the first and the last name of a run.
    group, ordinal, name : str | None
        Keys of a mapping item; integer items take none of them. Without ``group``, the items
        form one group.
    minimum : int
        Shortest run that prints as a range, from 2.

    Returns
    -------
    list[str]
        One text per range and per item outside a range, in the order of the items.

    Raises
    ------
    ValueError
        If ``minimum`` is not an integer from 2, if the items mix integers and mappings, if an
        integer item receives a key argument, if a mapping item lacks a key or if an ordinal is
        not an integer.

    Examples
    --------
    >>> collapse_ranges([1, 2, 3, 4, 7], "-")
    ['1-4', '7']
    >>> collapse_ranges([1, 2], "-")
    ['1', '2']
    >>> items = [{"kind": "m", "rank": 1, "ref": "m1"}, {"kind": "m", "rank": 2, "ref": "m2"},
    ...          {"kind": "m", "rank": 3, "ref": "m3"}, {"kind": "M", "rank": 4, "ref": "M4"}]
    >>> collapse_ranges(items, "\\u2013", group="kind", ordinal="rank", name="ref")
    ['m1–m3', 'M4']
    """
    if isinstance(minimum, bool) or not isinstance(minimum, int) or minimum < 2:
        raise ValueError(f"minimum must be an integer from 2, not {minimum!r}")
    if len({isinstance(item, Mapping) for item in items}) > 1:
        raise ValueError("the items mix integers and mappings")
    entries = [_entry(item, index, group, ordinal, name) for index, item in enumerate(items)]
    runs: list[list[tuple[Any, int, str]]] = []
    for entry in entries:
        last = runs[-1][-1] if runs else None
        if last is not None and last[0] == entry[0] and last[1] + 1 == entry[1]:
            runs[-1].append(entry)
        else:
            runs.append([entry])
    printed: list[str] = []
    for run in runs:
        if len(run) >= minimum:
            printed.append(f"{run[0][2]}{separator}{run[-1][2]}")
        else:
            printed.extend(entry[2] for entry in run)
    return printed


def _entry(
    item: Any, index: int, group: str | None, ordinal: str | None, name: str | None
) -> tuple[Any, int, str]:
    """Return the group, the ordinal and the name of one item."""
    if isinstance(item, Mapping):
        if ordinal is None or name is None:
            raise ValueError("mapping items need the arguments ordinal and name")
        for key in (group, ordinal, name):
            if key is not None and key not in item:
                raise ValueError(f"item {index} has no key {key!r}")
        rank = item[ordinal]
        label = text_of(item[name], f"the name of item {index}")
        key_group = item[group] if group is not None else None
    elif isinstance(item, int) and not isinstance(item, bool):
        if (group, ordinal, name) != (None, None, None):
            raise ValueError("integer items take no argument group, ordinal or name")
        rank, label, key_group = item, str(item), None
    else:
        raise ValueError(f"item {index} must be an integer or a mapping, not {item!r}")
    if isinstance(rank, bool) or not isinstance(rank, int):
        raise ValueError(f"the ordinal of item {index} must be an integer, not {rank!r}")
    return key_group, rank, label
