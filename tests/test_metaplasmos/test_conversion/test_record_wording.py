"""Tests of the wording slots of record templates: values, languages, files and errors."""

from __future__ import annotations

from pathlib import Path
import sys
import warnings

import pytest

from metaplasmos import convert_file
from metaplasmos.api import convert_spec
from metaplasmos.conversion.exceptions import FileFormatError
from metaplasmos.conversion.records import RecordError

CONTRACT = "example:glossary@1"
V3 = "{# metaplasmos:record-template@3 #}\n"
WORDING = (
    "{# wording:\n"
    "  interface: example-glossary@1\n"
    "  language: en\n"
    "  slots:\n"
    "    heading: {default: Glossary}\n"
    "    see: {default: '*See* {entries}.', placeholders: [entries]}\n"
    "    kinds: {default: {noun: noun, verb: verb}}\n"
    "#}\n"
)
BODY = (
    "# {{ wording.heading }}\n\n"
    "{% for entry in record.entries %}"
    "- {{ entry.term | escape_markdown }}: {{ wording.kinds[entry.kind] }}\n"
    "{% endfor %}\n"
    "{{ wording.see(entries=record.refs | join(wording.list_separator)) }}\n"
)
GLOSSARY = V3 + WORDING + BODY
RECORD = (
    f"_schema: {CONTRACT}\n"
    "entries:\n  - {term: Lemma, kind: noun}\n  - {term: Prove, kind: verb}\n"
    "refs: ['*A1*', A2]\n"
)
FRENCH = {
    "heading": "Glossaire",
    "see": "*Voir* {entries}.",
    "kinds": {"noun": "nom", "verb": "verbe"},
}
VALUES_FILE = (
    "_schema: metaplasmos:wording-values@1\n"
    "interface: example-glossary@1\n"
    "values:\n"
    "  fr:\n"
    "    heading: Glossaire\n"
    "    see: '*Voir* {entries}.'\n"
    "    kinds: {noun: nom, verb: verbe}\n"
)


def _settings(wording: dict | None = None, language: str | None = None) -> dict:
    """Return settings that name the glossary template, with wording values and a language."""
    records: dict = {"templates": {CONTRACT: "glossary.md.j2"}}
    if wording is not None:
        records["wording"] = {CONTRACT: wording}
    settings: dict = {"read": {"records": records}}
    if language is not None:
        settings["language"] = language
    return settings


def _convert(
    folder: Path,
    wording: dict | None = None,
    language: str | None = None,
    template: str = GLOSSARY,
    to: str = "markdown",
    record: str = RECORD,
) -> str:
    """Convert the glossary record with a template, wording values and a language."""
    (folder / "glossary.md.j2").write_text(template, encoding="utf-8")
    path = folder / "glossary.yml"
    path.write_text(record, encoding="utf-8")
    return convert_file(
        path, config=_settings(wording, language), base_dir=folder, to=to  # type: ignore[arg-type]
    ).strip()


def _convert_quietly(folder: Path, **options: object) -> tuple[str, list[str]]:
    """Convert the glossary record; return the output and the message of each warning."""
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        output = _convert(folder, **options)  # type: ignore[arg-type]
    return output, [str(item.message) for item in caught if item.category is UserWarning]


# Defaults and languages ---------------------------------------------------------------------


def test_defaults_print_without_a_language_and_without_a_warning(tmp_path: Path) -> None:
    output, messages = _convert_quietly(tmp_path, wording={"values": {"fr": FRENCH}})
    assert output.splitlines()[0] == "# Glossary"
    assert "- Lemma: noun" in output
    assert messages == []


def test_values_of_the_language_print(tmp_path: Path) -> None:
    output, messages = _convert_quietly(
        tmp_path, wording={"values": {"fr": FRENCH}}, language="fr"
    )
    assert output.splitlines()[0] == "# Glossaire"
    assert "- Lemma: nom" in output and "- Prove: verbe" in output
    assert messages == []


def test_fixed_text_is_literal_and_an_argument_reads_as_markdown(tmp_path: Path) -> None:
    latex = _convert(tmp_path, wording={"values": {"fr": FRENCH}}, language="fr", to="latex")
    assert "*Voir* \\textit{A1}, A2." in latex


