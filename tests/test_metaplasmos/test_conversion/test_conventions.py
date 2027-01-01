"""Tests for the conventions read into typed nodes: lead-ins, quotations and bare citation keys."""

from __future__ import annotations

import pytest

from metaplasmos.api import convert_string
from metaplasmos.conversion import ConversionConfig, LeadIn, MarkdownParser, Paragraph

LEAD_INS = {"read": {"paragraphs": {"lead_ins": True}}}
QUALIFIED = {
    "read": {
        "paragraphs": {"lead_ins": True, "lead_in_qualifiers": ["(draft|final)(?: version)?"]}
    },
    "write": {
        "latex": {
            "paragraphs": {
                "lead_in_template": "\\lead{{{label}}} ",
                "qualified_lead_in_template": "\\lead[{qualifier}]{{{label}}} ",
            }
        }
    },
}
QUOTES = {
    "read": {"inline": {"straight_quotes": True}},
    "write": {"latex": {"inline": {"quotation_template": "\\enquote{{{text}}}"}}},
}
BARE = {
    "read": {"citations": {"bare_key_pattern": "[a-z]+\\d{4}"}},
    "write": {"latex": {"citations": {"cite_template": "\\parencite{{{keys}}}"}}},
}


def test_conventions_are_off_by_default() -> None:
    """Without the settings, the three conventions stay emphasis, quotes and text."""
    output = convert_string('**Method.** We cite [doe2020] and "quote".')
    assert output == '\\textbf{Method.} We cite [doe2020] and "quote".'


@pytest.mark.parametrize(
    "source", ["**Method.** We measure.", "**Method**. We measure.", "**Method.**. We measure."]
)
def test_default_lead_in_keeps_the_strong_label(source: str) -> None:
    """The default template keeps the strong label and its period, inside or after it."""
    assert convert_string(source, config=LEAD_INS) == "\\textbf{Method.} We measure."


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("**Scope:** Two sites.", "\\textbf{Scope:} Two sites."),
        ("**Scope**: Two sites.", "\\textbf{Scope}: Two sites."),
        ("**Why?** Because.", "\\textbf{Why?} Because."),
        ("**Do not** heat the sample.", "\\textbf{Do not} heat the sample."),
    ],
)
def test_strong_emphasis_without_a_listed_terminator_is_no_lead_in(
    source: str, expected: str
) -> None:
    """Another mark, or no mark before text on its line, leaves the strong emphasis as written."""
    settings = {**LEAD_INS, "write": QUALIFIED["write"]}
    assert convert_string(source, config=settings) == expected


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("**Warning**\nThe sample is hot.", "\\textbf{Warning.} The sample is hot."),
        ("**Warning**", "\\textbf{Warning.} "),
    ],
)
def test_unmarked_lead_in_ends_its_line(source: str, expected: str) -> None:
    """Strong emphasis without a mark is a lead-in when the line ends after it."""
    assert convert_string(source, config=LEAD_INS) == expected


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("**Method.** We measure.", "\\lead{Method} We measure."),
        ("**Method** (draft). We measure.", "\\lead[draft]{Method} We measure."),
        ("**Method.** (draft) We measure.", "\\lead[draft]{Method} We measure."),
        ("**Method** (final version). We measure.", "\\lead[final]{Method} We measure."),
        ("**Method** (draft) We measure.", "\\lead[draft]{Method} We measure."),
        ("**Method** (see below). We measure.", "\\textbf{Method} (see below). We measure."),
    ],
)
def test_lead_in_templates_and_qualifiers(source: str, expected: str) -> None:
    """A qualifier that a pattern matches selects the qualified template; another stays text."""
    assert convert_string(source, config=QUALIFIED) == expected


def test_only_an_opening_strong_is_a_lead_in() -> None:
    """Strong emphasis inside a paragraph stays strong emphasis."""
    assert convert_string("We **measure** here.", config=QUALIFIED) == "We \\textbf{measure} here."


@pytest.mark.parametrize(
    ("source", "terminator", "qualifier"),
    [
        ("**Method** (draft). Text.", ".", "draft"),
        ("**Scope:** Text.", ":", None),
        ("**Scope** : Text.", ":", None),
        ("**Warning**\nText.", "", None),
    ],
)
def test_lead_in_node_keeps_its_terminator(
    source: str, terminator: str, qualifier: str | None
) -> None:
    """The reader builds a lead-in node with its terminator as written and its qualifier."""
    paragraphs = {**QUALIFIED["read"]["paragraphs"], "lead_in_terminators": [".", ":"]}
    data = {"read": {"paragraphs": paragraphs}}
    settings = ConversionConfig.from_dict(data).read
    paragraph = MarkdownParser().parse(source, settings).children[0]
    assert isinstance(paragraph, Paragraph)
    lead_in = paragraph.children[0]
    assert isinstance(lead_in, LeadIn)
    assert (lead_in.terminator, lead_in.qualifier) == (terminator, qualifier)


