"""Tests of the declarations of record templates: imported files, the public reader and the CLI."""

from __future__ import annotations

import json
from pathlib import Path
import sys

import pytest
from typer.testing import CliRunner
import yaml

from metaplasmos import TemplateDeclarations, convert_file, read_template_declarations
from metaplasmos.cli import app
from metaplasmos.conversion.exceptions import PackageNotFoundError, TemplateNotFoundError
from metaplasmos.conversion.records import RecordError

V3 = "{# metaplasmos:record-template@3 #}\n"
MAIN_WORDING = (
    "{# wording:\n"
    "  interface: example-glossary@1\n"
    "  language: en\n"
    "  slots:\n"
    "    heading: {default: Glossary}\n"
    "#}\n"
)
PARTS = (
    V3
    + "{# wording:\n  slots:\n    see: {default: 'See {entries}.', placeholders: [entries]}\n#}\n"
    + "{% macro see(refs) %}{{ wording.see(entries=refs | join(', ')) }}{% endmacro %}\n"
)
MAIN = (
    V3
    + MAIN_WORDING
    + '{% import "parts.j2" as parts %}'
    + "# {{ wording.heading }}\n\n{{ parts.see(record.refs) }}\n"
)
RECORD = "_schema: example:glossary@1\nrefs: [A1, A2]\n"


def _write(folder: Path, files: dict[str, str]) -> Path:
    """Write template files into a folder; return the path of the main template."""
    for name, text in files.items():
        (folder / name).write_text(text, encoding="utf-8")
    return folder / "glossary.md.j2"


def _declarations(folder: Path, files: dict[str, str]) -> TemplateDeclarations:
    return read_template_declarations(_write(folder, files))


# Imported, included and extended files ------------------------------------------------------


def test_slots_of_an_imported_file_join_the_declarations(tmp_path: Path) -> None:
    declarations = _declarations(tmp_path, {"glossary.md.j2": MAIN, "parts.j2": PARTS})
    assert declarations.files == ("glossary.md.j2", "parts.j2")
    assert declarations.wording is not None
    slots = declarations.wording.slots
    assert [slots[name].file for name in ("heading", "see")] == ["glossary.md.j2", "parts.j2"]
    assert slots["list_separator"].file is None


def test_a_macro_imported_without_context_reads_the_wording(tmp_path: Path) -> None:
    path = _write(tmp_path, {"glossary.md.j2": MAIN, "parts.j2": PARTS})
    (tmp_path / "glossary.yml").write_text(RECORD, encoding="utf-8")
    settings = {
        "read": {
            "records": {
                "templates": {"example:glossary@1": path.name},
                "wording": {
                    "example:glossary@1": {"values": {"fr": {"see": "Voir {entries}."}}}
                },
            }
        },
        "language": "fr",
    }
    with pytest.warns(UserWarning, match="no value in fr for heading"):
        markdown = convert_file(
            tmp_path / "glossary.yml", config=settings, base_dir=tmp_path, to="markdown"
        )
    assert markdown.strip() == "# Glossary\n\nVoir A1, A2."


@pytest.mark.parametrize(
    "load",
    [
        '{% include "parts.j2" %}',
        '{% from "parts.j2" import see %}',
        '{% include ["parts.j2", "other.j2"] %}',
    ],
)
def test_every_form_of_load_is_followed(tmp_path: Path, load: str) -> None:
    other = V3 + "text\n"
    files = {"glossary.md.j2": V3 + MAIN_WORDING + load, "parts.j2": PARTS, "other.j2": other}
    assert "parts.j2" in _declarations(tmp_path, files).files


def test_an_extended_file_joins_the_declarations(tmp_path: Path) -> None:
    base = (
        V3
        + "{# wording:\n  slots:\n    footer: {default: End}\n#}\n"
        + "{% block body %}{% endblock %}{{ wording.footer }}\n"
    )
    main = V3 + MAIN_WORDING + '{% extends "base.j2" %}{% block body %}text{% endblock %}'
    declarations = _declarations(tmp_path, {"glossary.md.j2": main, "base.j2": base})
    assert declarations.files == ("glossary.md.j2", "base.j2")
    assert declarations.wording is not None and "footer" in declarations.wording.slots


def test_a_file_loaded_twice_is_read_once(tmp_path: Path) -> None:
    main = V3 + MAIN_WORDING + '{% import "parts.j2" as a %}{% include "nested.j2" %}'
    nested = V3 + '{% import "parts.j2" as b %}'
    files = {"glossary.md.j2": main, "parts.j2": PARTS, "nested.j2": nested}
    assert _declarations(tmp_path, files).files == ("glossary.md.j2", "parts.j2", "nested.j2")


