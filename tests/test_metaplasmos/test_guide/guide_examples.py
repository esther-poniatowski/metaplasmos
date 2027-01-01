"""Read the examples of the guide and run them.

An example opens with the comment ``<!-- example: <name> -->`` on a line of its own and closes with
``<!-- /example -->``. Each fenced block inside it names its role after its language, as in
``yaml settings``. The opening ``<!-- example: <name> (uses <earlier>) -->`` also writes the files
of an earlier example of the file. The comment ``<!-- example: none (<reason>) -->`` exempts the
next fenced block. Every other fenced block of a guide file is a problem, in any language and at
any indentation.
The convention, with the list of roles, is documented in ``docs/guide/development.md``.
"""

from __future__ import annotations

import contextlib
import os
import re
import shlex
import warnings
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterator

import yaml
from merismos import Region, content_view, segment
from typer.testing import CliRunner

from metaplasmos import convert_file, convert_spec, convert_string, read_template_declarations
from metaplasmos.cli import app
from metaplasmos.config.validate import validate_spec
from metaplasmos.conversion import restore_transforms, snapshot_transforms
from metaplasmos.conversion.config import ConversionConfig
from metaplasmos.conversion.engine import OutputFormat

ROOT = Path(__file__).resolve().parents[3]
GUIDE_FILES: tuple[Path, ...] = (
    *sorted((ROOT / "docs" / "guide").glob("*.md")),
    ROOT / "README.md",
)

# Each role admits the languages listed here; None admits any language. The argument of a role is
# required, optional or absent.
ROLE_LANGUAGES: dict[str, frozenset[str] | None] = {
    "settings": frozenset({"yaml"}),
    "spec": frozenset({"yaml"}),
    "template": frozenset({"jinja"}),
    "file": None,
    "input": frozenset({"markdown", "yaml"}),
    "output": None,
    "warning": frozenset({"text"}),
    "error": frozenset({"text"}),
    "python": frozenset({"python"}),
    "command": frozenset({"sh", "bash"}),
}
ROLE_ARGUMENT: dict[str, str] = {
    "settings": "absent",
    "spec": "absent",
    "template": "required",
    "file": "required",
    "input": "optional",
    "output": "optional",
    "warning": "required",
    "error": "required",
    "python": "absent",
    "command": "absent",
}
WRITERS: dict[str, OutputFormat] = {"tex": "latex", "latex": "latex", "markdown": "markdown"}

_MARKER = re.compile(r"^[ \t]*<!--[ \t]*(/?)example(?::[ \t]*(.*?))?[ \t]*-->[ \t]*$", re.M)
_EXEMPTION = re.compile(r"none[ \t]*\((.+)\)$")
_NAMED = re.compile(r"([a-z0-9][a-z0-9-]*)(?:[ \t]+\(uses[ \t]+([a-z0-9][a-z0-9-]*)\))?$")


@dataclass(frozen=True)
class Block:
    """One fenced block of an example, with its role and the argument of the role."""

    line: int
    language: str
    role: str
    argument: str | None
    text: str


@dataclass
class Example:
    """The fenced blocks between the opening and the closing comment of one example."""

    path: Path
    name: str
    line: int
    uses: Example | None = None
    blocks: list[Block] = field(default_factory=list)

    @property
    def label(self) -> str:
        """Name the example by its file and its name, as in the ids of the tests."""
        return f"{self.path.name}::{self.name}"

    def of(self, role: str) -> list[Block]:
        """Return the blocks of one role, in their order in the file."""
        return [block for block in self.blocks if block.role == role]

    def files(self) -> list[Block]:
        """Return the blocks written to the folder: those of the used example, then its own."""
        inherited = self.uses.files() if self.uses is not None else []
        return inherited + self.of("file") + self.of("template")


@dataclass
class GuideFile:
    """The examples and the problems of one guide file."""

    path: Path
    examples: list[Example] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)


class ExampleFailure(AssertionError):
    """An example whose run disagrees with what the guide states."""