COLONS = {
    "read": {"paragraphs": {"lead_ins": True, "lead_in_terminators": [".", ":"]}},
    "write": {
        "latex": {
            "paragraphs": {
                "lead_in_template": "\\lead{{{label}}} ",
                "terminator_templates": {":": "\\field{{{label}}}{{{terminator}}} "},
            }
        }
    },
}


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("**Method.** We measure.", "\\lead{Method} We measure."),
        ("**Scope:** Two sites.", "\\field{Scope}{:} Two sites."),
        ("**Scope**: Two sites.", "\\field{Scope}{:} Two sites."),
        ("**Warning**\nHot.", "\\lead{Warning} Hot."),
    ],
)
def test_template_of_each_terminator(source: str, expected: str) -> None:
    """A listed terminator selects its template; the others take the template of the lead-ins."""
    assert convert_string(source, config=COLONS) == expected


def test_default_templates_print_the_terminator_as_written() -> None:
    """Under the default templates, a listed colon prints as written, and no mark a period."""
    settings = {"read": COLONS["read"]}
    assert convert_string("**Scope:** Two.", config=settings) == "\\textbf{Scope:} Two."
    assert convert_string("**Warning**\nHot.", config=settings) == "\\textbf{Warning.} Hot."


@pytest.mark.parametrize(
    ("key", "template", "message"),
    [
        ("lead_in_template", "\\lead{{{labl}}} ", r"lead_in_template: unknown field \{labl\}"),
        ("qualified_lead_in_template", "{label} {", r"qualified_lead_in_template: invalid"),
        ("terminator_templates", {":": "{qualifier}"}, r"terminator_templates\.:: unknown field"),
    ],
)
def test_unknown_template_field_is_rejected_when_the_settings_load(
    key: str, template: object, message: str
) -> None:
    """A template field outside the fields of a lead-in stops the reading of the settings."""
    with pytest.raises(ValueError, match=message):
        ConversionConfig.from_dict({"write": {"latex": {"paragraphs": {key: template}}}})


def test_empty_terminator_is_rejected() -> None:
    """A terminator that holds no mark stops the reading of the settings."""
    with pytest.raises(ValueError, match="lead_in_terminators: . . is not a mark"):
        ConversionConfig.from_dict({"read": {"paragraphs": {"lead_in_terminators": [" "]}}})


@pytest.mark.parametrize(
    ("settings", "message"),
    [
        (
            {
                "read": QUALIFIED["read"],
                "write": {"latex": {"paragraphs": {"lead_in_template": "\\lead{{{label}}} "}}},
            },
            "qualified_lead_in_template keeps its default",
        ),
        (
            {
                "read": QUALIFIED["read"],
                "write": {"latex": {"paragraphs": {"terminator_templates": {".": "{label}"}}}},
            },
            "qualified_terminator_templates has no entry '.'",
        ),
        (
            {"read": LEAD_INS["read"], "write": COLONS["write"]},
            "does not list ':'",
        ),
    ],
)
def test_unused_lead_in_template_warns(settings: dict, message: str) -> None:
    """A template that the reading leaves unused, or that splits a style in two, warns once."""
    with pytest.warns(UserWarning, match=message):
        ConversionConfig.from_dict(settings)


def test_consistent_lead_in_templates_do_not_warn(recwarn: pytest.WarningsRecorder) -> None:
    """Both templates set, and templates for listed terminators only, raise no warning."""
    ConversionConfig.from_dict(QUALIFIED)
    ConversionConfig.from_dict(COLONS)
    assert not recwarn.list


def test_straight_quotes_become_quotations() -> None:
    """A text between straight double quotes is written with the quotation template."""
    output = convert_string('A "quoted *word*" and `"code"`.', config=QUOTES)
    assert output == 'A \\enquote{quoted \\textit{word}} and \\texttt{"code"}.'


def test_bare_citation_keys() -> None:
    """Keys in brackets that the pattern matches are a citation; other brackets stay text."""
    output = convert_string("See [doe2020, roe2021], [a note] and [doe2020](u).", config=BARE)
    assert output == "See \\parencite{doe2020,roe2021}, [a note] and \\href{u}{doe2020}."


def test_invalid_pattern_is_rejected() -> None:
    """A qualifier pattern that does not compile stops the reading of the settings."""
    with pytest.raises(ValueError, match="invalid pattern"):
        ConversionConfig.from_dict({"read": {"paragraphs": {"lead_in_qualifiers": ["("]}}})


@pytest.mark.parametrize(
    ("source", "settings"),
    [
        ("**Method** (draft). We measure.", QUALIFIED),
        ("**Method**. We measure.", QUALIFIED),
        ("**Warning**\nThe sample is hot.", QUALIFIED),
        ("**Do not** heat the sample.", QUALIFIED),
        ("**Scope:** Two sites.", COLONS),
        ("**Scope**: Two sites.", LEAD_INS),
        ('A "quoted *word*" here.', QUOTES),
        ("See [doe2020, roe2021].", BARE),
    ],
)
def test_conventions_survive_a_markdown_round_trip(source: str, settings: dict) -> None:
    """Written as Markdown and read again, each convention yields the same LaTeX and Markdown."""
    written = convert_string(source, config=settings, to="markdown")
    assert convert_string(written, config=settings) == convert_string(source, config=settings)
    assert convert_string(written, config=settings, to="markdown") == written