def test_two_files_may_declare_one_slot_alike(tmp_path: Path) -> None:
    main = MAIN.replace(
        "    heading: {default: Glossary}\n",
        "    heading: {default: Glossary}\n"
        "    see: {default: 'See {entries}.', placeholders: [entries]}\n",
    )
    _declarations(tmp_path, {"glossary.md.j2": main, "parts.j2": PARTS})


def test_placeholders_of_one_slot_may_differ_in_order(tmp_path: Path) -> None:
    slot = "    pair: {default: '{a} {b}', placeholders: [%s]}\n"
    main = V3 + MAIN_WORDING.replace("  slots:\n", "  slots:\n" + slot % "a, b")
    main += '{% import "parts.j2" as parts %}'
    parts = V3 + "{# wording:\n  slots:\n" + slot % "b, a" + "#}\n"
    _declarations(tmp_path, {"glossary.md.j2": main, "parts.j2": parts})


@pytest.mark.parametrize(
    ("files", "message"),
    [
        (
            {"parts.j2": PARTS.replace("'See {entries}.'", "'Cf. {entries}.'")},
            "declares the slot see with another default or other placeholders than "
            "glossary.md.j2",
        ),
        ({"parts.j2": PARTS.replace(V3, "")}, "must open with the comment of its contract"),
        (
            {"parts.j2": PARTS.replace("@3", "@4")},
            "declares metaplasmos:record-template@4, but this reader implements",
        ),
        (
            {"parts.j2": PARTS.replace(V3, V3 + "{# parameters:\n  form: {default: a}\n#}\n")},
            "holds a comment parameters; the main template alone declares the parameters",
        ),
        (
            {"parts.j2": PARTS.replace("  slots:", "  language: fr\n  slots:")},
            "the main template alone carries interface and language",
        ),
        (
            {"parts.j2": PARTS.replace("wording.see(", "wording.heading(")},
            r"template parts\.j2 reads wording\.heading, which it does not declare",
        ),
        (
            {"parts.j2": PARTS.replace("@3", "@2")},
            "declares metaplasmos:record-template@2, whose templates take no comment wording",
        ),
        (
            {"parts.j2": "{# metaplasmos:record-template@2 #}\n{{ wording.see }}\n"},
            "declares metaplasmos:record-template@2 and reads wording",
        ),
        (
            {"glossary.md.j2": V3 + '{% import "parts.j2" as parts %}'},
            "holds no comment wording with interface and language, but its files declare slots",
        ),
        (
            {"glossary.md.j2": V3 + MAIN_WORDING + "{% include record.file %}"},
            "loads a file by a computed name, at line 8",
        ),
    ],
)
def test_invalid_loaded_file_is_rejected(
    tmp_path: Path, files: dict[str, str], message: str
) -> None:
    main = MAIN.replace(
        "    heading:",
        "    see: {default: 'See {entries}.', placeholders: [entries]}\n    heading:",
    )
    with pytest.raises(RecordError, match=message):
        _declarations(tmp_path, {"glossary.md.j2": main, "parts.j2": PARTS, **files})


def test_a_missing_loaded_file_is_a_missing_template(tmp_path: Path) -> None:
    with pytest.raises(TemplateNotFoundError, match="file loaded by template glossary.md.j2"):
        _declarations(tmp_path, {"glossary.md.j2": MAIN})


def test_earlier_contracts_declare_no_wording(tmp_path: Path) -> None:
    template = "{# metaplasmos:record-template@2 #}\n{# parameters:\n  form: {default: a}\n#}\n"
    declarations = _declarations(tmp_path, {"glossary.md.j2": template})
    assert declarations.to_dict() == {
        "contract": "metaplasmos:record-template@2",
        "parameters": {"form": {"default": "a"}},
        "wording": None,
        "files": ["glossary.md.j2"],
    }


# The public reader --------------------------------------------------------------------------


def test_declarations_write_as_plain_values(tmp_path: Path) -> None:
    written = _declarations(tmp_path, {"glossary.md.j2": MAIN, "parts.j2": PARTS}).to_dict()
    assert written["wording"]["slots"]["see"] == {
        "default": "See {entries}.",
        "placeholders": ["entries"],
        "file": "parts.j2",
    }
    assert written["wording"]["slots"]["range_separator"]["implicit"] is True
    assert yaml.safe_load(yaml.safe_dump(written)) == written


