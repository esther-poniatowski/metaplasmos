"""Declarations of a record template: its contract, parameters, wording slots and files.

A record template opens with the comment of its template contract, such as
``{# metaplasmos:record-template@3 #}``. Under ``@2`` and ``@3``, a comment ``parameters`` may
follow it, and under ``@3`` a comment ``wording``, in either order. The comment ``wording``
declares the *wording slots* of the template: each fixed text that the template prints, with its
default and, for a text with fields, its placeholders.

Under ``@3``, one pass over the files that the template imports, includes or extends reads the
contract and the slots of each. Each file declares the slots that it reads, the slots of all the
files combine into one set, and only the main template carries the ``interface`` and the
``language`` of that set. :func:`read_template_declarations` returns the declarations without
rendering a record, so that a producer can compare its guide with them.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass, field
from importlib.resources import files
from pathlib import Path
import re
import string
from typing import Any, Mapping

from jinja2 import Environment, FileSystemLoader, nodes
from jinja2.exceptions import TemplateNotFound, TemplateSyntaxError
import yaml

from ._settings import LANGUAGE_TAG
from .exceptions import PackageNotFoundError, RecordError, TemplateNotFoundError
from .read_config import Scalar, TemplateSource

TEMPLATE_CONTRACT_V1 = "metaplasmos:record-template@1"
"""Contract of the variable ``record`` and the four filters."""

TEMPLATE_CONTRACT_V2 = "metaplasmos:record-template@2"
"""Contract ``@1`` and the variable ``parameters``."""

TEMPLATE_CONTRACT = "metaplasmos:record-template@3"
"""Latest contract: the contract ``@2``, the global ``wording`` and the global ``parameters``."""

TEMPLATE_CONTRACTS = (TEMPLATE_CONTRACT_V1, TEMPLATE_CONTRACT_V2, TEMPLATE_CONTRACT)
"""Contracts that the reader implements, in their order; a template declares one of them."""

CONTRACT_NAMES = {"parameters": TEMPLATE_CONTRACT_V2, "wording": TEMPLATE_CONTRACT}
"""Variable of a template, mapped to the first contract that defines it."""

CONTRACT_FILTERS = {
    "escape_markdown": TEMPLATE_CONTRACT_V1,
    "heading": TEMPLATE_CONTRACT_V1,
    "shift_headings": TEMPLATE_CONTRACT_V1,
    "bullet_list": TEMPLATE_CONTRACT_V1,
    "join_list": TEMPLATE_CONTRACT,
    "collapse_ranges": TEMPLATE_CONTRACT,
    "lead_in": TEMPLATE_CONTRACT,
}
"""Filter of a template contract, mapped to the first contract that defines it; the reader
registers each filter under its contract and the later ones."""

PARAMETER_KEYS = frozenset({"default", "choices"})
"""Keys of the declaration of one template parameter."""

SLOT_KEYS = frozenset({"default", "placeholders"})
"""Keys of the declaration of one wording slot."""

_DECLARATION = re.compile(r"\A\s*\{#-?\s*(\S+?)\s*-?#\}")
_HEADER_COMMENT = re.compile(r"\s*\{#-?\s*(parameters|wording):(.*?)-?#\}", re.DOTALL)
_NAME = re.compile(r"[A-Za-z][A-Za-z0-9_]*\Z")
_INTERFACE = re.compile(r"[^\s@]+@[1-9][0-9]*\Z")


@dataclass(frozen=True)
class TemplateParameter:
    """Declaration of one parameter of a template, read from its comment ``parameters``.

    Parameters
    ----------
    name : str
        Name that the template reads as ``parameters.<name>``.
    default : Scalar | None
        Value when the spec sets none; ``None`` for a required parameter.
    choices : tuple[Scalar, ...]
        Values that the parameter admits; empty for any value of the kind of the default.
    """

    name: str
    default: Scalar | None = None
    choices: tuple[Scalar, ...] = ()

    @property
    def required(self) -> bool:
        """Whether the spec must set the value, since the template declares no default."""
        return self.default is None

    def to_dict(self) -> dict[str, Any]:
        """Write the declaration as the comment ``parameters`` holds it."""
        written: dict[str, Any] = {}
        if self.default is not None:
            written["default"] = self.default
        if self.choices:
            written["choices"] = list(self.choices)
        return written


@dataclass(frozen=True)
class WordingSlot:
    """Declaration of one wording slot: a position of fixed text in a template.

    Parameters
    ----------
    name : str
        Name that the template reads as ``wording.<name>``.
    default : str | Mapping[str, str]
        Text of the slot, or, for a table slot, the word of each identifier.
    placeholders : tuple[str, ...]
        Fields of a text slot, in the ``str.format`` syntax; empty for a table slot.
    file : str | None
        Template file that declares the slot, or ``None`` for a slot that every interface
        ``@3`` includes.
    """

    name: str
    default: str | Mapping[str, str]
    placeholders: tuple[str, ...] = ()
    file: str | None = None

    @property
    def kind(self) -> str:
        """``text`` for a slot whose default is a string, ``table`` for a mapping."""
        return "text" if isinstance(self.default, str) else "table"

    def to_dict(self) -> dict[str, Any]:
        """Write the declaration, with the file that declares it."""
        written: dict[str, Any] = {
            "default": self.default if isinstance(self.default, str) else dict(self.default)
        }
        if self.kind == "text":
            written["placeholders"] = list(self.placeholders)
        if self.file is None:
            written["implicit"] = True
        else:
            written["file"] = self.file
        return written


IMPLICIT_SLOTS = {
    "list_separator": WordingSlot("list_separator", ", "),
    "range_separator": WordingSlot("range_separator", "\u2013"),
}
"""Slots that every interface ``@3`` includes, with their defaults; a template declares neither."""


@dataclass(frozen=True)
class WordingDeclaration:
    """Wording slots of a template and of the files that it loads.

    Parameters
    ----------
    interface : str | None
        Identifier of the slot interface, such as ``example-glossary@1``; ``None`` when the
        template holds no comment ``wording``.
    language : str | None
        Language tag of the defaults; ``None`` when the template holds no comment ``wording``.
    slots : Mapping[str, WordingSlot]
        Every slot of the interface, the implicit slots included.
    """

    interface: str | None
    language: str | None
    slots: Mapping[str, WordingSlot] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Write the interface, the language and each slot."""
        return {
            "interface": self.interface,
            "language": self.language,
            "slots": {name: slot.to_dict() for name, slot in self.slots.items()},
        }


