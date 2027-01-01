"""Tests of the reader of YAML records: templates, filters, literal values and errors."""

from __future__ import annotations

from pathlib import Path
import shutil

import pytest
from typer.testing import CliRunner

from metaplasmos import convert_file, convert_string
from metaplasmos.api import convert_spec
from metaplasmos.cli import app
from metaplasmos.conversion import ConversionConfig, OverwriteError
from metaplasmos.conversion.nodes import Section
from metaplasmos.conversion.parser import MarkdownParser
from metaplasmos.conversion.read_config import ReadConfig
from metaplasmos.conversion.records import (
    RecordError,
    RecordsReader,
    _bullet_list,
    _heading,
    _shift_headings,
    restore_literals,
)

FIXTURES = Path(__file__).resolve().parents[2] / "fixtures" / "records"
TEMPLATES = {
    "example:term@1": "templates/term.md.j2",
    "example:procedure@1": "templates/procedure.md.j2",
}
SETTINGS = {"read": {"records": {"templates": TEMPLATES}}}
LOCATION = r"C:\data [[raw]] \[m\] ==h=="
DECLARATION = "{# metaplasmos:record-template@1 #}\n"


@pytest.fixture
def records(tmp_path: Path) -> Path:
    """Copy the record fixtures into a folder that a test may write."""
    folder = tmp_path / "records"
    shutil.copytree(FIXTURES, folder)
    return folder


def _write_record(folder: Path, template: str, record: str = "") -> Path:
    """Write a template and a record of the contract ``example:note@1`` that it renders."""
    (folder / "note.md.j2").write_text(template, encoding="utf-8")
    path = folder / "note.yml"
    path.write_text(f"_schema: example:note@1\n{record}", encoding="utf-8")
    return path


def _note_settings() -> dict:
    return {"read": {"records": {"templates": {"example:note@1": "note.md.j2"}}}}


# Conversion of records ----------------------------------------------------------------------


def test_plain_record_converts_to_latex() -> None:
    latex = convert_file(FIXTURES / "term.yml", config=SETTINGS, base_dir=FIXTURES)
    assert latex.startswith("\\section{Fixed point}")
    assert "A point that a map sends to itself." in latex
    assert "\\item The origin under a rotation." in latex


def test_plain_record_converts_to_markdown() -> None:
    markdown = convert_file(
        FIXTURES / "term.yml", config=SETTINGS, base_dir=FIXTURES, to="markdown"
    )
    assert markdown.startswith("# Fixed point\n")
    assert "- Every point under the identity." in markdown


def test_resolved_record_shifts_the_headings_of_its_steps() -> None:
    latex = convert_file(FIXTURES / "procedure.yml", config=SETTINGS, base_dir=FIXTURES)
    assert "\\subsection{Measure}" in latex
    assert "\\subsubsection{Inputs}" in latex
    assert "\\subsection{Compare}" in latex
    assert "# a comment, not a heading" in latex


def test_escaped_value_reads_as_literal_text_in_both_writers() -> None:
    latex = convert_file(FIXTURES / "procedure.yml", config=SETTINGS, base_dir=FIXTURES)
    literal = "C:\\textbackslash{}data [[raw]] \\textbackslash{}[m\\textbackslash{}]"
    assert f"Data folder: {literal}" in latex
    assert "==h==." in latex
    markdown = convert_file(
        FIXTURES / "procedure.yml", config=SETTINGS, base_dir=FIXTURES, to="markdown"
    )
    assert "C:&#92;data &#91;&#91;raw&#93;&#93; &#92;&#91;m&#92;&#93; \\=\\=h\\=\\=." in markdown
    assert convert_string(markdown) == latex
    assert "\U00100000" not in latex + markdown


def test_heading_anchor_applies_to_the_heading_filter() -> None:
    settings = {"read": {"headings": {"anchor_level": 2}, "records": {"templates": TEMPLATES}}}
    markdown = convert_file(
        FIXTURES / "term.yml", config=settings, base_dir=FIXTURES, to="markdown"
    )
    assert markdown.startswith("# Fixed point\n")


def test_literal_text_passed_again_through_escape_markdown_keeps_its_text(
    records: Path,
) -> None:
    """A wording value or an escaped field passed through escape_markdown prints its own text."""
    template = (
        "{# metaplasmos:record-template@3 #}\n"
        "{# wording:\n  interface: example-note@1\n  language: en\n"
        "  slots: {see: {default: 'See [x].'}} #}\n"
        "A {{ wording.see | escape_markdown }} B\n\n"
        "C {{ record.title | escape_markdown | escape_markdown }} D\n"
    )
    path = _write_record(records, template, "title: '*Method*'\n")
    for writer in ("latex", "markdown"):
        text = convert_file(path, config=_note_settings(), base_dir=records, to=writer)
        assert not any(ord(char) >= 0x100000 for char in text)
    latex = convert_file(path, config=_note_settings(), base_dir=records)
    assert "A See [x]. B" in latex
    assert "C *Method* D" in latex


