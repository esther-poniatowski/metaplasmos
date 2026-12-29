"""Tests for the Markdown writer: a document read, written and read again keeps its regions."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

from metaplasmos.api import convert_string
from metaplasmos.conversion import ConversionConfig, MarkdownParser, MarkdownWriter
from metaplasmos.conversion.generator import LaTeXGenerator
from metaplasmos.conversion.nodes import Document, Paragraph, Text

from .test_conformance import CASES, observed

PARITY_DIR = Path(__file__).resolve().parents[2] / "fixtures" / "parity"
STRIP = {"read": {"parsing": {"strip_yaml_front_matter": True}}}


def round_trip(text: str, settings: dict[str, Any] | None = None) -> str:
    """Read a source and write its model as Markdown, with the same reader settings."""
    config = ConversionConfig.from_dict(settings or STRIP)
    document = MarkdownParser().parse(text, config.read)
    return document.accept(MarkdownWriter(config.markdown))


@pytest.mark.parametrize("case", CASES, ids=[case["id"] for case in CASES])
def test_round_trip_keeps_the_regions_of_each_case(case: dict[str, Any]) -> None:
    """Writing a case and reading it again yields the constructs of the first reading."""
    written = round_trip(case["text"])
    assert observed(written) == observed(case["text"])


@pytest.mark.parametrize("case", CASES, ids=[case["id"] for case in CASES])
def test_round_trip_keeps_the_latex_of_each_case(case: dict[str, Any]) -> None:
    """Writing a case and reading it again yields the same LaTeX."""
    written = round_trip(case["text"])
    assert convert_string(written, config=STRIP) == convert_string(case["text"], config=STRIP)


@pytest.mark.parametrize(
    "folder",
    sorted(p for p in PARITY_DIR.iterdir() if p.is_dir() and not p.name.startswith(".")),
    ids=lambda p: p.name,
)
def test_round_trip_keeps_the_latex_of_each_fixture(folder: Path) -> None:
    """Writing a parity fixture and reading it again yields the same LaTeX under its settings."""
    settings = yaml.safe_load((folder / "settings.yml").read_text(encoding="utf-8")) or {}
    anchor = settings.get("read", {}).get("headings", {}).get("anchor_level", 1)
    markers = settings.get("read", {}).get("inline", {}).get("marked_spans")
    markdown: dict[str, Any] = {"headings": {"anchor_level": anchor}}
    if markers is not None:
        markdown["inline"] = {"marked_spans": markers}
    settings = {**settings, "write": {**settings.get("write", {}), "markdown": markdown}}
    source = (folder / "input.md").read_text(encoding="utf-8")
    written = round_trip(source, settings)
    assert convert_string(written, config=settings) == convert_string(source, config=settings)


@pytest.mark.parametrize(
    "source",
    [
        "See [the guide](https://example.org/guide) and [[Note|alias]].",
        "A [link with spaces](<https://example.org/a b>) and an embed ![[Figure]].",
        "Text[^n] here.\n\n[^n]: A *note* with `code`.",
        "| A | B |\n|:---|---:|\n| `a|b` | Span{col=2} |",
        "> [!warning] Careful\n> A list:\n> - one\n> - two",
        "```py\nx = '```'\n```",
        "Escaped \\*stars\\* and \\(a+b\\) stay.",
        "## Section\n\n$$\nE = mc^2\n$$ {#eq:energy}",
        "1. first\n\n   continued\n2. second",
    ],
)
def test_written_markdown_reads_back_to_the_same_model(source: str) -> None:
    """Each construct is written in the syntax that the reader reads back into the same node."""
    config = ConversionConfig.from_dict(STRIP)
    first = MarkdownParser().parse(source, config.read)
    again = MarkdownParser().parse(round_trip(source), config.read)
    assert again == first


def test_each_link_keeps_its_syntax() -> None:
    """A Markdown link stays a Markdown link, and a wikilink stays a wikilink."""
    written = round_trip("A [link](https://example.org) and [[Note]].")
    assert written == "A [link](https://example.org) and [[Note]].\n"


def test_front_matter_is_written_back() -> None:
    """The front matter set apart by the reader opens the written document."""
    assert round_trip("---\na: 1\n---\nText.") == "---\na: 1\n---\n\nText.\n"


def test_markdown_output_from_the_api() -> None:
    """The API writes Markdown when asked for it."""
    assert convert_string("# T\n\n**b**", to="markdown") == "# T\n\n**b**\n"


# Literal text ---------------------------------------------------------------------------------

ASCII_PUNCTUATION = "".join(chr(code) for code in range(0x21, 0x7F) if not chr(code).isalnum())


def _literal_paragraph(text: str) -> Document:
    return Document(children=[Paragraph(children=[Text(text, literal=True)])])


@pytest.mark.parametrize(
    "text",
    [
        ASCII_PUNCTUATION,
        f"a {ASCII_PUNCTUATION} b",
        "C:\\data [[raw]] \\[m\\] \\\\ (x), y; z: w",
        "(starts with a parenthesis)",
        "- not an item\n+ nor this\n1. nor a number\n2) nor this\n===",
        "https://example.org/a_b?c=d#e",
        "&#91; is a reference, and &amp; another",
    ],
)
def test_literal_text_reads_back_as_the_same_text(text: str) -> None:
    """Each character of literal text reads back as literal text, in LaTeX and in the model."""
    document = _literal_paragraph(text)
    written = document.accept(MarkdownWriter())
    expected = LaTeXGenerator(ConversionConfig().latex).visit_document(document)
    assert convert_string(written) == expected
    again = MarkdownParser().parse(written)
    assert "".join(_texts(again)) == text


def _texts(document: Document) -> list[str]:
    """Return the text of every text node of the first paragraph, which holds no other node."""
    paragraph = document.children[0]
    assert isinstance(paragraph, Paragraph)
    assert all(isinstance(child, Text) for child in paragraph.children)
    return [child.text for child in paragraph.children if isinstance(child, Text)]


def test_literal_prose_punctuation_stays_unescaped() -> None:
    """Punctuation that opens no construct is written as is."""
    text = "One, two; three: four? Five! It's a/b (c) d-e. 3.5 + 2"
    assert _literal_paragraph(text).accept(MarkdownWriter()).strip() == text


def test_literal_marker_of_a_marked_span_is_escaped() -> None:
    """The characters of a configured marker are escaped, so no marked span is read."""
    markdown = {"inline": {"marked_spans": {"h": "++"}}}
    config = ConversionConfig.from_dict({"write": {"markdown": markdown}})
    written = _literal_paragraph("a ++b++").accept(MarkdownWriter(config.markdown))
    assert written.strip() == "a \\+\\+b\\+\\+"


def test_literal_parenthesis_after_a_bracket_opens_no_link() -> None:
    """A ``(`` that starts literal text after a ``]`` of the source opens no link destination."""
    document = Document(children=[Paragraph(children=[Text("[x]"), Text("(y)", literal=True)])])
    written = document.accept(MarkdownWriter())
    again = MarkdownParser().parse(written)
    assert "".join(_texts(again)) == "[x](y)"