# The walk handles every form of marker in one loop, so that each problem names its line.
def read_guide(  # pylint: disable=too-many-branches
    path: Path, text: str | None = None
) -> GuideFile:
    """Return the examples of a guide file and each problem of its marking.

    Parameters
    ----------
    path : Path
        File of the guide, which names the examples and the problems.
    text : str, optional
        Text of the file; the file is read when it is omitted.
    """
    source = path.read_text(encoding="utf-8") if text is None else text
    guide = GuideFile(path=path)
    fences = sorted(_fences(segment(source, "markdown")), key=lambda region: region.range.start)
    inside = [(region.range.start, region.range.end) for region in fences]
    events: list[tuple[int, str, Any]] = [
        (region.range.start, "fence", region) for region in fences
    ]
    for match in _MARKER.finditer(source):
        if not any(start <= match.start() < end for start, end in inside):
            events.append((match.start(), "marker", match))
    events.sort(key=lambda event: event[0])

    def problem(offset: int, message: str) -> None:
        guide.problems.append(f"{path.name}:{_line(source, offset)}: {message}")

    current: Example | None = None
    current_offset = 0
    exemption: int | None = None
    names: set[str] = set()
    closed: dict[str, Example] = {}
    for offset, kind, item in events:
        if kind == "fence":
            if current is not None:
                block = _block(source, item, problem)
                if block is not None:
                    current.blocks.append(block)
            elif exemption is not None:
                exemption = None
            else:
                info = item.attributes.get("info") or "untyped"
                problem(
                    offset, f"a fenced block ({info}) belongs to no example and has no exemption"
                )
            continue
        closing, value = item.group(1), (item.group(2) or "").strip()
        if exemption is not None:
            problem(exemption, "an exemption must be followed by a fenced block")
            exemption = None
        if closing:
            if current is None:
                problem(offset, "a closing comment closes no example")
            elif not current.blocks:
                problem(current_offset, f"the example {current.name} holds no fenced block")
            else:
                guide.examples.append(current)
                closed[current.name] = current
            current = None
            continue
        if current is not None:
            problem(current_offset, f"the example {current.name} is not closed")
            current = None
        if value.startswith("none"):
            exempt = _EXEMPTION.match(value)
            if exempt is None:
                problem(offset, "an exemption states its reason, as in none (environment command)")
            exemption = offset
            continue
        named = _NAMED.match(value)
        if named is None:
            problem(offset, f"an example name is lower case letters, digits and -, not {value!r}")
            continue
        name, used = named.group(1), named.group(2)
        if name in names:
            problem(offset, f"the example name {name} is used twice in the file")
        elif used is not None and used not in closed:
            problem(offset, f"the example {name} uses {used}, which names no earlier example")
        else:
            names.add(name)
            uses = closed[used] if used is not None else None
            current = Example(path, name, _line(source, offset), uses)
            current_offset = offset
    if current is not None:
        problem(current_offset, f"the example {current.name} is not closed")
    if exemption is not None:
        problem(exemption, "an exemption must be followed by a fenced block")
    return guide


def run_example(example: Example, workspace: Path) -> None:
    """Run an example in an empty folder and compare each result with the guide.

    Raises
    ------
    ExampleFailure
        If the example raises an error or a warning that it does not state, misses one that it
        states, or prints a result other than its output.
    """
    _check_shape(example)
    for block in example.files():
        target = workspace / str(block.argument)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(block.text, encoding="utf-8")
    raised: BaseException | None = None
    result: str | None = None
    with warnings.catch_warnings(record=True) as caught, _inside(workspace):
        warnings.simplefilter("always")
        try:
            result = _act(example, workspace)
        except ExampleFailure:
            raise
        except Exception as error:  # pylint: disable=broad-exception-caught
            raised = error
    _compare_diagnostics(example, raised, list(caught))
    if raised is None:
        _compare_outputs(example, workspace, result)


def _fences(regions: Any) -> Iterator[Region]:
    """Yield the fenced blocks among the regions and their children, at any depth."""
    for region in regions:
        if region.kind == "fenced-code":
            yield region
        yield from _fences(getattr(region, "children", None) or ())


def _line(source: str, offset: int) -> int:
    """Return the number, from 1, of the line that holds the offset."""
    return source.count("\n", 0, offset) + 1


def _block(source: str, region: Region, problem: Any) -> Block | None:
    """Read the language, the role and the argument of a fenced block inside an example."""
    words = str(region.attributes.get("info") or "").split()
    offset = region.range.start
    if len(words) < 2:
        problem(offset, f"a fenced block of an example names its role after its language: {words}")
        return None
    language, role, arguments = words[0], words[1], words[2:]
    if role not in ROLE_LANGUAGES:
        problem(offset, f"unknown role {role}; the roles are {', '.join(ROLE_LANGUAGES)}")
        return None
    languages = ROLE_LANGUAGES[role]
    if languages is not None and language not in languages:
        problem(offset, f"the role {role} takes a block of {', '.join(sorted(languages))}")
        return None
    needed = ROLE_ARGUMENT[role]
    if (needed == "required" and len(arguments) != 1) or (needed == "absent" and arguments):
        problem(
            offset, f"the role {role} takes {'one argument' if needed == 'required' else 'none'}"
        )
        return None
    if len(arguments) > 1:
        problem(offset, f"the role {role} takes at most one argument")
        return None
    text = content_view(source, region).text
    return Block(_line(source, offset), language, role, arguments[0] if arguments else None, text)


