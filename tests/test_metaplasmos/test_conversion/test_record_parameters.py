"""Tests of the parameters of record templates: declaration, values, inheritance and errors."""

from __future__ import annotations

from pathlib import Path

import pytest

from metaplasmos.api import convert_spec
from metaplasmos.conversion.read_config import ReadConfig
from metaplasmos.conversion.record_templates import declared_parameters
from metaplasmos.conversion.records import RecordError, RecordsReader, TemplateParameter

CONTRACT = "example:note@1"
V2 = "{# metaplasmos:record-template@2 #}\n"
FORMS = (
    V2
    + "{# parameters:\n"
    + "  form: {default: list, choices: [list, sentence]}\n"
    + "  separator: {default: ', '}\n"
    + "#}\n"
    + '{% if parameters.form == "list" %}({{ record.refs | join(parameters.separator) }})'
    + "{% else %}See {{ record.refs | join(parameters.separator) }}.{% endif %}\n"
)
RECORD = f"_schema: {CONTRACT}\nrefs: [A1, A2]\n"


def _render(folder: Path, template: str, values: dict | None = None, record: str = RECORD) -> str:
    """Render one record of ``example:note@1`` with a template and parameter values."""
    (folder / "note.md.j2").write_text(template, encoding="utf-8")
    path = folder / "note.yml"
    path.write_text(record, encoding="utf-8")
    records: dict = {"templates": {CONTRACT: "note.md.j2"}}
    if values is not None:
        records["parameters"] = {CONTRACT: values}
    settings = ReadConfig.from_dict({"records": records})
    return RecordsReader(settings, folder).render(path).markdown.strip()


# Values and defaults ------------------------------------------------------------------------


def test_defaults_apply_when_the_spec_sets_no_value(tmp_path: Path) -> None:
    assert _render(tmp_path, FORMS) == "(A1, A2)"


def test_spec_values_replace_the_defaults(tmp_path: Path) -> None:
    assert _render(tmp_path, FORMS, {"form": "sentence"}) == "See A1, A2."
    assert _render(tmp_path, FORMS, {"separator": " and "}) == "(A1 and A2)"


def test_template_without_a_parameters_comment_declares_none(tmp_path: Path) -> None:
    assert _render(tmp_path, V2 + "{{ record.refs | join(', ') }}\n") == "A1, A2"
    with pytest.raises(RecordError, match="declares no parameter form; it declares: none"):
        _render(tmp_path, V2 + "x\n", {"form": "list"})


def test_parameter_named_after_a_method_of_a_mapping_is_read(tmp_path: Path) -> None:
    template = V2 + "{# parameters:\n  items: {default: kept} #}\n{{ parameters.items }}\n"
    assert _render(tmp_path, template) == "kept"


def test_declaration_is_read_from_the_second_comment() -> None:
    text = V2 + "{# parameters:\n  mode: {}\n  size: {default: 2, choices: [1, 2]} #}\n"
    assert declared_parameters(text, "note.md.j2") == {
        "mode": TemplateParameter(name="mode"),
        "size": TemplateParameter(name="size", default=2, choices=(1, 2)),
    }
    assert TemplateParameter(name="mode").required


# Errors of the values -----------------------------------------------------------------------


@pytest.mark.parametrize(
    ("values", "message"),
    [
        ({"style": "x"}, "declares no parameter style; it declares: form, separator"),
        ({"form": "table"}, "form must be one of 'list', 'sentence', not 'table'"),
        ({"separator": 3}, "separator must be a string, as its default, not 3"),
        ({"form": "\U00100000"}, "holds the private-use character U\\+100000"),
    ],
)
def test_invalid_value_is_rejected(tmp_path: Path, values: dict, message: str) -> None:
    with pytest.raises(RecordError, match=message):
        _render(tmp_path, FORMS, values)


def test_required_parameter_left_unset_is_rejected(tmp_path: Path) -> None:
    template = V2 + "{# parameters:\n  lead: {} #}\n{{ parameters.lead }}\n"
    with pytest.raises(RecordError, match="parameter lead is required; set read.records"):
        _render(tmp_path, template)
    assert _render(tmp_path, template, {"lead": "See"}) == "See"


def test_composite_value_is_rejected_when_the_settings_are_read() -> None:
    with pytest.raises(TypeError, match="must be a string, a number or a boolean"):
        ReadConfig.from_dict(
            {"records": {"templates": {CONTRACT: "n.md.j2"}, "parameters": {CONTRACT: {"a": [1]}}}}
        )