@dataclass(frozen=True)
class TemplateDeclarations:
    """Declarations of a record template and of the files that it loads.

    Parameters
    ----------
    contract : str
        Template contract that the main template declares.
    parameters : Mapping[str, TemplateParameter]
        Parameters that the main template declares; empty under ``@1``.
    wording : WordingDeclaration | None
        Wording slots under ``@3``; ``None`` under ``@1`` and ``@2``.
    files : tuple[str, ...]
        Main template, then each file that it imports, includes or extends, under ``@3``, as
        names in the folder of the main template.
    """

    contract: str
    parameters: Mapping[str, TemplateParameter] = field(default_factory=dict)
    wording: WordingDeclaration | None = None
    files: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        """Write the declarations as plain values, such as for a YAML or a JSON output."""
        return {
            "contract": self.contract,
            "parameters": {name: item.to_dict() for name, item in self.parameters.items()},
            "wording": None if self.wording is None else self.wording.to_dict(),
            "files": list(self.files),
        }


def locate(source: TemplateSource, base_dir: Path | None, owner: str) -> Path:
    """Return the file of a template or a file of values, from a path or from a package.

    Parameters
    ----------
    source : TemplateSource
        Path of the file, relative to ``base_dir`` or to the root of its package.
    base_dir : Path | None
        Folder against which a relative path resolves; ``None`` keeps the path as written.
    owner : str
        Kind of the file, such as ``template``, named in the errors.

    Raises
    ------
    TemplateNotFoundError
        If the file does not exist.
    PackageNotFoundError
        If the package is not installed, or is not a folder on disk.
    """
    if source.package is None:
        path = Path(source.path)
        if not path.is_absolute() and base_dir is not None:
            path = base_dir / path
        path = path.resolve()
        if not path.is_file():
            raise TemplateNotFoundError(f"{owner} not found: {path}")
        return path
    try:
        root = files(source.package)
    except ModuleNotFoundError as error:
        raise PackageNotFoundError(
            f"package {source.package!r} of a {owner} is not installed"
        ) from error
    if not isinstance(root, Path):
        raise PackageNotFoundError(
            f"package {source.package!r} is not a folder on disk, so its files cannot be read"
        )
    path = root.joinpath(source.path)
    if not path.is_file():
        raise TemplateNotFoundError(
            f"{owner} {source.path!r} not found in package {source.package!r}"
        )
    return path


