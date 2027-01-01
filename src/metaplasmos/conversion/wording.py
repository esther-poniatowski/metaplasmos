"""Values of the wording slots of a record template: their files, their checks and their reads.

The template declares its slots, as :mod:`metaplasmos.conversion.record_templates` reads them;
the specification supplies values per language in ``read.records.wording``, and the key
``language`` selects one language. The reader checks every value against the declared slots
before the template renders, then gives the template the global ``wording``:

- a text slot without placeholders prints as ``{{ wording.name }}``;
- a text slot with placeholders is called with one keyword argument per placeholder;
- a table slot is indexed by an identifier, and returns ``none`` for an identifier it lacks.

The fixed text of a value prints as literal text, whereas the text passed to a placeholder reads
as Markdown.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import string
from typing import Any, Callable, Mapping
import warnings

import yaml

from ._settings import LANGUAGE_TAG
from .exceptions import FileFormatError, RecordError
from .read_config import WordingEntry, as_wording_values
from .record_templates import (
    IMPLICIT_SLOTS,
    WordingDeclaration,
    WordingSlot,
    format_fields,
    locate,
)

WORDING_VALUES_SCHEMA = "metaplasmos:wording-values@1"
"""Format of a file of values, declared by its first key ``_schema``."""

VALUES_FILE_KEYS = frozenset({"_schema", "interface", "values"})
"""Keys of a file of values."""


@dataclass(frozen=True)
class ValueSet:
    """Values of the slots of one contract, with the place that each comes from.

    Parameters
    ----------
    values : Mapping[str, Mapping[str, Any]]
        Value of each slot, by language tag then slot name: the values of the file, overridden
        slot by slot, and entry by entry in a table, by the values of the specification.
    interfaces : tuple[tuple[str, str], ...]
        Interface named by each source of values, with the key or the file that names it.
    """

    values: Mapping[str, Mapping[str, Any]]
    interfaces: tuple[tuple[str, str], ...] = ()


def load_values(
    entry: WordingEntry | None, contract: str, base_dir: Path | None
) -> ValueSet:
    """Return the values of a contract: its file of values, under the values of the entry.

    Raises
    ------
    TemplateNotFoundError
        If the file of values is missing.
    PackageNotFoundError
        If the package of the file of values is not installed.
    RecordError
        If the file is not a file of values.
    """
    if entry is None:
        return ValueSet(values={})
    key = f"read.records.wording.{contract}"
    interfaces: list[tuple[str, str]] = []
    if entry.interface is not None:
        interfaces.append((f"{key}.interface", entry.interface))
    file_values: dict[str, dict[str, Any]] = {}
    if entry.values_file is not None:
        path = locate(entry.values_file, base_dir, "file of values")
        interface, file_values = _read_values_file(path)
        interfaces.append((str(path), interface))
    merged = {language: dict(slots) for language, slots in file_values.items()}
    for language, slots in entry.values.items():
        target = merged.setdefault(_same_tag(language, merged), {})
        for slot, value in slots.items():
            if isinstance(value, Mapping) and isinstance(target.get(slot), Mapping):
                target[slot] = {**target[slot], **value}
            else:
                target[slot] = value
    return ValueSet(values=merged, interfaces=tuple(interfaces))


def check_values(
    declaration: WordingDeclaration, value_set: ValueSet, contract: str, template: str
) -> None:
    """Check every value of every language against the declared slots, before any write.

    Raises
    ------
    RecordError
        If the values name an interface other than that of the template, name an undeclared
        slot, hold a value of another kind than its default, a table key or entry that is not
        a string, or a text whose fields differ from the declared placeholders.
    """
    key = f"read.records.wording.{contract}"
    for owner, interface in value_set.interfaces:
        if interface != declaration.interface:
            raise RecordError(
                f"{owner}: the values fill the interface {interface}, but template {template} "
                f"declares {declaration.interface or 'no interface'}"
            )
    declared = ", ".join(sorted(declaration.slots)) or "none"
    for language, slots in value_set.values.items():
        for name, value in slots.items():
            context = f"{key}.values.{language}.{name}"
            slot = declaration.slots.get(name)
            if slot is None:
                raise RecordError(
                    f"{context}: template {template} declares no slot {name}; it declares: "
                    f"{declared}"
                )
            _check_value(slot, value, context)


def resolve(
    declaration: WordingDeclaration,
    values: Mapping[str, Mapping[str, Any]],
    language: str | None,
    contract: str,
    template: str,
) -> dict[str, str | dict[str, str]]:
    """Return the printed value of each slot under a language, and warn of each default used.

    The tags of the language, then each tag without its last subtag, are read in turn. A tag
    that matches the language of the defaults ends the search without a warning. Without a
    language, every slot takes its default and the reader does not warn.
    """
    chain = _fallback_chain(language) if language is not None else []
    defaults_tag = declaration.language
    resolved: dict[str, str | dict[str, str]] = {}
    missing: list[str] = []
    for name, slot in declaration.slots.items():
        found: list[Any] = []
        reaches_defaults = False
        for tag in chain:
            slots = _values_for(values, tag)
            if name in slots:
                found.append(slots[name])
            if defaults_tag is not None and tag.lower() == defaults_tag.lower():
                reaches_defaults = True
                break
        if isinstance(slot.default, str):
            if found:
                resolved[name] = found[0]
            else:
                resolved[name] = slot.default
                if chain and not reaches_defaults and slot.file is not None:
                    missing.append(name)
            continue
        table = dict(slot.default)
        for layer in reversed(found):
            table.update(layer)
        given = set().union(*(layer.keys() for layer in found)) if found else set()
        absent = sorted(set(slot.default) - given)
        if chain and not reaches_defaults and absent:
            missing.append(f"{name} ({', '.join(absent)})" if found else name)
        resolved[name] = table
    if missing:
        warnings.warn(
            f"template {template} of {contract}: no value in {language} for "
            f"{', '.join(missing)}; the defaults in {defaults_tag} print",
            UserWarning,
            stacklevel=2,
        )
    return resolved


class Wording:
    """Global ``wording`` of a template ``@3``: the printed value of each declared slot.

    Parameters
    ----------
    slots : Mapping[str, WordingSlot]
        Declared slots, the implicit slots included.
    values : Mapping[str, str | Mapping[str, str]]
        Printed value of each slot, as :func:`resolve` returns them.
    template : str
        Main template, named in the errors.
    literal : Callable[[str], str]
        Function that writes a text so that it reads as literal text, such as the marker of
        ``escape_markdown``.
    """

    def __init__(
        self,
        slots: Mapping[str, WordingSlot],
        values: Mapping[str, str | Mapping[str, str]],
        template: str,
        literal: Callable[[str], str],
    ) -> None:
        self._slots = slots
        self._values = values
        self._template = template
        self._literal = literal

    def read(self, name: Any) -> Any:
        """Return the value of a slot for the template: a text, a call or a table.

        Raises
        ------
        RecordError
            If the template declares no slot of that name.
        """
        slot = self._slots.get(name) if isinstance(name, str) else None
        if slot is None:
            raise RecordError(
                f"template {self._template} reads wording.{name}, which no file of the "
                f"template declares; they declare: {', '.join(sorted(self._slots))}"
            )
        value = self._values[slot.name]
        if isinstance(value, Mapping):
            return TableSlot(slot.name, value, self._literal)
        text = TextSlot(slot, value, self._template, self._literal)
        # A text without placeholders prints at once, with {{ and }} read as braces.
        return text if slot.placeholders else text()

    def __str__(self) -> str:
        raise RecordError(
            f"template {self._template} prints wording itself; print one slot, as "
            "wording.<name>"
        )


class TextSlot:
    """Text slot with placeholders, which a template calls with one argument per placeholder."""

    def __init__(
        self, slot: WordingSlot, value: str, template: str, literal: Callable[[str], str]
    ) -> None:
        self._slot = slot
        self._value = value
        self._template = template
        self._literal = literal

    def __call__(self, **arguments: Any) -> str:
        """Return the text with each placeholder replaced by its argument, read as Markdown.

        Raises
        ------
        RecordError
            If an argument is missing or undeclared, or is not a string or a number.
        """
        expected = set(self._slot.placeholders)
        given = set(arguments)
        if given != expected:
            missing, extra = sorted(expected - given), sorted(given - expected)
            parts = [f"missing {', '.join(missing)}"] * bool(missing) + [
                f"undeclared {', '.join(extra)}"
            ] * bool(extra)
            raise RecordError(
                f"template {self._template} calls wording.{self._slot.name} with "
                f"{'; '.join(parts)}; its placeholders are {', '.join(self._slot.placeholders)}"
            )
        pieces: list[str] = []
        for literal_text, field_name, _, _ in string.Formatter().parse(self._value):
            pieces.append(_literal_text(literal_text, self._literal))
            if field_name is not None:
                argument = arguments[field_name]
                if isinstance(argument, bool) or not isinstance(argument, (str, int, float)):
                    raise RecordError(
                        f"template {self._template} passes {argument!r} to the placeholder "
                        f"{field_name} of wording.{self._slot.name}; pass a text"
                    )
                pieces.append(str(argument))
        return "".join(pieces)

    def __str__(self) -> str:
        raise RecordError(
            f"template {self._template} prints wording.{self._slot.name} without a call; call "
            f"it as wording.{self._slot.name}("
            + ", ".join(f"{name}=..." for name in self._slot.placeholders)
            + ")"
        )


class TableSlot:
    """Table slot, which a template indexes by an identifier declared by a record."""

    def __init__(self, name: str, table: Mapping[str, str], literal: Callable[[str], str]) -> None:
        self._name = name
        self._table = table
        self._literal = literal

    def lookup(self, identifier: Any) -> str | None:
        """Return the word of an identifier, or ``None`` for an identifier absent from it."""
        word = self._table.get(identifier) if isinstance(identifier, str) else None
        return None if word is None else _literal_text(word, self._literal)

    def __str__(self) -> str:
        raise RecordError(
            f"wording.{self._name} is a table; index it by an identifier, as "
            f"wording.{self._name}[record.kind]"
        )


def _literal_text(text: str, literal: Callable[[str], str]) -> str:
    """Write a fixed text as literal text; an empty text stays empty."""
    return literal(text) if text else ""


def _check_value(slot: WordingSlot, value: Any, context: str) -> None:
    """Check one value against its slot: its kind, its table entries or its fields."""
    if isinstance(slot.default, Mapping):
        if not isinstance(value, Mapping):
            raise RecordError(f"{context} must be a table of words, as its default, not {value!r}")
        for identifier, word in value.items():
            if not isinstance(identifier, str) or not isinstance(word, str):
                raise RecordError(
                    f"{context}: each identifier and each word of a table must be a string, "
                    f"not {identifier!r}: {word!r}"
                )
        return
    if not isinstance(value, str):
        raise RecordError(f"{context} must be a text, as its default, not {value!r}")
    fields = format_fields(value, context)
    if set(fields) != set(slot.placeholders):
        undeclared = sorted(set(fields) - set(slot.placeholders))
        missing = sorted(set(slot.placeholders) - set(fields))
        details = [f"undeclared {', '.join(undeclared)}"] * bool(undeclared) + [
            f"missing {', '.join(missing)}"
        ] * bool(missing)
        raise RecordError(
            f"{context}: the fields differ from the placeholders "
            f"{', '.join(slot.placeholders) or 'none'} of the slot: {'; '.join(details)}"
        )


def _read_values_file(path: Path) -> tuple[str, dict[str, dict[str, Any]]]:
    """Read a file of values: its ``_schema``, its interface and its values by language."""
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as error:
        raise FileFormatError(f"{path}: invalid YAML: {error}") from error
    if not isinstance(data, dict) or not data or next(iter(data)) != "_schema":
        raise FileFormatError(
            f"{path}: a file of values opens with the key _schema: {WORDING_VALUES_SCHEMA}"
        )
    if data["_schema"] != WORDING_VALUES_SCHEMA:
        raise FileFormatError(
            f"{path}: _schema is {data['_schema']!r}; a file of values declares "
            f"{WORDING_VALUES_SCHEMA}"
        )
    unknown = sorted(str(key) for key in data if key not in VALUES_FILE_KEYS)
    if unknown:
        raise FileFormatError(f"{path}: unknown key(s) {', '.join(unknown)}")
    interface = data.get("interface")
    if not isinstance(interface, str):
        raise FileFormatError(f"{path}: a file of values names its interface, as a string")
    try:
        values = as_wording_values(data.get("values"), f"{path}: values")
    except (TypeError, ValueError) as error:
        raise FileFormatError(str(error)) from error
    return interface, values


def _fallback_chain(language: str) -> list[str]:
    """Return a language tag, then each tag without its last subtag.

    Examples
    --------
    >>> _fallback_chain("fr-CA-x")
    ['fr-CA-x', 'fr-CA', 'fr']
    """
    assert LANGUAGE_TAG.match(language)
    parts = language.split("-")
    return ["-".join(parts[:count]) for count in range(len(parts), 0, -1)]


def _values_for(values: Mapping[str, Mapping[str, Any]], tag: str) -> Mapping[str, Any]:
    """Return the values of a language tag, compared without regard to case."""
    for key, slots in values.items():
        if key.lower() == tag.lower():
            return slots
    return {}


def _same_tag(tag: str, values: Mapping[str, Any]) -> str:
    """Return the key of ``values`` that names the tag without regard to case, else the tag."""
    for key in values:
        if key.lower() == tag.lower():
            return key
    return tag