def test_values_for_a_contract_without_a_template_are_rejected() -> None:
    with pytest.raises(ValueError, match="no template for this contract"):
        ReadConfig.from_dict({"records": {"parameters": {CONTRACT: {"form": "list"}}}})
    cleared = ReadConfig.from_dict({"records": {"parameters": {CONTRACT: None}}})
    assert cleared.records.parameters == {CONTRACT: {}}


# Errors of the template ---------------------------------------------------------------------


@pytest.mark.parametrize(
    "read",
    [
        "{{ parameters.style }}",
        "{{ parameters.style | default('x') }}",
        "{% if parameters.style is defined %}x{% endif %}",
        "{{ parameters['style'] }}",
    ],
)
def test_read_of_an_undeclared_parameter_names_it(tmp_path: Path, read: str) -> None:
    template = V2 + "{# parameters:\n  form: {default: list} #}\n" + read + "\n"
    with pytest.raises(
        RecordError, match="reads parameters.style, which its declaration does not list"
    ):
        _render(tmp_path, template)


@pytest.mark.parametrize(
    ("declaration", "message"),
    [
        ("  form: {default: [a]}", "default must be a string, a number or a boolean"),
        ("  form: {fallback: a}", "declares unknown key\\(s\\): fallback"),
        ("  form: {choices: []}", "choices must list at least one value"),
        ("  form: {default: c, choices: [a, b]}", "default 'c' is not one of its choices"),
        ("  - form", "must map each parameter name to its declaration"),
        ("  form: [", "holds invalid YAML"),
    ],
)
def test_invalid_declaration_is_rejected(tmp_path: Path, declaration: str, message: str) -> None:
    template = V2 + "{# parameters:\n" + declaration + "\n#}\nx\n"
    with pytest.raises(RecordError, match=message):
        _render(tmp_path, template)


def test_contract_one_takes_no_parameter(tmp_path: Path) -> None:
    v1 = "{# metaplasmos:record-template@1 #}\n"
    assert _render(tmp_path, v1 + "{{ record.refs | join(', ') }}\n") == "A1, A2"
    with pytest.raises(RecordError, match="declares metaplasmos:record-template@1, whose"):
        _render(tmp_path, v1 + "x\n", {"form": "list"})
    with pytest.raises(RecordError, match="take no comment parameters"):
        _render(tmp_path, v1 + "{# parameters:\n  form: {} #}\nx\n")
    with pytest.raises(RecordError, match="reads parameters, which metaplasmos:record-template@2"):
        _render(tmp_path, v1 + "{{ parameters }}\n")


# Inheritance in a spec ----------------------------------------------------------------------


def _spec(folder: Path, document_read: str = "", part_read: str = "") -> list[str]:
    """Convert a spec of two parts of one record; return the Markdown of each part."""
    (folder / "note.md.j2").write_text(FORMS, encoding="utf-8")
    (folder / "note.yml").write_text(RECORD, encoding="utf-8")
    spec = folder / "spec.yml"
    spec.write_text(
        "output_dir: out\n"
        "read:\n  records:\n    templates:\n      example:note@1: note.md.j2\n"
        "    parameters:\n      example:note@1: {separator: ' & '}\n"
        "documents:\n"
        "  - format: markdown\n"
        + document_read
        + "    parts:\n"
        "      - file: note.yml\n        output: first\n"
        "      - file: note.yml\n        output: second\n" + part_read,
        encoding="utf-8",
    )
    outputs = convert_spec(spec).documents[0].outputs["markdown"].part_outputs
    return [path.read_text(encoding="utf-8").strip() for path in outputs]


def test_values_inherit_name_by_name_from_spec_to_document_to_part(tmp_path: Path) -> None:
    document = "    read:\n      records:\n        parameters:\n          example:note@1: {form: sentence}\n"
    part = "        read:\n          records:\n            parameters:\n              example:note@1: {form: list}\n"
    assert _spec(tmp_path, document, part) == ["See A1 & A2.", "(A1 & A2)"]


def test_null_clears_the_inherited_values(tmp_path: Path) -> None:
    part = "        read:\n          records:\n            parameters:\n              example:note@1: null\n"
    assert _spec(tmp_path, part_read=part) == ["(A1 & A2)", "(A1, A2)"]


def test_invalid_value_stops_the_spec_before_any_write(tmp_path: Path) -> None:
    part = "        read:\n          records:\n            parameters:\n              example:note@1: {form: table}\n"
    with pytest.raises(RecordError, match="must be one of"):
        _spec(tmp_path, part_read=part)
    assert not (tmp_path / "out").exists()