def read_template_declarations(
    path: str | Path, package: str | None = None, base_dir: Path | None = None
) -> TemplateDeclarations:
    """Return the declarations of a record template and of the files that it loads.

    Parameters
    ----------
    path : str | Path
        File of the template, or, with ``package``, its path inside that package.
    package : str | None
        Installed package that holds the template, such as the producer of a record.
    base_dir : Path | None
        Folder against which a relative ``path`` resolves; ``None`` keeps the path as written.

    Returns
    -------
    TemplateDeclarations
        Contract, parameters and wording slots, with the names of the files read.

    Raises
    ------
    TemplateNotFoundError
        If the template or a file that it loads is missing.
    PackageNotFoundError
        If ``package`` is not installed.
    RecordError
        If a declaration is invalid.

    Examples
    --------
    >>> import tempfile
    >>> folder = Path(tempfile.mkdtemp())
    >>> _ = (folder / "note.md.j2").write_text(
    ...     "{# metaplasmos:record-template@3 #}\\n"
    ...     "{# wording:\\n  interface: example-note@1\\n  language: en\\n"
    ...     "  slots: {see: {default: 'See {entries}.', placeholders: [entries]}} #}\\n"
    ...     "{{ wording.see(entries=record.refs | join(', ')) }}\\n"
    ... )
    >>> declarations = read_template_declarations(folder / "note.md.j2")
    >>> declarations.wording.slots["see"].placeholders, declarations.files
    (('entries',), ('note.md.j2',))
    """
    template = locate(TemplateSource(path=str(path), package=package), base_dir, "template")
    environment = Environment(loader=FileSystemLoader(template.parent), keep_trailing_newline=True)
    return read_declarations(environment, template.name)


def read_declarations(environment: Environment, name: str) -> TemplateDeclarations:
    """Return the declarations of the template ``name`` of an environment and of its files.

    Raises
    ------
    RecordError
        If a declaration is invalid, if a file reads a name of a later contract, or, under
        ``@3``, if a loaded file breaks a rule of its declarations.
    """
    text = _source(environment, name, None)
    contract = check_contract(text, name)
    comments = _header_comments(text, name)
    _reject_later_comments(comments, contract, name)
    parameters = (
        parse_parameters(comments["parameters"], name) if "parameters" in comments else {}
    )
    tree = _parse(environment, text, name)
    _reject_later_names(tree, contract, name)
    _reject_later_filters(tree, contract, name)
    if contract != TEMPLATE_CONTRACT:
        return TemplateDeclarations(contract=contract, parameters=parameters, files=(name,))
    wording, loaded = _read_files(environment, name, comments.get("wording"), tree)
    return TemplateDeclarations(
        contract=contract, parameters=parameters, wording=wording, files=loaded
    )


def check_contract(text: str, name: str) -> str:
    """Return the template contract that the first comment of a template declares.

    Raises
    ------
    RecordError
        If the template opens without the comment, or declares a contract that the reader does
        not implement.
    """
    match = _DECLARATION.match(text)
    if match is None:
        raise RecordError(
            f"template {name} must open with the comment {{# {TEMPLATE_CONTRACT} #}}"
        )
    if match.group(1) not in TEMPLATE_CONTRACTS:
        raise RecordError(
            f"template {name} declares {match.group(1)}, but this reader implements "
            f"{', '.join(TEMPLATE_CONTRACTS)}"
        )
    return match.group(1)