def test_reserved_character_left_after_restoring_stops_the_run() -> None:
    """A reserved character that survives the restoration of the literals never reaches output."""
    settings = ReadConfig()
    document = MarkdownParser().parse("A \U00100000 B\n", settings)
    with pytest.raises(RecordError, match="still holds the character U\\+10FFFE"):
        restore_literals(document, ["x\U0010fffe"], settings)


def test_restored_heading_takes_the_identifier_of_its_text(records: Path) -> None:
    path = _write_record(
        records,
        DECLARATION + "{{ record.title | escape_markdown | heading(1) }}\n",
        "title: A b\n",
    )
    settings = ReadConfig.from_dict(_note_settings()["read"])
    rendered = RecordsReader(settings, records).render(path)
    document = restore_literals(
        MarkdownParser().parse(rendered.markdown, settings), rendered.literals, settings
    )
    plain = MarkdownParser().parse("# A b\n", settings)
    section = document.children[0]
    assert isinstance(section, Section)
    assert section.identifier == plain.children[0].identifier == "a-b"
    assert section.text == "A b"


def test_spec_resolves_templates_against_its_folder(records: Path) -> None:
    spec = records / "spec.yml"
    spec.write_text(
        "output_dir: out\n"
        "read:\n  records:\n    templates:\n"
        "      example:term@1: templates/term.md.j2\n"
        "documents:\n  - parts:\n      - file: term.yml\n",
        encoding="utf-8",
    )
    result = convert_spec(spec)
    latex = result.documents[0].outputs["latex"].part_outputs[0].read_text(encoding="utf-8")
    assert latex.startswith("\\section{Fixed point}")


def test_spec_refuses_to_overwrite_a_template(records: Path) -> None:
    shutil.copy(records / "templates" / "term.md.j2", records / "templates" / "term.tex")
    spec = records / "spec.yml"
    spec.write_text(
        "output_dir: out\n"
        "read:\n  records:\n    templates:\n"
        "      example:term@1: templates/term.tex\n"
        "documents:\n  - parts:\n      - file: term.yml\n        output: ../templates/term\n",
        encoding="utf-8",
    )
    with pytest.raises(OverwriteError):
        convert_spec(spec)


def test_cli_resolves_templates_against_the_settings_file(records: Path) -> None:
    settings = records / "settings.yml"
    settings.write_text(
        "read:\n  records:\n    templates:\n      example:term@1: templates/term.md.j2\n",
        encoding="utf-8",
    )
    result = CliRunner().invoke(
        app, ["convert-file", str(records / "term.yml"), "--config", str(settings)]
    )
    assert result.exit_code == 0, result.output
    assert "\\section{Fixed point}" in result.stdout


def test_field_named_like_a_mapping_method_reads_as_the_field(records: Path) -> None:
    path = _write_record(
        records,
        DECLARATION
        + "{{ record.items | bullet_list }} {{ record._schema }}"
        + " {{ record.keys() | list | length }}\n",
        "items: [a, b]\n",
    )
    rendered = convert_file(path, config=_note_settings(), base_dir=records, to="markdown")
    assert rendered.strip() == "- a\n- b example:note@1 2"


# Default templates of a package -------------------------------------------------------------


