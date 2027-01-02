"""Tests of the selection of a part: heading paths, subtrees, levels, errors and spec keys."""

from __future__ import annotations

from pathlib import Path
import shutil

import pytest

from metaplasmos.api import convert_spec
from metaplasmos.config.exceptions import SpecValidationError
from metaplasmos.config.params import SpecParams
from metaplasmos.conversion import MarkdownToLaTeXConverter, SelectionError
from metaplasmos.conversion.nodes import Document, Paragraph, Section, Text
from metaplasmos.conversion.parser import MarkdownParser
from metaplasmos.conversion.transforms import HeadingSelection, select_heading

FIXTURES = Path(__file__).resolve().parents[2] / "fixtures"
NOTES = (FIXTURES / "selection" / "notes.md").read_text(encoding="utf-8")
DROP = {"read": {"headings": {"drop_first_heading": True}}}


def _headings(document: Document) -> list[tuple[int, str]]:
    """Return the level and the text of each heading of a document."""
    return [(node.level, node.text) for node in document.children if isinstance(node, Section)]


def _paragraphs(document: Document) -> list[str]:
    """Return the plain text of each paragraph of a document."""
    return [
        "".join(child.text for child in node.children if isinstance(child, Text))
        for node in document.children
        if isinstance(node, Paragraph)
    ]


def _select(path: tuple[str, ...], level: int | None = 1, source: str = NOTES) -> Document:
    """Read a source without its title and select one heading of it."""
    return select_heading(MarkdownParser().read_body(source), HeadingSelection(path, level))


def test_selects_heading_and_subtree() -> None:
    """A path keeps its heading and the deeper headings, up to the next sibling heading."""
    part = _select(("Methods", "Estimation"))
    assert _headings(part) == [(1, "Estimation"), (2, "Bounds")]
    assert _paragraphs(part) == ["Estimation text.", "Bounds text."]


def test_subtree_ends_at_a_higher_heading() -> None:
    """The subtree of a heading ends at the next heading of a smaller level number."""
    part = _select(("Methods",))
    assert [text for _, text in _headings(part)] == [
        "Methods",
        "Estimation",
        "Bounds",
        "Validation",
    ]


def test_path_may_skip_levels() -> None:
    """Each text after the first names a heading below the previous one, at any depth."""
    assert _headings(_select(("Report", "Bounds"))) == [(1, "Bounds")]


def test_level_source_keeps_the_levels() -> None:
    """The level ``source`` keeps the level of every heading of the subtree."""
    assert _headings(_select(("Methods", "Estimation"), None)) == [(3, "Estimation"), (4, "Bounds")]


def test_level_shifts_the_subtree() -> None:
    """A level shifts every heading of the subtree by the same number of levels."""
    assert _headings(_select(("Methods", "Estimation"), 2)) == [(2, "Estimation"), (3, "Bounds")]


def test_missing_heading_raises() -> None:
    """A path that names no heading stops the conversion."""
    with pytest.raises(SelectionError, match="no heading matches the path 'Methods#Absent'"):
        _select(("Methods", "Absent"))


def test_repeated_heading_raises() -> None:
    """A path that names two headings stops the conversion."""
    with pytest.raises(SelectionError, match="2 headings match the path 'Estimation'"):
        _select(("Estimation",))
    with pytest.raises(SelectionError, match="2 headings match"):
        _select(("Report", "Estimation"))


def test_nested_namesake_counts_once() -> None:
    """A heading reached through two namesake ancestors is one match."""
    part = _select(("A", "B"), source="# A\n\n## A\n\n### B\n\nText.\n")
    assert _headings(part) == [(1, "B")]


def test_drop_and_title_take_the_selected_heading() -> None:
    """The first heading of a selected part titles it, and the setting drops it from LaTeX."""
    converter = MarkdownToLaTeXConverter()
    selection = HeadingSelection(("Methods", "Estimation"))
    result = converter.convert_result(NOTES, DROP, selection=selection)
    assert result.first_heading == "Estimation"
    assert r"\section{Estimation}" not in result.text
    assert r"\subsection{Bounds}" in result.text
    assert "Validation" not in result.text