def declared_parameters(text: str, name: str) -> dict[str, TemplateParameter]:
    """Read the comment ``parameters`` that follows the contract comment of a template.

    A template without that comment declares no parameter.

    Examples
    --------
    >>> text = "{# metaplasmos:record-template@2 #}\\n{# parameters:\\n  form: {default: short} #}"
    >>> declared_parameters(text, "note.md.j2")
    {'form': TemplateParameter(name='form', default='short', choices=())}
    """
    check_contract(text, name)
    comments = _header_comments(text, name)
    return parse_parameters(comments["parameters"], name) if "parameters" in comments else {}


def parse_parameters(body: str, name: str) -> dict[str, TemplateParameter]:
    """Read the YAML body of a comment ``parameters``."""
    context = f"template {name}: the comment parameters"
    declaration = _load_comment(body, "parameters", context)
    if declaration is None:
        return {}
    if not isinstance(declaration, Mapping):
        raise RecordError(f"{context} must map each parameter name to its declaration")
    return {
        str(key): _declared_parameter(str(key), entry, f"{context}, parameter {key}")
        for key, entry in declaration.items()
    }


def format_fields(text: str, context: str) -> tuple[str, ...]:
    """Return the fields of a text in the ``str.format`` syntax, each a plain name.

    Raises
    ------
    RecordError
        If the text is not a valid format string, or if a field is empty or positional, or
        holds an attribute, an index, a conversion or a format specification.

    Examples
    --------
    >>> format_fields("See {entries} and {{braces}}.", "slot see")
    ('entries',)
    """
    try:
        parsed = list(string.Formatter().parse(text))
    except ValueError as error:
        raise RecordError(f"{context}: invalid text {text!r}: {error}") from error
    names: list[str] = []
    for _, field_name, spec, conversion in parsed:
        if field_name is None:
            continue
        if not _NAME.match(field_name) or spec or conversion:
            raise RecordError(
                f"{context}: the field {{{field_name}{'!' + conversion if conversion else ''}"
                f"{':' + spec if spec else ''}}} must be a plain name, without an attribute, "
                "an index, a conversion or a format specification"
            )
        if field_name not in names:
            names.append(field_name)
    return tuple(names)


def _source(environment: Environment, name: str, parent: str | None) -> str:
    """Return the text of a template file of the environment."""
    loader = environment.loader
    assert loader is not None
    try:
        return loader.get_source(environment, name)[0]
    except TemplateNotFound as error:
        owner = "template" if parent is None else f"file loaded by template {parent}"
        raise TemplateNotFoundError(f"{owner} not found: {name}") from error


def _parse(environment: Environment, text: str, name: str) -> nodes.Template:
    """Parse a template file into its syntax tree."""
    try:
        return environment.parse(text, name=name)
    except TemplateSyntaxError as error:
        raise RecordError(f"template {name}: {error}") from error


def _header_comments(text: str, name: str) -> dict[str, str]:
    """Return the body of each comment ``parameters`` and ``wording`` after the contract."""
    opening = _DECLARATION.match(text)
    if opening is None:
        return {}
    comments: dict[str, str] = {}
    position = opening.end()
    while (match := _HEADER_COMMENT.match(text, position)) is not None:
        kind = match.group(1)
        if kind in comments:
            raise RecordError(f"template {name} holds two comments {kind}")
        comments[kind] = match.group(2)
        position = match.end()
    return comments


def _reject_later_comments(comments: Mapping[str, str], contract: str, name: str) -> None:
    """Reject a comment that a later contract defines, such as ``wording`` under ``@2``."""
    for kind in comments:
        first = CONTRACT_NAMES[kind]
        if _later(first, contract):
            raise RecordError(
                f"template {name} declares {contract}, whose templates take no comment {kind}; "
                f"declare {first}"
            )


