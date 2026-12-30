"""Tests of the writers of a document: the key ``format`` and the title file of each writer."""

from __future__ import annotations

from pathlib import Path
import shutil

import pytest
import yaml

from metaplasmos.api import convert_spec
from metaplasmos.config.exceptions import SpecValidationError
from metaplasmos.conversion import (
    ConversionConfig,
    HeadingSelection,
    MarkdownToLaTeXConverter,
    OverwriteError,
)

FIXTURE = Path(__file__).parent.parent / "fixtures" / "formats"
DROP = {"read": {"headings": {"drop_first_heading": True}}}
TITLE_FORMS = {
    "latex": {"title_file": {"template": "\\title{{{title}}}\n"}},
    "markdown": {"title_file": {"template": "title: {title}\n"}},
}


def _run(tmp_path: Path, spec: dict):
    """Write a spec in the folder of the sources and convert it."""
    path = tmp_path / "metaplasmos.yml"
    path.write_text(yaml.safe_dump(spec, sort_keys=False), encoding="utf-8")
    return convert_spec(path)


@pytest.fixture
def fixture(tmp_path: Path) -> Path:
    """Copy the public fixture of two writers, so that its outputs land in a temporary folder."""
    target = tmp_path / "formats"
    shutil.copytree(FIXTURE, target)
    return target


@pytest.fixture
def sources(tmp_path: Path) -> Path:
    """Write one source and one assembly template."""
    (tmp_path / "a.md").write_text("# A *title*\n\nText.\n", encoding="utf-8")
    (tmp_path / "layout.tex").write_text("{{content}}\n", encoding="utf-8")
    return tmp_path


def test_one_spec_writes_latex_and_markdown(fixture: Path) -> None:
    """Each writer of the format writes every part, and each output matches one conversion."""
    result = convert_spec(fixture / "spec.yml")
    out = fixture / "out"
    (document,) = result.documents
    assert list(document.outputs) == ["latex", "markdown"]
    latex, markdown = document.outputs["latex"], document.outputs["markdown"]
    assert latex.part_outputs == [out / "intro.tex", out / "estimation.tex"]
    assert markdown.part_outputs == [out / "intro.md", out / "estimation.md"]
    assert latex.auxiliary_outputs == [out / "intro-title.tex"]
    assert markdown.auxiliary_outputs == [out / "intro-title.md"]
    assert latex.main_output is None and markdown.main_output is None

    converter = MarkdownToLaTeXConverter(config=ConversionConfig.from_dict(DROP))
    intro = (fixture / "notes" / "intro.md").read_text(encoding="utf-8")
    methods = (fixture / "notes" / "methods.md").read_text(encoding="utf-8")
    selection = HeadingSelection(("Methods", "Estimation"))
    for writer, suffix in (("latex", ".tex"), ("markdown", ".md")):
        expected_intro = converter.convert_string(intro, to=writer)
        expected_methods = converter.convert_string(methods, to=writer, selection=selection)
        assert (out / f"intro{suffix}").read_text(encoding="utf-8") == expected_intro
        assert (out / f"estimation{suffix}").read_text(encoding="utf-8") == expected_methods


def test_each_writer_writes_the_first_heading_into_its_title_file(fixture: Path) -> None:
    """The title file of each writer holds the first heading written by that writer."""
    convert_spec(fixture / "spec.yml")
    out = fixture / "out"
    latex_title = (out / "intro-title.tex").read_text(encoding="utf-8")
    assert latex_title == "\\title{The \\textit{first} note}\n"
    assert (out / "intro-title.md").read_text(encoding="utf-8") == "title: The *first* note\n"


def test_the_markdown_writer_writes_back_the_dropped_heading(fixture: Path) -> None:
    """The setting drop_first_heading leaves the LaTeX without the heading, not the Markdown."""
    convert_spec(fixture / "spec.yml")
    out = fixture / "out"
    assert "The \\textit{first} note" not in (out / "intro.tex").read_text(encoding="utf-8")
    assert (out / "intro.md").read_text(encoding="utf-8").startswith("# The *first* note")
    assert (out / "estimation.md").read_text(encoding="utf-8").startswith("# Estimation")


def test_a_document_without_format_writes_latex_only(sources: Path) -> None:
    """The default format is the LaTeX writer."""
    result = _run(sources, {"output_dir": "out", "documents": [{"parts": [{"file": "a.md"}]}]})
    assert list(result.documents[0].outputs) == ["latex"]
    assert (sources / "out" / "a.tex").exists()
    assert not (sources / "out" / "a.md").exists()