def test_a_template_of_a_package_is_read(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    package = tmp_path / "site" / "example_declarations"
    package.mkdir(parents=True)
    monkeypatch.delitem(sys.modules, "example_declarations", raising=False)
    (package / "__init__.py").write_text("", encoding="utf-8")
    _write(package, {"glossary.md.j2": MAIN, "parts.j2": PARTS})
    monkeypatch.syspath_prepend(str(tmp_path / "site"))
    declarations = read_template_declarations("glossary.md.j2", package="example_declarations")
    assert declarations.files == ("glossary.md.j2", "parts.j2")


def test_a_relative_path_resolves_against_the_base_folder(tmp_path: Path) -> None:
    _write(tmp_path, {"glossary.md.j2": MAIN, "parts.j2": PARTS})
    declarations = read_template_declarations("glossary.md.j2", base_dir=tmp_path)
    assert declarations.contract == "metaplasmos:record-template@3"


def test_a_missing_template_and_package_raise_their_own_errors(tmp_path: Path) -> None:
    with pytest.raises(TemplateNotFoundError):
        read_template_declarations(tmp_path / "missing.j2")
    with pytest.raises(PackageNotFoundError):
        read_template_declarations("glossary.md.j2", package="example_absent_package")


# The command template-declarations ----------------------------------------------------------


runner = CliRunner()


def test_command_prints_the_declarations_as_yaml(tmp_path: Path) -> None:
    path = _write(tmp_path, {"glossary.md.j2": MAIN, "parts.j2": PARTS})
    result = runner.invoke(app, ["template-declarations", str(path)])
    assert result.exit_code == 0, result.output
    assert yaml.safe_load(result.stdout) == read_template_declarations(path).to_dict()


def test_command_prints_json_into_a_file(tmp_path: Path) -> None:
    path = _write(tmp_path, {"glossary.md.j2": MAIN, "parts.j2": PARTS})
    output = tmp_path / "declarations.json"
    result = runner.invoke(
        app, ["template-declarations", str(path), "--format", "json", "-o", str(output)]
    )
    assert result.exit_code == 0, result.output
    written = json.loads(output.read_text(encoding="utf-8"))
    assert written["files"] == ["glossary.md.j2", "parts.j2"]


@pytest.mark.parametrize(
    ("arguments", "code", "message"),
    [
        (["glossary.md.j2", "--format", "xml"], 2, "--format must be text or json"),
        (["missing.j2"], 2, "template not found"),
        (["glossary.md.j2", "--package", "example_absent_package"], 3, "is not installed"),
        (["bad.j2"], 1, "reads wording.heading, which it does not declare"),
        (["glossary.md.j2", "-o", "glossary.md.j2"], 2, "which the template glossary.md.j2 reads"),
        (["glossary.md.j2", "-o", "parts.j2"], 2, "refusing to overwrite parts.j2"),
    ],
)
def test_command_exit_status(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    arguments: list[str],
    code: int,
    message: str,
) -> None:
    _write(tmp_path, {"glossary.md.j2": MAIN, "parts.j2": PARTS})
    (tmp_path / "bad.j2").write_text(V3 + "{{ wording.heading }}\n", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    result = runner.invoke(app, ["template-declarations", *arguments])
    assert result.exit_code == code
    assert message in result.stderr or pytest.fail(result.stderr)
    assert (tmp_path / "glossary.md.j2").read_text(encoding="utf-8") == MAIN
    assert (tmp_path / "parts.j2").read_text(encoding="utf-8") == PARTS


def test_command_refuses_to_overwrite_the_template_of_a_package(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    package = tmp_path / "site" / "example_declarations"
    package.mkdir(parents=True)
    monkeypatch.delitem(sys.modules, "example_declarations", raising=False)
    (package / "__init__.py").write_text("", encoding="utf-8")
    _write(package, {"glossary.md.j2": MAIN, "parts.j2": PARTS})
    monkeypatch.syspath_prepend(str(tmp_path / "site"))
    target = package / "glossary.md.j2"
    arguments = ["glossary.md.j2", "--package", "example_declarations", "-o", str(target)]
    result = runner.invoke(app, ["template-declarations", *arguments])
    assert result.exit_code == 2
    assert target.read_text(encoding="utf-8") == MAIN


@pytest.mark.parametrize(
    ("template", "code"),
    [({"path": "missing.j2"}, 2), ({"package": "example_absent_package", "path": "t.j2"}, 3)],
)
def test_convert_file_exits_with_the_status_of_a_missing_template(
    tmp_path: Path, template: dict, code: int
) -> None:
    config = tmp_path / "settings.yml"
    entry = template["path"] if "package" not in template else template
    config.write_text(
        yaml.safe_dump({"read": {"records": {"templates": {"example:glossary@1": entry}}}}),
        encoding="utf-8",
    )
    (tmp_path / "glossary.yml").write_text(RECORD, encoding="utf-8")
    result = runner.invoke(
        app, ["convert-file", str(tmp_path / "glossary.yml"), "--config", str(config)]
    )
    assert result.exit_code == code, result.stderr
