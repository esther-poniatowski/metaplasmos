"""Tests of the filters of the contract ``@3``: join_list, collapse_ranges and lead_in."""

from __future__ import annotations

from pathlib import Path
import warnings

import pytest

from metaplasmos import convert_file
from metaplasmos.api import convert_spec
from metaplasmos.conversion import ConversionConfig
from metaplasmos.conversion.records import RecordError
from metaplasmos.utils.sequences import collapse_ranges, join_texts

CONTRACT = "example:method@1"
V3 = "{# metaplasmos:record-template@3 #}\n"
NAMED_POSITION_ERROR = r"method\.yml: template method\.md\.j2: a lead-in .* must open"
WORDING = (
    "{# wording:\n"
    "  interface: example-method@1\n"
    "  language: en\n"
    "  slots:\n"
    "    colon: {default: ':'}\n"
    "#}\n"
)
RECORD = (
    f"_schema: {CONTRACT}\n"
    "title: Method\n"
    "pages: [1, 2, 3, 4, 7]\n"
    "steps:\n"
    "  - {kind: a, rank: 1, ref: a1}\n"
    "  - {kind: a, rank: 2, ref: a2}\n"
    "  - {kind: a, rank: 3, ref: a3}\n"
    "  - {kind: b, rank: 4, ref: b4}\n"
)


def _settings(
    wording: dict | None = None, language: str | None = None, latex: dict | None = None
) -> dict:
    """Return settings that name the method template, with wording values and LaTeX settings."""
    records: dict = {"templates": {CONTRACT: "method.md.j2"}}
    if wording is not None:
        records["wording"] = {CONTRACT: wording}
    settings: dict = {"read": {"records": records}}
    if language is not None:
        settings["language"] = language
    if latex is not None:
        settings["write"] = {"latex": latex}
    return settings


def _convert(
    folder: Path,
    body: str,
    to: str = "latex",
    record: str = RECORD,
    header: str = V3 + WORDING,
    wording: dict | None = None,
    language: str | None = None,
    latex: dict | None = None,
) -> str:
    """Convert the method record through a template made of a header and a body."""
    (folder / "method.md.j2").write_text(header + body, encoding="utf-8")
    path = folder / "method.yml"
    path.write_text(record, encoding="utf-8")
    settings = _settings(wording, language, latex)
    return convert_file(path, config=settings, base_dir=folder, to=to)  # type: ignore[arg-type]


# Gate of step W3 ----------------------------------------------------------------------------


def test_ordinal_that_is_not_an_integer_stops_the_run(tmp_path: Path) -> None:
    record = f"_schema: {CONTRACT}\nsteps:\n  - {{rank: x, ref: a1}}\n"
    body = "{{ record.steps | collapse_ranges(ordinal='rank', name='ref') | join_list }}\n"
    with pytest.raises(RecordError, match="ordinal of item 0 must be an integer"):
        _convert(tmp_path, body, record=record)


def test_run_of_two_items_stays_uncollapsed(tmp_path: Path) -> None:
    record = f"_schema: {CONTRACT}\npages: [4, 5, 9]\n"
    text = _convert(tmp_path, "{{ record.pages | collapse_ranges | join_list }}\n", record=record)
    assert text == "4, 5, 9"


def test_range_separator_value_prints_between_the_ends_of_a_run(tmp_path: Path) -> None:
    wording = {"values": {"fr": {"range_separator": "-", "list_separator": " ; ", "colon": " :"}}}
    body = "{{ record.pages | collapse_ranges | join_list }}\n"
    text = _convert(tmp_path, body, wording=wording, language="fr")
    assert text == "1-4 ; 7"


def test_default_separators_print_a_comma_and_an_en_dash(tmp_path: Path) -> None:
    body = "{{ record.pages | collapse_ranges | join_list }}\n"
    assert _convert(tmp_path, body, to="markdown") == "1\u20134, 7\n"


def test_groups_split_the_runs_of_mapping_items(tmp_path: Path) -> None:
    body = (
        "{{ record.steps | collapse_ranges('kind', 'rank', 'ref') | join_list }}\n"
    )
    assert _convert(tmp_path, body, to="markdown") == "a1\u2013a3, b4\n"