def test_markdown_writes_the_dropped_heading_back() -> None:
    """The Markdown writer writes the dropped selected heading before the body."""
    selection = HeadingSelection(("Methods", "Estimation"))
    markdown = MarkdownToLaTeXConverter().convert_string(
        NOTES, DROP, to="markdown", selection=selection
    )
    assert markdown.startswith("# Estimation\n")
    assert "## Bounds" in markdown
    assert "Validation" not in markdown


def test_spec_selects_a_part_and_its_title(tmp_path: Path) -> None:
    """A spec part with ``select`` writes the subtree, and its title file the selected heading."""
    shutil.copy(FIXTURES / "selection" / "notes.md", tmp_path / "notes.md")
    spec = tmp_path / "spec.yml"
    spec.write_text(
        "output_dir: out\n"
        "write:\n"
        "  latex:\n"
        "    title_file:\n"
        "      template: '\\title{{{title}}}'\n"
        "documents:\n"
        "  - parts:\n"
        "      - file: notes.md\n"
        "        select:\n"
        "          heading: 'Methods#Estimation'\n"
        "        output: estimation\n"
        "        title_output: estimation-title\n",
        encoding="utf-8",
    )
    convert_spec(spec)
    latex = (tmp_path / "out" / "estimation.tex").read_text(encoding="utf-8")
    assert latex.startswith(r"\section{Estimation}")
    assert r"\subsection{Bounds}" in latex
    assert "Validation" not in latex
    assert (tmp_path / "out" / "estimation-title.tex").read_text(encoding="utf-8") == (
        r"\title{Estimation}"
    )


def test_spec_selection_error_names_the_source(tmp_path: Path) -> None:
    """A failed selection names its source, and the run writes no file."""
    shutil.copy(FIXTURES / "selection" / "notes.md", tmp_path / "notes.md")
    spec = {
        "output_dir": str(tmp_path / "out"),
        "documents": [
            {"parts": [{"file": str(tmp_path / "notes.md"), "select": {"heading": "Estimation"}}]}
        ],
    }
    with pytest.raises(SelectionError, match=r"notes\.md: 2 headings match"):
        convert_spec(spec)
    assert not (tmp_path / "out").exists()


def test_record_is_selected_after_rendering(tmp_path: Path) -> None:
    """A record part selects a heading that its template writes."""
    folder = tmp_path / "records"
    shutil.copytree(FIXTURES / "records", folder)
    spec = folder / "spec.yml"
    spec.write_text(
        "output_dir: out\n"
        "read:\n"
        "  records:\n"
        "    templates:\n"
        "      example:procedure@1: templates/procedure.md.j2\n"
        "documents:\n"
        "  - parts:\n"
        "      - file: procedure.yml\n"
        "        select:\n"
        "          heading: 'Calibrate a sensor#Compare'\n"
        "        output: compare\n",
        encoding="utf-8",
    )
    convert_spec(spec)
    latex = (folder / "out" / "compare.tex").read_text(encoding="utf-8")
    assert latex.startswith(r"\section{Compare}")
    assert "Subtract the two readings." in latex
    assert "Measure" not in latex


@pytest.mark.parametrize(
    ("select", "message"),
    [
        ("Methods", "must be a mapping"),
        ({"heading": "Methods", "depth": 1}, "Unknown part select key"),
        ({"level": 1}, "requires a string 'heading'"),
        ({"heading": "Methods##Estimation"}, "joins an empty heading text"),
        ({"heading": "Methods", "level": 0}, "positive integer or 'source'"),
        ({"heading": "Methods", "level": True}, "positive integer or 'source'"),
        ({"heading": "Methods", "level": "top"}, "positive integer or 'source'"),
    ],
)
def test_spec_rejects_an_invalid_select(select: object, message: str) -> None:
    """The key ``select`` accepts a heading path and a positive level or ``source``."""
    with pytest.raises(SpecValidationError, match=message):
        SpecParams.from_spec({"documents": [{"parts": [{"file": "notes.md", "select": select}]}]})


def test_spec_reads_a_select() -> None:
    """The key ``select`` becomes the heading path and the level of the part."""
    part = {"file": "a.md", "select": {"heading": " A # B ", "level": "source"}}
    params = SpecParams.from_spec({"documents": [{"parts": [part]}]})
    assert params.documents[0].parts[0].selection == HeadingSelection(("A", "B"), None)
