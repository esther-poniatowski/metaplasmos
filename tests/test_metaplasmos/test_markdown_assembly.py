"""Tests of the main Markdown note of a document: its embeds, its placeholders and its checks."""

from __future__ import annotations

from pathlib import Path
import re
import shutil

import pytest
import yaml

from metaplasmos.api import convert_spec
from metaplasmos.config.exceptions import SpecValidationError
from metaplasmos.conversion import OverwriteError
from metaplasmos.conversion.markdown_assembly import build_embeds, embed_path

FIXTURE = Path(__file__).parent.parent / "fixtures" / "embeds"


def _run(tmp_path: Path, spec: dict):
    """Write a spec in the folder of the sources and convert it."""
    path = tmp_path / "metaplasmos.yml"
    path.write_text(yaml.safe_dump(spec, sort_keys=False), encoding="utf-8")
    return convert_spec(path)


@pytest.fixture(name="fixture")
def fixture_copy(tmp_path: Path) -> Path:
    """Copy the public fixture of embeds, so that its outputs land in a temporary folder.

    The copy leaves out the outputs and the settings of Obsidian that a manual check writes
    into the fixture, so that the manual check cannot change a test.
    """
    target = tmp_path / "embeds"
    shutil.copytree(FIXTURE, target, ignore=shutil.ignore_patterns("out", ".obsidian"))
    return target


@pytest.fixture(name="sources")
def sources_folder(tmp_path: Path) -> Path:
    """Write two sources, a Markdown template and a LaTeX template."""
    for name in ("a", "b"):
        (tmp_path / f"{name}.md").write_text(f"# {name.upper()}\n\nText.\n", encoding="utf-8")
    (tmp_path / "main.md.tpl").write_text("# {{title}}\n\n{{content}}\n", encoding="utf-8")
    (tmp_path / "layout.tex").write_text("{{title}}\n{{content}}\n", encoding="utf-8")
    return tmp_path


def _markdown_spec(**document: object) -> dict:
    """Return a spec of one Markdown document with two parts and a main note."""
    return {
        "output_dir": "out",
        "write": {"markdown": {"assembly": {"template": "main.md.tpl"}}},
        "documents": [
            {"format": "markdown", "parts": [{"file": "a.md"}, {"file": "b.md"}], **document}
        ],
    }


def test_the_main_note_embeds_each_part_by_a_relative_link(fixture: Path) -> None:
    """The main note embeds the parts in order, with escaped paths relative to the note."""
    result = convert_spec(fixture / "spec.yml")
    out = fixture / "out"
    markdown = result.documents[0].outputs["markdown"]
    assert markdown.main_output == out / "report" / "main.md"
    assert markdown.main_output.read_text(encoding="utf-8") == (
        "---\nstatus: draft\n---\n# Embedded report\n\nBy A. Author.\n\n"
        "![](../part-one/intro.md)\n\n![](../estimation.md)\n\n![](closing.md)\n"
    )
    for part in markdown.part_outputs:
        assert part.exists()


def test_the_main_latex_file_of_the_same_document_inputs_its_parts(fixture: Path) -> None:
    """The LaTeX writer of the same document inputs its parts, with its title in braces."""
    result = convert_spec(fixture / "spec.yml")
    latex = result.documents[0].outputs["latex"]
    assert latex.main_output == fixture / "out" / "report" / "main.tex"
    assert latex.main_output.read_text(encoding="utf-8") == (
        "\\documentclass{article}\n\\title{Embedded report}\n\\author{A. Author}\n"
        "\\begin{document}\n\\input{../part-one/intro.tex}\n\\input{../estimation.tex}\n"
        "\\input{closing.tex}\n\\end{document}\n"
    )


def test_a_markdown_document_writes_its_main_note_and_ignores_the_latex_assembly(
    sources: Path,
) -> None:
    """A Markdown document writes main.md only, even when the spec sets a LaTeX assembly."""
    spec = _markdown_spec(title="Report")
    spec["write"]["latex"] = {"assembly": {"template": "layout.tex"}}
    outputs = _run(sources, spec).documents[0].outputs
    assert list(outputs) == ["markdown"]
    main = outputs["markdown"].main_output
    assert main == sources / "out" / "main.md"
    assert main.read_text(encoding="utf-8") == "# Report\n\n![](a.md)\n\n![](b.md)\n"
    assert not (sources / "out" / "main.tex").exists()