def _reject_later_names(tree: nodes.Template, contract: str, name: str) -> None:
    """Reject a read of a variable that a later contract defines, such as ``wording`` under ``@2``.

    A variable that the file assigns itself, as a ``set``, a loop or a macro argument, is its
    own and no read of the contract.
    """
    own = {node.name for node in tree.find_all(nodes.Name) if node.ctx in ("store", "param")}
    for node in tree.find_all(nodes.Name):
        first = CONTRACT_NAMES.get(node.name)
        if node.ctx == "load" and first is not None and node.name not in own:
            if _later(first, contract):
                raise RecordError(
                    f"template {name} declares {contract} and reads {node.name}, which "
                    f"{first} defines; declare {first}"
                )


def _reject_later_filters(tree: nodes.Template, contract: str, name: str) -> None:
    """Reject a filter that a later contract defines, such as ``join_list`` under ``@2``."""
    for node in tree.find_all(nodes.Filter):
        first = CONTRACT_FILTERS.get(node.name)
        if first is not None and _later(first, contract):
            raise RecordError(
                f"template {name} declares {contract} and applies the filter {node.name}, "
                f"which {first} defines; declare {first}"
            )


def _later(contract: str, than: str) -> bool:
    """Return whether a contract comes after another in :data:`TEMPLATE_CONTRACTS`."""
    return TEMPLATE_CONTRACTS.index(contract) > TEMPLATE_CONTRACTS.index(than)


def _read_files(
    environment: Environment, main: str, main_comment: str | None, main_tree: nodes.Template
) -> tuple[WordingDeclaration, tuple[str, ...]]:
    """Read the slots of a template ``@3`` and of every file that it loads, in one pass.

    Raises
    ------
    RecordError
        If a loaded file declares no contract, a later contract, parameters, an ``interface``
        or a ``language``; if a file reads a slot that it does not declare; if two files
        declare one slot differently; or if a file loads another by a computed name.
    """
    interface, language, own = (
        _parse_wording(main_comment, main, main=True)
        if main_comment is not None
        else (None, None, {})
    )
    slots: dict[str, WordingSlot] = dict(IMPLICIT_SLOTS)
    order: list[str] = []
    pending: list[tuple[str, nodes.Template, dict[str, WordingSlot]]] = [(main, main_tree, own)]
    seen = {main}
    while pending:
        name, tree, declared = pending.pop(0)
        order.append(name)
        _combine(slots, declared, name)
        _check_reads(tree, declared, name)
        for loaded in _loaded_names(tree, name):
            if loaded in seen:
                continue
            seen.add(loaded)
            pending.append(_read_loaded(environment, loaded, name))
    if interface is None and len(slots) > len(IMPLICIT_SLOTS):
        raise RecordError(
            f"template {main} holds no comment wording with interface and language, but its "
            "files declare slots"
        )
    return WordingDeclaration(interface=interface, language=language, slots=slots), tuple(order)


def _read_loaded(
    environment: Environment, name: str, parent: str
) -> tuple[str, nodes.Template, dict[str, WordingSlot]]:
    """Read the contract, the comments and the slots of a file that a template loads."""
    text = _source(environment, name, parent)
    if _DECLARATION.match(text) is None:
        raise RecordError(
            f"file {name}, loaded by template {parent}, must open with the comment of its "
            f"contract, such as {{# {TEMPLATE_CONTRACT} #}}"
        )
    contract = check_contract(text, name)
    comments = _header_comments(text, name)
    _reject_later_comments(comments, contract, name)
    if "parameters" in comments:
        raise RecordError(
            f"file {name}, loaded by template {parent}, holds a comment parameters; the main "
            "template alone declares the parameters"
        )
    tree = _parse(environment, text, name)
    _reject_later_names(tree, contract, name)
    _reject_later_filters(tree, contract, name)
    declared: dict[str, WordingSlot] = {}
    if "wording" in comments:
        _, _, declared = _parse_wording(comments["wording"], name, main=False)
    return name, tree, declared