def test_label_ending_with_its_terminator_stops_the_run(tmp_path: Path) -> None:
    record = f"_schema: {CONTRACT}\ntitle: Method.\n"
    with pytest.raises(RecordError, match="already ends with its terminator"):
        _convert(tmp_path, "{{ record.title | lead_in('.') }} Text.\n", record=record)


@pytest.mark.parametrize(
    "body",
    [
        "Text {{ record.title | lead_in('.') }} more.\n",
        "# {{ record.title | lead_in('.') }}\n",
        "| a |\n| - |\n| {{ record.title | lead_in('.') }} b |\n",
        "[{{ record.title | lead_in('.') }}](#x) text.\n",
    ],
    ids=["middle", "heading", "table-cell", "link"],
)
def test_lead_in_that_does_not_open_a_paragraph_stops_the_run(
    tmp_path: Path, body: str
) -> None:
    with pytest.raises(RecordError, match="must open a paragraph"):
        _convert(tmp_path, body)


def test_terminator_from_a_wording_value_prints_in_the_lead_in(tmp_path: Path) -> None:
    record = f"_schema: {CONTRACT}\ntitle: Méthode\n"
    wording = {"values": {"fr": {"colon": " :"}}}
    body = "{{ record.title | lead_in(wording.colon) }} Texte.\n"
    latex = _convert(tmp_path, body, record=record, wording=wording, language="fr")
    assert latex == "\\textbf{Méthode :} Texte."
    markdown = _convert(tmp_path, body, "markdown", record, wording=wording, language="fr")
    assert markdown == "**Méthode :** Texte.\n"


def test_qualified_lead_in_prints_through_the_qualified_template(tmp_path: Path) -> None:
    latex = {"paragraphs": {"qualified_lead_in_template": "\\lead{{{label}}}[{qualifier}] "}}
    body = "{{ record.title | lead_in('.', qualifier='part 2') }} Text.\n"
    assert _convert(tmp_path, body, latex=latex) == "\\lead{Method}[part 2] Text."


# Rules of step W3 ---------------------------------------------------------------------------


def test_list_filters_take_the_output_of_map(tmp_path: Path) -> None:
    body = "{{ record.steps | map(attribute='ref') | join_list }}\n"
    assert _convert(tmp_path, body, to="markdown") == "a1, a2, a3, b4\n"
    body = "{{ record.steps | map(attribute='ref') | bullet_list }}\n"
    assert _convert(tmp_path, body, to="markdown") == "- a1\n- a2\n- a3\n- b4\n"


@pytest.mark.parametrize(
    ("body", "message"),
    [
        ("{{ record.title | join_list }}", "join_list needs a sequence"),
        ("{{ {'a': 1} | join_list }}", "join_list needs a sequence"),
        ("{{ [1, true] | join_list }}", "item 1 must be a string or a number"),
        ("{{ [none] | join_list }}", "item 0 must be a string or a number"),
        ("{{ record.pages | collapse_ranges(ordinal='rank') }}", "integer items take no"),
        ("{{ record.steps | collapse_ranges(ordinal='rank') }}", "need the arguments ordinal"),
        ("{{ record.steps | collapse_ranges('group', 'rank', 'ref') }}", "has no key 'group'"),
        ("{{ [1, {'rank': 2}] | collapse_ranges }}", "mix integers and mappings"),
        ("{{ [true, 2] | collapse_ranges }}", "item 0 must be an integer or a mapping"),
        ("{{ record.pages | collapse_ranges(minimum=1) }}", "minimum must be an integer from 2"),
        ("{{ record.pages | collapse_ranges(minimum=true) }}", "minimum must be an integer"),
        ("{{ record.pages | collapse_ranges(minimum=2.5) }}", "minimum must be an integer"),
    ],
)
def test_list_filters_reject_inputs_outside_their_rules(
    tmp_path: Path, body: str, message: str
) -> None:
    with pytest.raises(RecordError, match=message):
        _convert(tmp_path, body + "\n")