def test_each_writer_assembles_only_with_its_own_template(sources: Path) -> None:
    """A document of two writers with one assembly writes one main file."""
    spec = _markdown_spec()
    spec["documents"][0]["format"] = ["latex", "markdown"]
    outputs = _run(sources, spec).documents[0].outputs
    assert outputs["latex"].main_output is None
    assert outputs["markdown"].main_output == sources / "out" / "main.md"


def test_an_absent_title_leaves_its_placeholder_empty(sources: Path) -> None:
    """The Markdown writer writes an absent title, author or date as an empty text."""
    _run(sources, _markdown_spec(main_output="index"))
    text = (sources / "out" / "index.md").read_text(encoding="utf-8")
    assert text == "# \n\n![](a.md)\n\n![](b.md)\n"


def test_a_main_note_may_not_overwrite_its_template(sources: Path) -> None:
    """A main note at the path of its template counts as an overwrite of an input."""
    (sources / "out").mkdir()
    (sources / "out" / "main.md").write_text("{{content}}\n", encoding="utf-8")
    spec = _markdown_spec()
    spec["write"]["markdown"]["assembly"]["template"] = "out/main.md"
    with pytest.raises(OverwriteError, match="main.md"):
        _run(sources, spec)


@pytest.mark.parametrize(
    ("assembly", "message"),
    [
        ({"template": "missing.md"}, "write.markdown.assembly.template not found"),
        ({"template": 3}, "write.markdown.assembly.template must be a string path"),
        ({"template": "main.md.tpl", "template_vars": []}, "template_vars must be a dictionary"),
        (
            {"template": "main.md.tpl", "bibliography": "x"},
            "write.markdown.assembly key.*bibliography",
        ),
    ],
)
def test_invalid_markdown_assemblies_are_rejected(
    sources: Path, assembly: dict, message: str
) -> None:
    """A wrong group write.markdown.assembly stops the run before any file is written."""
    spec = _markdown_spec()
    spec["write"]["markdown"]["assembly"] = assembly
    with pytest.raises(SpecValidationError, match=message):
        _run(sources, spec)
    assert not (sources / "out").exists()


def test_a_part_may_not_set_the_markdown_assembly(sources: Path) -> None:
    """The group write.markdown.assembly belongs to a spec or a document."""
    spec = _markdown_spec()
    spec["documents"][0]["parts"][0]["write"] = {
        "markdown": {"assembly": {"template": "main.md.tpl"}}
    }
    with pytest.raises(SpecValidationError, match="write.markdown.assembly belongs to a spec"):
        _run(sources, spec)


def test_embed_paths_escape_a_space() -> None:
    """A space takes its percent escape, and other characters stay as written."""
    assert embed_path(Path("a b/c-d (1).md")) == "a%20b/c-d%20(1).md"


@pytest.mark.parametrize("char", sorted("#^[]|"))
def test_no_embed_reaches_a_path_with_a_link_breaking_character(char: str) -> None:
    """A path that holds a character of the link syntax of Obsidian has no embed."""
    with pytest.raises(ValueError, match="no link of Obsidian reaches"):
        embed_path(Path(f"a{char}b.md"))


@pytest.mark.parametrize(
    ("output", "shown"), [("notes-#2", "notes-#2.md"), ("sub^dir/a", "sub^dir/a.md")]
)
def test_a_markdown_assembly_rejects_a_part_that_no_embed_reaches(
    sources: Path, output: str, shown: str
) -> None:
    """The spec stops before any file is written, and names the path and its character."""
    spec = _markdown_spec()
    spec["documents"][0]["parts"][0]["output"] = output
    with pytest.raises(SpecValidationError, match=f"Part output '{re.escape(shown)}' holds"):
        _run(sources, spec)
    assert not (sources / "out").exists()


def test_a_part_with_a_number_sign_is_allowed_without_a_markdown_assembly(sources: Path) -> None:
    """Without a main Markdown note, no embed needs the path of the part."""
    spec = _markdown_spec()
    del spec["write"]
    spec["documents"][0]["parts"][0]["output"] = "notes-#2"
    _run(sources, spec)
    assert (sources / "out" / "notes-#2.md").exists()


def test_embeds_are_separated_by_a_blank_line(tmp_path: Path) -> None:
    """Each embed forms its own paragraph."""
    parts = [tmp_path / "a.md", tmp_path / "b.md", tmp_path / "c.md"]
    assert build_embeds(parts, main_output=tmp_path / "main.md") == (
        "![](a.md)\n\n![](b.md)\n\n![](c.md)"
    )