def _check_shape(example: Example) -> None:
    """Reject a combination of roles that names no single run."""

    def fail(message: str) -> None:
        raise ExampleFailure(f"{example.label} (line {example.line}): {message}")

    for role in ("settings", "spec", "input"):
        if len(example.of(role)) > 1:
            fail(f"an example holds at most one block {role}")
    if example.of("input") and (example.of("spec") or example.of("command")):
        fail("an example converts either its input, its spec or its commands")
    if example.of("input") and example.of("input")[0].language == "yaml":
        if example.of("input")[0].argument is None:
            fail("a record input names its file, as in yaml input glossary.yml")
    bare = [block for block in example.of("output") if block.argument is None]
    if bare and not example.of("input"):
        fail("an output without a path compares the result of an input")
    if len(bare) > 1:
        fail("an example holds at most one output without a path")
    if bare and bare[0].language not in WRITERS:
        fail(f"an output without a path is tex or markdown, not {bare[0].language}")


def _act(example: Example, workspace: Path) -> str | None:
    """Run the example and return the result of its input, if it has one."""
    config = None
    if example.of("settings"):
        config = yaml.safe_load(example.of("settings")[0].text) or {}
        ConversionConfig.from_dict(config)
    for block in example.of("template"):
        read_template_declarations(workspace / str(block.argument))
    if example.of("spec"):
        spec = yaml.safe_load(example.of("spec")[0].text)
        if any(block.argument for block in example.of("output")):
            convert_spec(spec)
        else:
            validate_spec(spec, base_dir=workspace)
    for block in example.of("python"):
        saved = snapshot_transforms()
        try:
            # The role python runs the code of the guide as written, which only exec can do.
            exec(  # pylint: disable=exec-used
                compile(block.text, f"{example.label}:{block.line}", "exec"), {"__name__": "guide"}
            )
        finally:
            restore_transforms(saved)
    for block in example.of("command"):
        _run_commands(example, block)
    if not example.of("input"):
        return None
    source = example.of("input")[0]
    bare = [block for block in example.of("output") if block.argument is None]
    writer = WRITERS[bare[0].language] if bare else "latex"
    if source.language == "markdown":
        return convert_string(source.text, config, to=writer)
    record = workspace / str(source.argument)
    record.write_text(source.text, encoding="utf-8")
    return convert_file(record, config=config, to=writer, base_dir=workspace, force=True)


def _run_commands(example: Example, block: Block) -> None:
    """Run each line of a block through the command line of Metaplasmos, in the current folder."""
    for line in block.text.splitlines():
        words = shlex.split(line, comments=True)
        if not words:
            continue
        if words[0] != "metaplasmos":
            raise ExampleFailure(
                f"{example.label} (line {block.line}): {words[0]} is a command of the environment; "
                "exempt its block instead"
            )
        outcome = CliRunner().invoke(app, words[1:])
        if outcome.exit_code:
            raise CommandError(outcome.exit_code, outcome.output)


class CommandError(Exception):
    """A command of Metaplasmos that exits with a status other than 0."""

    def __init__(self, status: int, output: str) -> None:
        super().__init__(f"status {status}: {output.strip()}")
        self.status = status


def _matches(kind: type, name: str) -> bool:
    """Tell whether the class, or one of its bases, has the name."""
    return any(base.__name__ == name for base in kind.__mro__)


def _compare_diagnostics(
    example: Example, raised: BaseException | None, caught: list[warnings.WarningMessage]
) -> None:
    """Match the raised error and each caught warning with the blocks error and warning."""
    label = f"{example.label} (line {example.line})"
    expected_errors = example.of("error")
    if raised is not None:
        if not any(
            _matches(type(raised), str(block.argument)) and block.text.strip() in str(raised)
            for block in expected_errors
        ):
            raise ExampleFailure(f"{label}: {type(raised).__name__}: {raised}") from raised
    elif expected_errors:
        raise ExampleFailure(f"{label}: the stated {expected_errors[0].argument} is not raised")
    expected = example.of("warning")
    for message in caught:
        if not any(
            _matches(message.category, str(block.argument))
            and block.text.strip() in str(message.message)
            for block in expected
        ):
            raise ExampleFailure(f"{label}: {message.category.__name__}: {message.message}")
    for block in expected:
        if not any(
            _matches(message.category, str(block.argument))
            and block.text.strip() in str(message.message)
            for message in caught
        ):
            raise ExampleFailure(f"{label}: the stated {block.argument} is not raised")


def _compare_outputs(example: Example, workspace: Path, result: str | None) -> None:
    """Compare each block output with its file, or without a path, with the converted input."""
    for block in example.of("output"):
        if block.argument is None:
            observed = result or ""
        else:
            target = workspace / block.argument
            if not target.is_file():
                raise ExampleFailure(
                    f"{example.label} (line {block.line}): no file {block.argument}"
                )
            observed = target.read_text(encoding="utf-8")
        if observed.rstrip("\n") != block.text.rstrip("\n"):
            raise ExampleFailure(
                f"{example.label} (line {block.line}): the output differs\n"
                f"--- stated\n{block.text.rstrip()}\n--- observed\n{observed.rstrip()}"
            )


@contextlib.contextmanager
def _inside(folder: Path) -> Iterator[None]:
    """Make the folder the current folder, and restore the previous one on exit."""
    previous = Path.cwd()
    os.chdir(folder)
    try:
        yield
    finally:
        os.chdir(previous)