@pytest.mark.parametrize(
    ("title", "terminator", "message"),
    [
        ("''", "'.'", "nonempty label"),
        ("'Method '", "'.'", "ends with whitespace"),
        ("'Scope:'", "'.'", "ends with the mark ':'"),
        ("'Why?'", "''", "ends with the mark '?'"),
        ("'*Method.*'", "'.'", "already ends with its terminator"),
        ("'Two\\nlines'", "'.'", "label on one line"),
        ("true", "'.'", "label that is a string or a number"),
        ("'Method'", "3", "terminator that is a string"),
        ("'Method'", "'.\\n'", "terminator on one line"),
    ],
)
def test_lead_in_rejects_labels_and_terminators_outside_its_rules(
    tmp_path: Path, title: str, terminator: str, message: str
) -> None:
    body = f"{{{{ {title} | lead_in({terminator}) }}}} Text.\n"
    with pytest.raises(RecordError, match=message):
        _convert(tmp_path, body)


@pytest.mark.parametrize("qualifier", ["''", "' '", "3", "'a\\nb'"])
def test_lead_in_rejects_a_qualifier_outside_its_rules(tmp_path: Path, qualifier: str) -> None:
    body = f"{{{{ record.title | lead_in('.', qualifier={qualifier}) }}}} Text.\n"
    with pytest.raises(RecordError, match="qualifier"):
        _convert(tmp_path, body)


def test_empty_terminator_prints_the_default_terminator(tmp_path: Path) -> None:
    body = "{{ record.title | lead_in('') }} Text.\n"
    assert _convert(tmp_path, body) == "\\textbf{Method.} Text."
    latex = {"paragraphs": {"default_terminator": ":"}}
    assert _convert(tmp_path, body, latex=latex) == "\\textbf{Method:} Text."


def test_lead_in_opens_a_paragraph_in_a_list_item_and_a_quotation(tmp_path: Path) -> None:
    body = (
        "- {{ record.title | lead_in('.') }} In a list.\n\n"
        "> {{ record.title | lead_in('.') }} In a quotation.\n"
    )
    latex = _convert(tmp_path, body)
    assert "\\item \\textbf{Method.} In a list." in latex
    assert "\\textbf{Method.} In a quotation." in latex


def test_label_may_hold_markdown_and_a_literal_value(tmp_path: Path) -> None:
    body = (
        "{{ ('*' ~ record.title ~ '*') | lead_in('.') }} Emphasis.\n\n"
        "{{ 'a_b' | escape_markdown | lead_in('.') }} Literal.\n"
    )
    latex = _convert(tmp_path, body)
    assert "\\textbf{\\textit{Method}.} Emphasis." in latex
    assert "\\textbf{a\\_b.} Literal." in latex


def test_list_filters_reject_a_set(tmp_path: Path) -> None:
    record = f"_schema: {CONTRACT}\ntags: !!set {{a: null, b: null}}\n"
    with pytest.raises(RecordError, match="join_list needs a sequence"):
        _convert(tmp_path, "{{ record.tags | join_list }}\n", record=record)


def test_label_whose_emphasis_crosses_its_end_stops_the_run(tmp_path: Path) -> None:
    body = "{{ '*Method' | lead_in('.') }} text*.\n"
    with pytest.raises(RecordError, match="must close every emphasis and link"):
        _convert(tmp_path, body)


def test_lead_in_cut_from_its_terminator_stops_the_run(tmp_path: Path) -> None:
    body = "{{ (record.title | lead_in('.'))[:-2] }} Text.\n"
    with pytest.raises(RecordError, match="lost its terminator or its qualifier"):
        _convert(tmp_path, body)


def test_lead_in_passed_to_escape_markdown_stops_the_run(tmp_path: Path) -> None:
    body = "{{ record.title | lead_in('.') | escape_markdown }} Text.\n"
    with pytest.raises(RecordError, match="U\\+10FFFE, which the reader reserves"):
        _convert(tmp_path, body)


def test_lead_in_inside_a_label_stops_the_run(tmp_path: Path) -> None:
    body = "{{ record.title | lead_in('.') | lead_in(':') }} Text.\n"
    with pytest.raises(RecordError, match="cannot hold another lead-in"):
        _convert(tmp_path, body)