def test_a_tag_falls_back_to_the_tag_without_its_last_subtag(tmp_path: Path) -> None:
    output, messages = _convert_quietly(
        tmp_path, wording={"values": {"fr": FRENCH}}, language="fr-CA"
    )
    assert output.splitlines()[0] == "# Glossaire"
    assert messages == []


def test_a_more_specific_tag_overrides_a_value_and_table_entries(tmp_path: Path) -> None:
    values = {"fr": FRENCH, "fr-CA": {"heading": "Lexique", "kinds": {"verb": "verbe (CA)"}}}
    output, _ = _convert_quietly(tmp_path, wording={"values": values}, language="fr-CA")
    assert output.splitlines()[0] == "# Lexique"
    assert "- Lemma: nom" in output and "- Prove: verbe (CA)" in output


def test_tags_compare_without_regard_to_case(tmp_path: Path) -> None:
    output, _ = _convert_quietly(tmp_path, wording={"values": {"FR": FRENCH}}, language="fr-ca")
    assert output.splitlines()[0] == "# Glossaire"


def test_missing_values_print_their_defaults_with_one_warning(tmp_path: Path) -> None:
    values = {"fr": {"heading": "Glossaire", "kinds": {"noun": "nom"}}}
    output, messages = _convert_quietly(tmp_path, wording={"values": values}, language="fr")
    assert "- Prove: verb" in output and "\\*See\\*" in output
    assert messages == [
        "template glossary.md.j2 of example:glossary@1: no value in fr for see, kinds (verb); "
        "the defaults in en print"
    ]


def test_the_language_of_the_defaults_needs_no_value(tmp_path: Path) -> None:
    output, messages = _convert_quietly(tmp_path, language="en-GB")
    assert output.splitlines()[0] == "# Glossary"
    assert messages == []


def test_the_implicit_slots_take_values_and_need_none(tmp_path: Path) -> None:
    values = {"fr": {**FRENCH, "list_separator": " ; "}}
    output, messages = _convert_quietly(tmp_path, wording={"values": values}, language="fr")
    assert "*A1* ; A2." in output
    output, messages = _convert_quietly(
        tmp_path, wording={"values": {"fr": FRENCH}}, language="fr"
    )
    assert "*A1*, A2." in output and messages == []


def test_doubled_braces_print_as_braces_in_every_text_slot(tmp_path: Path) -> None:
    values = {"fr": {**FRENCH, "heading": "Glossaire {{fr}}", "see": "{{Voir}} {entries}."}}
    output, _ = _convert_quietly(tmp_path, wording={"values": values}, language="fr")
    # The Markdown writer writes a literal brace escaped.
    assert output.splitlines()[0] == "# Glossaire \\{fr\\}"
    assert output.splitlines()[-1] == "\\{Voir\\} *A1*, A2."


def test_an_empty_value_prints_nothing(tmp_path: Path) -> None:
    values = {"fr": {**FRENCH, "heading": ""}}
    output, _ = _convert_quietly(tmp_path, wording={"values": values}, language="fr")
    assert output.splitlines()[0] == "#"


def test_a_table_returns_none_for_an_identifier_it_lacks(tmp_path: Path) -> None:
    body = (
        "{% for entry in record.entries %}"
        "{{ wording.kinds[entry.kind] is none }} {% endfor %}\n"
    )
    record = RECORD.replace("kind: verb", "kind: adverb")
    output = _convert(tmp_path, template=V3 + WORDING + body, record=record)
    assert output == "False True"


# Checks of the values -----------------------------------------------------------------------


@pytest.mark.parametrize(
    ("values", "message"),
    [
        ({"fr": {"title": "Titre"}}, "declares no slot title; it declares: heading, kinds"),
        ({"fr": {"see": "Voir {items}."}}, "the fields differ from the placeholders entries"),
        ({"fr": {"see": "Voir {entries.name}."}}, "must be a plain name"),
        ({"fr": {"heading": {"a": "b"}}}, "must be a text, as its default"),
        ({"fr": {"kinds": "nom"}}, "must be a table of words, as its default"),
        ({"fr": {"kinds": {"noun": 1}}}, "each identifier and each word of a table"),
    ],
)
def test_invalid_value_is_rejected(tmp_path: Path, values: dict, message: str) -> None:
    with pytest.raises(RecordError, match=message):
        _convert(tmp_path, wording={"values": values})