def test_a_writer_outside_the_format_ignores_its_forms(sources: Path) -> None:
    """A Markdown document leaves out the LaTeX assembly and title template of the spec."""
    spec = {
        "output_dir": "out",
        "write": {
            "latex": {"assembly": {"template": "layout.tex"}, **TITLE_FORMS["latex"]},
            "markdown": TITLE_FORMS["markdown"],
        },
        "documents": [
            {"format": "markdown", "parts": [{"file": "a.md", "title_output": "a-title"}]},
        ],
    }
    result = _run(sources, spec)
    outputs = result.documents[0].outputs
    assert list(outputs) == ["markdown"]
    assert outputs["markdown"].main_output is None
    assert outputs["markdown"].auxiliary_outputs == [sources / "out" / "a-title.md"]
    assert sorted(path.name for path in (sources / "out").iterdir()) == ["a-title.md", "a.md"]


def test_a_writer_without_a_title_template_writes_no_title_file(sources: Path) -> None:
    """Only the writers whose title template is set write the title file of a part."""
    spec = {
        "output_dir": "out",
        "write": {"latex": TITLE_FORMS["latex"]},
        "documents": [
            {
                "format": ["latex", "markdown"],
                "parts": [{"file": "a.md", "title_output": "a-title"}],
            }
        ],
    }
    outputs = _run(sources, spec).documents[0].outputs
    assert outputs["latex"].auxiliary_outputs == [sources / "out" / "a-title.tex"]
    assert outputs["markdown"].auxiliary_outputs == []


def test_a_part_overrides_the_markdown_title_template(sources: Path) -> None:
    """The group write.markdown.title_file of a part overrides that of its document."""
    spec = {
        "output_dir": "out",
        "write": {"markdown": TITLE_FORMS["markdown"]},
        "documents": [
            {
                "format": "markdown",
                "parts": [
                    {
                        "file": "a.md",
                        "title_output": "a-title",
                        "write": {"markdown": {"title_file": {"template": "## {title}\n"}}},
                    }
                ],
            }
        ],
    }
    _run(sources, spec)
    assert (sources / "out" / "a-title.md").read_text(encoding="utf-8") == "## A *title*\n"


def test_a_markdown_output_may_not_overwrite_its_source(sources: Path) -> None:
    """A Markdown part without output, in the folder of its source, would replace the source."""
    spec = {"output_dir": ".", "documents": [{"format": "markdown", "parts": [{"file": "a.md"}]}]}
    with pytest.raises(OverwriteError, match="a.md"):
        _run(sources, spec)
    assert (sources / "a.md").read_text(encoding="utf-8") == "# A *title*\n\nText.\n"


@pytest.mark.parametrize(
    ("document", "message"),
    [
        ({"format": [], "parts": []}, "non-empty list"),
        ({"format": 3, "parts": []}, "non-empty list"),
        ({"format": "pdf", "parts": []}, "Unknown document format.*pdf"),
        ({"format": ["latex", "latex"], "parts": []}, "names a writer twice"),
        (
            {"format": "markdown", "parts": [{"file": "a.md", "title_output": "t"}]},
            "requires the template of write.markdown.title_file",
        ),
        (
            {"format": "markdown", "main_output": "m", "parts": [{"file": "a.md"}]},
            "requires the assembly template",
        ),
        (
            {
                "parts": [
                    {
                        "file": "a.md",
                        "title_output": "t",
                        "write": {"markdown": {"title_file": {"template": "no placeholder"}}},
                    }
                ],
                "format": "markdown",
            },
            r"write.markdown.title_file.template must contain the \{title\} placeholder",
        ),
        (
            {"parts": [{"file": "a.md", "write": {"markdown": {"title_file": {"form": 1}}}}]},
            "Unknown part write.markdown.title_file key",
        ),
    ],
)
def test_invalid_formats_are_rejected(sources: Path, document: dict, message: str) -> None:
    """A wrong format, or a title file or main file without the form of a writer, stops the run."""
    spec = {
        "output_dir": "out",
        "write": {"latex": {"assembly": {"template": "layout.tex"}, **TITLE_FORMS["latex"]}},
        "documents": [document],
    }
    with pytest.raises(SpecValidationError, match=message):
        _run(sources, spec)


def test_convert_result_writes_the_body_and_heading_with_one_writer() -> None:
    """The engine writes the body and the first heading of a source with the writer named."""
    converter = MarkdownToLaTeXConverter()
    source = "# A *title*\n\nText.\n"
    markdown = converter.convert_result(source, to="markdown")
    latex = converter.convert_result(source)
    assert markdown.first_heading == "A *title*"
    assert markdown.text == converter.convert_markdown(source)
    assert latex.first_heading == "A \\textit{title}"
    assert latex.text == converter.convert_string(source)