def test_text_after_a_lead_in_loses_its_leading_spaces(tmp_path: Path) -> None:
    body = "{{ record.title | lead_in('.') }}    Text.\n"
    assert _convert(tmp_path, body, to="markdown") == "**Method.** Text.\n"


def test_writers_write_the_terminator_and_the_qualifier_as_literal_text(tmp_path: Path) -> None:
    body = "{{ record.title | lead_in(' &', qualifier='a_b *c*') }} Text.\n"
    latex = _convert(tmp_path, body)
    assert latex == "\\textbf{Method \\&} (a\\_b *c*) Text."
    markdown = _convert(tmp_path, body, to="markdown")
    assert markdown == "**Method \\&** (a\\_b \\*c\\*) Text.\n"


def test_error_after_the_markdown_reader_names_the_record_and_the_template(
    tmp_path: Path,
) -> None:
    body = "Text {{ record.title | lead_in('.') }}.\n"
    with pytest.raises(RecordError, match=NAMED_POSITION_ERROR):
        _convert(tmp_path, body)


def test_error_of_a_spec_part_names_the_record_and_the_template(tmp_path: Path) -> None:
    (tmp_path / "method.md.j2").write_text(
        V3 + WORDING + "Text {{ record.title | lead_in('.') }}.\n", encoding="utf-8"
    )
    (tmp_path / "method.yml").write_text(RECORD, encoding="utf-8")
    spec = tmp_path / "metaplasmos.yml"
    spec.write_text(
        "read:\n  records:\n    templates:\n      example:method@1: method.md.j2\n"
        "documents: [{parts: [{file: method.yml, output: method}]}]\n",
        encoding="utf-8",
    )
    with pytest.raises(RecordError, match=NAMED_POSITION_ERROR):
        convert_spec(spec)


@pytest.mark.parametrize("contract", ["@1", "@2"])
@pytest.mark.parametrize("filter_name", ["join_list", "collapse_ranges", "lead_in('.')"])
def test_earlier_contract_rejects_the_filters_of_the_contract_3(
    tmp_path: Path, contract: str, filter_name: str
) -> None:
    header = f"{{# metaplasmos:record-template{contract} #}}\n"
    body = f"{{% if false %}}{{{{ record.pages | {filter_name} }}}}{{% endif %}}\n"
    with pytest.raises(RecordError, match="which metaplasmos:record-template@3 defines"):
        _convert(tmp_path, body, header=header)


def test_forged_lead_in_marker_beside_a_literal_stops_the_run(tmp_path: Path) -> None:
    body = "{{ 'x' | escape_markdown }} {{ '\\U0010fffe' }}\n"
    with pytest.raises(RecordError, match="must open a paragraph"):
        _convert(tmp_path, body)


# Warning of the lead-in templates -------------------------------------------------------------


def test_template_of_an_unread_terminator_warns_only_without_record_templates() -> None:
    settings = {
        "read": {"paragraphs": {"lead_ins": True}},
        "write": {"latex": {"paragraphs": {"terminator_templates": {" :": "\\x{{{label}}} "}}}},
    }
    with pytest.warns(UserWarning, match="does not list ' :'"):
        ConversionConfig.from_dict(settings)
    settings["read"]["records"] = {"templates": {CONTRACT: "method.md.j2"}}
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        ConversionConfig.from_dict(settings)


# Algorithms of the module sequences -----------------------------------------------------------


def test_join_texts_rejects_a_boolean_item() -> None:
    with pytest.raises(ValueError, match="item 0 must be a string or a number"):
        join_texts([False], ", ")


def test_collapse_ranges_keeps_duplicates_and_order() -> None:
    assert collapse_ranges([1, 2, 2, 3], "-") == ["1", "2", "2", "3"]
    assert collapse_ranges([3, 2, 1], "-") == ["3", "2", "1"]
    assert collapse_ranges([], "-") == []
    assert collapse_ranges([1, 2], "-", minimum=2) == ["1-2"]