def test_values_are_checked_in_every_language_before_the_render(tmp_path: Path) -> None:
    values = {"fr": FRENCH, "de": {"see": "Siehe."}}
    with pytest.raises(RecordError, match=r"wording\.example:glossary@1\.values\.de\.see"):
        _convert(tmp_path, wording={"values": values}, language="fr")


def test_an_interface_other_than_that_of_the_template_is_rejected(tmp_path: Path) -> None:
    wording = {"interface": "example-glossary@2", "values": {"fr": FRENCH}}
    with pytest.raises(RecordError, match="fill the interface example-glossary@2"):
        _convert(tmp_path, wording=wording)


@pytest.mark.parametrize(
    ("language", "message"),
    [("f", "is not a language tag"), ("fr_CA", "is not a language tag")],
)
def test_invalid_language_is_rejected(tmp_path: Path, language: str, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        _convert(tmp_path, language=language)


# Reads in the template ----------------------------------------------------------------------


@pytest.mark.parametrize(
    ("body", "message"),
    [
        ("{{ wording.see }}\n", r"prints wording\.see without a call"),
        ("{{ wording.kinds }}\n", r"wording\.kinds is a table"),
        ("{{ wording }}\n", "prints wording itself"),
        ("{{ wording.see() }}\n", "with missing entries"),
        ("{{ wording.see(entries='A', other='B') }}\n", "with undeclared other"),
        ("{{ wording.see(entries=record.missing) }}\n", "to the placeholder entries"),
        ("{{ wording.see(entries=true) }}\n", "passes True to the placeholder entries"),
        ("{{ wording[record.slot] }}\n", r"reads wording\.title, which no file"),
    ],
)
def test_invalid_read_is_rejected_when_the_template_renders(
    tmp_path: Path, body: str, message: str
) -> None:
    with pytest.raises(RecordError, match=message):
        _convert(tmp_path, template=V3 + WORDING + body, record=RECORD + "slot: title\n")


def test_read_of_an_undeclared_slot_is_rejected_before_the_render(tmp_path: Path) -> None:
    with pytest.raises(RecordError, match=r"reads wording\.title, which it does not declare"):
        _convert(tmp_path, template=V3 + WORDING + "{% if false %}{{ wording.title }}{% endif %}")


def test_a_template_may_not_declare_an_implicit_slot(tmp_path: Path) -> None:
    template = V3 + WORDING.replace("  slots:\n", "  slots:\n    list_separator: {default: ' '}\n")
    with pytest.raises(RecordError, match="declares this slot"):
        _convert(tmp_path, template=template)


@pytest.mark.parametrize(
    ("declaration", "message"),
    [
        ("{# wording:\n  language: en\n#}\n", "needs a string interface and a string language"),
        ("{# wording:\n  interface: glossary\n  language: en\n#}\n", "must name the interface"),
        ("{# wording:\n  interface: g@1\n  language: en_US\n#}\n", "is not a language tag"),
        (
            "{# wording:\n  interface: g@1\n  language: en\n  slots: {a: {default: '{b}'}}\n#}\n",
            r"the fields of the default, \{b\}, differ from the placeholders, none",
        ),
        (
            "{# wording:\n  interface: g@1\n  language: en\n"
            "  slots: {a: {placeholders: []}}\n#}\n",
            "needs a default",
        ),
    ],
)
def test_invalid_wording_comment_is_rejected(
    tmp_path: Path, declaration: str, message: str
) -> None:
    with pytest.raises(RecordError, match=message):
        _convert(tmp_path, template=V3 + declaration + "text\n")


# Earlier contracts --------------------------------------------------------------------------


def test_wording_values_for_a_template_two_are_rejected(tmp_path: Path) -> None:
    template = "{# metaplasmos:record-template@2 #}\ntext\n"
    with pytest.raises(RecordError, match=r"take no wording\. A lower level clears"):
        _convert(tmp_path, wording={"values": {"fr": {"heading": "Titre"}}}, template=template)


@pytest.mark.parametrize(
    ("template", "message"),
    [
        ("{# metaplasmos:record-template@2 #}\n" + WORDING + "text\n", "take no comment wording"),
        ("{# metaplasmos:record-template@2 #}\n{{ wording.heading }}\n", "reads wording, which"),
    ],
)
def test_a_template_two_reads_no_wording(tmp_path: Path, template: str, message: str) -> None:
    with pytest.raises(RecordError, match=message):
        _convert(tmp_path, template=template)


def test_a_template_two_may_name_its_own_variable_wording(tmp_path: Path) -> None:
    template = "{# metaplasmos:record-template@2 #}\n{% set wording = 'own' %}{{ wording }}\n"
    assert _convert(tmp_path, template=template) == "own"


# Files of values ----------------------------------------------------------------------------


def test_a_file_of_values_supplies_the_values(tmp_path: Path) -> None:
    (tmp_path / "french.yml").write_text(VALUES_FILE, encoding="utf-8")
    output, messages = _convert_quietly(
        tmp_path, wording={"values_file": "french.yml"}, language="fr"
    )
    assert output.splitlines()[0] == "# Glossaire" and messages == []


def test_values_of_the_settings_override_the_file_slot_by_slot(tmp_path: Path) -> None:
    (tmp_path / "french.yml").write_text(VALUES_FILE, encoding="utf-8")
    wording = {"values_file": "french.yml", "values": {"fr": {"kinds": {"verb": "action"}}}}
    output, _ = _convert_quietly(tmp_path, wording=wording, language="fr")
    assert output.splitlines()[0] == "# Glossaire"
    assert "- Lemma: nom" in output and "- Prove: action" in output


@pytest.mark.parametrize(
    ("text", "message"),
    [
        (VALUES_FILE.split("\n", 1)[1], "opens with the key _schema"),
        (VALUES_FILE.replace("wording-values@1", "wording-values@2"), "a file of values declares"),
        (VALUES_FILE.replace("interface: example-glossary@1\n", ""), "names its interface"),
        (VALUES_FILE + "notes: none\n", r"unknown key\(s\) notes"),
        (VALUES_FILE.replace("example-glossary@1", "example-index@1"), "fill the interface"),
    ],
)
def test_invalid_file_of_values_is_rejected(tmp_path: Path, text: str, message: str) -> None:
    (tmp_path / "french.yml").write_text(text, encoding="utf-8")
    with pytest.raises(RecordError, match=message):
        _convert(tmp_path, wording={"values_file": "french.yml"})


@pytest.mark.parametrize(
    "text", [VALUES_FILE.split("\n", 1)[1], VALUES_FILE.replace("values@1", "values@2")]
)
def test_a_wrong_format_of_a_file_of_values_exits_with_status_two(
    tmp_path: Path, text: str
) -> None:
    (tmp_path / "french.yml").write_text(text, encoding="utf-8")
    with pytest.raises(FileFormatError) as caught:
        _convert(tmp_path, wording={"values_file": "french.yml"})
    assert caught.value.exit_code == 2


def test_a_missing_file_of_values_is_rejected(tmp_path: Path) -> None:
    with pytest.raises(RecordError, match="file of values not found"):
        _convert(tmp_path, wording={"values_file": "french.yml"})


def _install_values(root: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Place a package with a file of French values for ``example-glossary@1`` on the path."""
    package = root / "example_wording"
    (package / "values").mkdir(parents=True)
    (package / "__init__.py").write_text("", encoding="utf-8")
    # Two tests plant this package in two folders; each must import its own.
    monkeypatch.delitem(sys.modules, "example_wording", raising=False)
    (package / "values" / "glossary-fr.yml").write_text(VALUES_FILE, encoding="utf-8")
    monkeypatch.syspath_prepend(str(root))


def test_glossary_prints_in_french_from_a_file_of_a_package(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _install_values(tmp_path / "site", monkeypatch)
    wording = {"values_file": {"package": "example_wording", "path": "values/glossary-fr.yml"}}
    output, messages = _convert_quietly(tmp_path, wording=wording, language="fr-FR")
    assert output == "# Glossaire\n\n- Lemma: nom\n- Prove: verbe\n\n\\*Voir\\* *A1*, A2."
    assert messages == []


# Inheritance in a spec ----------------------------------------------------------------------


def _spec(folder: Path, spec_keys: str, document_keys: str = "", part_keys: str = "") -> list[str]:
    """Convert a spec of two parts of the glossary; return the first line of each part."""
    (folder / "glossary.md.j2").write_text(GLOSSARY, encoding="utf-8")
    (folder / "glossary.yml").write_text(RECORD, encoding="utf-8")
    (folder / "french.yml").write_text(VALUES_FILE, encoding="utf-8")
    spec = folder / "spec.yml"
    spec.write_text(
        "output_dir: out\n"
        "read:\n  records:\n    templates:\n      example:glossary@1: glossary.md.j2\n"
        + spec_keys
        + "documents:\n"
        "  - format: markdown\n"
        + document_keys
        + "    parts:\n"
        "      - file: glossary.yml\n        output: first\n"
        "      - file: glossary.yml\n        output: second\n" + part_keys,
        encoding="utf-8",
    )
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        outputs = convert_spec(spec).documents[0].outputs["markdown"].part_outputs
    return [path.read_text(encoding="utf-8").splitlines()[0] for path in outputs]


SPEC_VALUE = (
    "    wording:\n      example:glossary@1:\n        values: {fr: {heading: Lexique}}\n"
)


def test_language_inherits_from_spec_to_document_to_part(tmp_path: Path) -> None:
    spec = SPEC_VALUE + "language: fr\n"
    part = "        language: en\n"
    assert _spec(tmp_path, spec, part_keys=part) == ["# Lexique", "# Glossary"]


def test_null_clears_the_inherited_language(tmp_path: Path) -> None:
    spec = SPEC_VALUE + "language: fr\n"
    part = "        language: null\n"
    assert _spec(tmp_path, spec, part_keys=part) == ["# Lexique", "# Glossary"]


def test_a_value_of_the_spec_overrides_the_file_of_a_document(tmp_path: Path) -> None:
    document = (
        "    language: fr\n"
        "    read:\n      records:\n        wording:\n          example:glossary@1:\n"
        "            values_file: french.yml\n"
    )
    assert _spec(tmp_path, SPEC_VALUE, document) == ["# Lexique", "# Lexique"]


def test_null_clears_an_inherited_value_so_the_file_prints(tmp_path: Path) -> None:
    document = (
        "    language: fr\n"
        "    read:\n      records:\n        wording:\n          example:glossary@1:\n"
        "            values_file: french.yml\n"
    )
    part = (
        "        read:\n          records:\n            wording:\n"
        "              example:glossary@1: {values: {fr: {heading: null}}}\n"
    )
    assert _spec(tmp_path, SPEC_VALUE, document, part) == ["# Lexique", "# Glossaire"]


def test_a_lower_file_of_values_replaces_the_inherited_file_whole(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A merge key by key would read other.yml from the package of the spec, and fail.
    _install_values(tmp_path / "site", monkeypatch)
    (tmp_path / "other.yml").write_text(
        VALUES_FILE.replace("    heading: Glossaire\n", ""), encoding="utf-8"
    )
    spec = (
        "    wording:\n      example:glossary@1:\n        values_file:\n"
        "          {package: example_wording, path: values/glossary-fr.yml}\n"
        "language: fr\n"
    )
    part = (
        "        read:\n          records:\n            wording:\n"
        "              example:glossary@1: {values_file: other.yml}\n"
    )
    assert _spec(tmp_path, spec, part_keys=part) == ["# Glossaire", "# Glossary"]


def test_invalid_language_in_a_spec_is_rejected(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="must be a language tag"):
        _spec(tmp_path, "language: 3\n")