def _loaded_names(tree: nodes.Template, name: str) -> Iterator[str]:
    """Yield the name of each file that a template imports, includes or extends.

    Raises
    ------
    RecordError
        If a file is loaded by a computed name, which no pass before the render can follow.
    """
    for node in tree.find_all((nodes.Import, nodes.FromImport, nodes.Include, nodes.Extends)):
        assert isinstance(node, (nodes.Import, nodes.FromImport, nodes.Include, nodes.Extends))
        target = node.template
        values: list[Any]
        if isinstance(target, nodes.Const):
            values = [target.value]
        elif isinstance(target, (nodes.List, nodes.Tuple)) and all(
            isinstance(item, nodes.Const) for item in target.items
        ):
            values = [item.value for item in target.items]  # type: ignore[attr-defined]
        else:
            values = []
        if not values or not all(isinstance(value, str) for value in values):
            raise RecordError(
                f"template {name} loads a file by a computed name, at line {node.lineno}; "
                "name the file in the template"
            )
        yield from values


def _check_reads(tree: nodes.Template, declared: Mapping[str, WordingSlot], name: str) -> None:
    """Reject a read ``wording.<slot>`` of a slot that the file itself does not declare.

    A read by a computed name, ``wording[name]``, is checked when the template renders.
    """
    for node in tree.find_all((nodes.Getattr, nodes.Getitem)):
        assert isinstance(node, (nodes.Getattr, nodes.Getitem))
        base = node.node
        if not (isinstance(base, nodes.Name) and base.name == "wording" and base.ctx == "load"):
            continue
        if isinstance(node, nodes.Getattr):
            slot = node.attr
        elif isinstance(node.arg, nodes.Const) and isinstance(node.arg.value, str):
            slot = node.arg.value
        else:
            continue
        if slot not in declared and slot not in IMPLICIT_SLOTS:
            raise RecordError(
                f"template {name} reads wording.{slot}, which it does not declare; it "
                f"declares: {', '.join(sorted(declared)) or 'none'}"
            )


def _combine(
    slots: dict[str, WordingSlot], declared: Mapping[str, WordingSlot], name: str
) -> None:
    """Add the slots of one file, and reject a slot that another file declares differently."""
    for slot_name, slot in declared.items():
        known = slots.get(slot_name)
        if known is None:
            slots[slot_name] = slot
        elif (known.default, set(known.placeholders)) != (slot.default, set(slot.placeholders)):
            raise RecordError(
                f"template {name} declares the slot {slot_name} with another default or other "
                f"placeholders than {known.file}"
            )


def _parse_wording(
    body: str, name: str, main: bool
) -> tuple[str | None, str | None, dict[str, WordingSlot]]:
    """Read the YAML body of a comment ``wording``: its interface, its language and its slots."""
    context = f"template {name}: the comment wording"
    declaration = _load_comment(body, "wording", context)
    if not isinstance(declaration, Mapping):
        raise RecordError(f"{context} must be a mapping of interface, language and slots")
    allowed = {"interface", "language", "slots"} if main else {"slots"}
    unknown = sorted(str(key) for key in declaration if key not in allowed)
    if unknown:
        hint = "" if main else "; the main template alone carries interface and language"
        raise RecordError(f"{context} holds unknown key(s): {', '.join(unknown)}{hint}")
    interface = language = None
    if main:
        interface, language = declaration.get("interface"), declaration.get("language")
        if not isinstance(interface, str) or not isinstance(language, str):
            raise RecordError(f"{context} needs a string interface and a string language")
        if not _INTERFACE.match(interface):
            raise RecordError(
                f"{context}: interface {interface!r} must name the interface and its version, "
                "such as example-glossary@1"
            )
        if not LANGUAGE_TAG.match(language):
            raise RecordError(f"{context}: {language!r} is not a language tag, such as en")
    entries = declaration.get("slots") or {}
    if not isinstance(entries, Mapping):
        raise RecordError(f"{context}: slots must map each slot name to its declaration")
    slots = {
        str(key): _declared_slot(str(key), entry, name, f"{context}, slot {key}")
        for key, entry in entries.items()
    }
    return interface, language, slots