def _install_package(root: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Place a package with a default template of ``example:term@1`` on the import path."""
    package = root / "example_templates"
    (package / "templates").mkdir(parents=True)
    (package / "__init__.py").write_text("", encoding="utf-8")
    (package / "templates" / "term.md.j2").write_text(
        DECLARATION + "Default: {{ record.term | escape_markdown }}\n", encoding="utf-8"
    )
    monkeypatch.syspath_prepend(str(root))


def test_default_template_loads_from_a_package(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _install_package(tmp_path / "site", monkeypatch)
    settings = {
        "read": {
            "records": {
                "templates": {
                    "example:term@1": {
                        "package": "example_templates",
                        "path": "templates/term.md.j2",
                    }
                }
            }
        }
    }
    assert convert_file(FIXTURES / "term.yml", config=settings).strip() == "Default: Fixed point"


def test_consumer_template_replaces_the_default_of_a_package(
    records: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _install_package(records.parent / "site", monkeypatch)
    spec = records / "spec.yml"
    spec.write_text(
        "output_dir: out\n"
        "read:\n  records:\n    templates:\n"
        "      example:term@1: {package: example_templates, path: templates/term.md.j2}\n"
        "documents:\n"
        "  - parts:\n"
        "      - file: term.yml\n        output: default\n"
        "      - file: term.yml\n        output: consumer\n"
        "        read:\n          records:\n            templates:\n"
        "              example:term@1: templates/term.md.j2\n",
        encoding="utf-8",
    )
    default, consumer = convert_spec(spec).documents[0].outputs["latex"].part_outputs
    assert default.read_text(encoding="utf-8").strip() == "Default: Fixed point"
    assert consumer.read_text(encoding="utf-8").startswith("\\section{Fixed point}")


# Errors -------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("record", "message"),
    [
        ("- a list\n", "a record is a YAML mapping"),
        ("title: x\n", "a record names its contract in a string _schema"),
        ("_schema: 3\n", "a record names its contract in a string _schema"),
        ("_schema: example:other@1\n", "no template for the contract 'example:other@1'"),
    ],
)
def test_invalid_record_is_rejected(records: Path, record: str, message: str) -> None:
    path = records / "invalid.yml"
    path.write_text(record, encoding="utf-8")
    with pytest.raises(RecordError, match=message):
        convert_file(path, config=SETTINGS, base_dir=records)


@pytest.mark.parametrize(
    ("template", "record", "message"),
    [
        ("No declaration.\n", "", "must open with the comment"),
        ("{# metaplasmos:record-template@4 #}\n", "", "declares metaplasmos:record-template@4"),
        (DECLARATION + "{{ record.missing }}\n", "", "missing"),
        (DECLARATION + "{{ record.title | heading(7) }}\n", "title: x\n", "beyond 6"),
        (DECLARATION + "{{ record.title | heading(0) }}\n", "title: x\n", "level from 1"),
        (
            DECLARATION + "{{ record.body | shift_headings(5) }}\n",
            "body: '## x'\n",
            "beyond level 6",
        ),
        (DECLARATION + "{{ record.title | bullet_list }}\n", "title: x\n", "needs a sequence"),
        (DECLARATION + "{{ record.title }}\n", "title: \"\\U00100000\"\n", "reserves"),
        (
            DECLARATION + "{{ record.a | escape_markdown }}{{ record.b }}\n",
            "a: x\nb: \"\\U00100000\"\n",
            "the record holds the private-use character U\\+100000",
        ),
        (DECLARATION + "{{ '\\U00100000' }}\n", "", "U\\+100000, which the reader reserves"),
        (DECLARATION + "{{ record.title }}\n", "title: \"\\U0010FFFE\"\n", "U\\+10FFFE"),
        (DECLARATION + "\U0010ffff\n", "", "template note.md.j2 holds .* U\\+10FFFF"),
        (DECLARATION + "{{ '\\U0010fffe' }}\n", "", "U\\+10FFFE, which the reader reserves"),
    ],
)
def test_invalid_template_or_rendering_is_rejected(
    records: Path, template: str, record: str, message: str
) -> None:
    path = _write_record(records, template, record)
    with pytest.raises(RecordError, match=message):
        convert_file(path, config=_note_settings(), base_dir=records)


@pytest.mark.parametrize(
    ("expression", "cause"),
    [
        ('{{ "{a}".format(b=1) }}', KeyError),
        ('{{ "{0}".format() }}', IndexError),
        ("{{ 1 // 0 }}", ZeroDivisionError),
        ("{{ range(10 ** 8) }}", OverflowError),
        ("{% macro loop_() %}{{ loop_() }}{% endmacro %}{{ loop_() }}", RecursionError),
    ],
)
def test_exception_of_a_template_names_the_record_and_the_template(
    records: Path, expression: str, cause: type[Exception]
) -> None:
    path = _write_record(records, DECLARATION + expression + "\n")
    with pytest.raises(RecordError, match=r"note\.yml: template note\.md\.j2: ") as error:
        convert_file(path, config=_note_settings(), base_dir=records)
    assert isinstance(error.value.__cause__, cause)


def test_missing_template_file_is_rejected(records: Path) -> None:
    settings = {"read": {"records": {"templates": {"example:term@1": "absent.md.j2"}}}}
    with pytest.raises(RecordError, match="template not found"):
        convert_file(records / "term.yml", config=settings, base_dir=records)


def test_template_source_rejects_an_unknown_key() -> None:
    with pytest.raises(ValueError):
        ConversionConfig.from_dict(
            {"read": {"records": {"templates": {"a": {"path": "x", "folder": "y"}}}}}
        )


# Filters ------------------------------------------------------------------------------------


def test_heading_adds_the_anchor_level() -> None:
    assert _heading("Aim", 1, anchor_level=1) == "# Aim"
    assert _heading("Aim", 2, anchor_level=3) == "#### Aim"
    assert _heading("Aim", 6, anchor_level=1) == "###### Aim"


def test_shift_headings_skips_fenced_code() -> None:
    body = "# A\n```\n# code\n```\n~~~\n## code\n~~~\n## B"
    assert _shift_headings(body, 1) == "## A\n```\n# code\n```\n~~~\n## code\n~~~\n### B"


def test_shift_headings_by_zero_keeps_the_value() -> None:
    assert _shift_headings("# A\ntext", 0) == "# A\ntext"


def test_bullet_list_indents_continuation_lines() -> None:
    assert _bullet_list(["one", "two\nlines", "three\n\nparagraphs"]) == (
        "- one\n- two\n  lines\n- three\n\n  paragraphs"
    )


def test_bullet_list_of_no_item_is_empty() -> None:
    assert _bullet_list([]) == ""