def _declared_slot(slot: str, entry: Any, name: str, context: str) -> WordingSlot:
    """Read the declaration of one slot: a mapping of ``default`` and ``placeholders``."""
    if slot in IMPLICIT_SLOTS:
        raise RecordError(f"{context}: the contract {TEMPLATE_CONTRACT} declares this slot")
    if not _NAME.match(slot):
        raise RecordError(f"{context}: a slot name is a letter followed by letters, digits or _")
    if not isinstance(entry, Mapping):
        raise RecordError(f"{context} must be a mapping of {', '.join(sorted(SLOT_KEYS))}")
    unknown = sorted(str(key) for key in entry if key not in SLOT_KEYS)
    if unknown:
        raise RecordError(f"{context} declares unknown key(s): {', '.join(unknown)}")
    if "default" not in entry:
        raise RecordError(f"{context} needs a default, whose kind fixes the kind of the slot")
    default = entry["default"]
    placeholders = entry.get("placeholders", [])
    if isinstance(default, Mapping):
        if not all(
            isinstance(key, str) and isinstance(word, str) for key, word in default.items()
        ):
            raise RecordError(f"{context}: each key and each word of a table must be a string")
        if "placeholders" in entry:
            raise RecordError(f"{context}: a table slot takes no placeholders")
        return WordingSlot(slot, dict(default), (), name)
    if not isinstance(default, str):
        raise RecordError(f"{context}: default must be a string or a mapping of strings")
    if not isinstance(placeholders, list) or not all(
        isinstance(item, str) and _NAME.match(item) for item in placeholders
    ):
        raise RecordError(f"{context}: placeholders must be a list of names")
    fields = format_fields(default, f"{context}, default")
    if set(fields) != set(placeholders):
        raise RecordError(
            f"{context}: the fields of the default, {_braced(fields)}, differ from the "
            f"placeholders, {_braced(placeholders)}"
        )
    return WordingSlot(slot, default, tuple(placeholders), name)


def _braced(names: Any) -> str:
    """Return field names written as ``{name}``, or ``none``."""
    return ", ".join(f"{{{item}}}" for item in names) or "none"


def _load_comment(body: str, kind: str, context: str) -> Any:
    """Read the YAML body of a declaration comment."""
    try:
        return yaml.safe_load(f"{kind}:" + body)[kind]
    except yaml.YAMLError as error:
        raise RecordError(f"{context} holds invalid YAML: {error}") from error


def _declared_parameter(name: str, entry: Any, context: str) -> TemplateParameter:
    """Read the declaration of one parameter: a mapping of ``default`` and ``choices``."""
    if entry is None:
        entry = {}
    if not isinstance(entry, Mapping):
        raise RecordError(f"{context} must be a mapping of {', '.join(sorted(PARAMETER_KEYS))}")
    unknown = sorted(str(key) for key in entry if key not in PARAMETER_KEYS)
    if unknown:
        raise RecordError(f"{context} declares unknown key(s): {', '.join(unknown)}")
    default = entry.get("default")
    if "default" in entry and not _is_scalar(default):
        raise RecordError(f"{context}: default must be a string, a number or a boolean")
    choices = entry.get("choices", [])
    if not isinstance(choices, list) or not all(_is_scalar(item) for item in choices):
        raise RecordError(f"{context}: choices must be a list of strings, numbers or booleans")
    if "choices" in entry and not choices:
        raise RecordError(f"{context}: choices must list at least one value")
    if default is not None and choices and default not in choices:
        raise RecordError(f"{context}: default {default!r} is not one of its choices")
    return TemplateParameter(name=name, default=default, choices=tuple(choices))


def _is_scalar(value: Any) -> bool:
    """Return whether a value is a string, a number or a boolean."""
    return isinstance(value, (str, int, float, bool))
