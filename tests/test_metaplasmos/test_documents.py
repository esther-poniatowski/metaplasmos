"""Tests of the documents of a spec: their parts, paths, forms, main files and checks."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from metaplasmos.api import convert_spec
from metaplasmos.config.exceptions import SpecValidationError
from metaplasmos.conversion import ConversionError


def _run(tmp_path: Path, spec: dict):
    """Write a spec in the folder of the sources and convert it."""
    path = tmp_path / "metaplasmos.yml"
    path.write_text(yaml.safe_dump(spec, sort_keys=False), encoding="utf-8")
    return convert_spec(path)


@pytest.fixture
def sources(tmp_path: Path) -> Path:
    """Write three sources and an assembly template."""
    for name in ("a", "b", "c"):
        (tmp_path / f"{name}.md").write_text(f"# {name.upper()}\n\nText.\n", encoding="utf-8")
    (tmp_path / "layout.tex").write_text("{{title}}\n{{content}}\n", encoding="utf-8")
    return tmp_path


def test_each_document_writes_its_parts_and_main_file(sources: Path) -> None:
    """Two documents share the spec settings and write their own outputs and main files."""
    result = _run(
        sources,
        {
            "output_dir": "out",
            "write": {"latex": {"assembly": {"template": "layout.tex"}}},
            "documents": [
                {"title": "First", "parts": [{"file": "a.md"}, {"file": "b.md"}]},
                {
                    "output_dir": "other",
                    "title": "Second",
                    "main_output": "second",
                    "parts": [{"file": "c.md"}],
                },
            ],
        },
    )
    first, second = (document.outputs["latex"] for document in result.documents)
    assert first.part_outputs == [sources / "out" / "a.tex", sources / "out" / "b.tex"]
    assert first.main_output == sources / "out" / "main.tex"
    assert second.part_outputs == [sources / "other" / "c.tex"]
    assert second.main_output == sources / "other" / "second.tex"
    assert (sources / "out" / "main.tex").read_text(encoding="utf-8") == (
        "{First}\n\\input{a.tex}\n\\input{b.tex}\n"
    )
    assert (sources / "other" / "second.tex").read_text(encoding="utf-8") == (
        "{Second}\n\\input{c.tex}\n"
    )


def test_a_document_without_template_writes_no_main_file(sources: Path) -> None:
    """A main file is written only when the assembly of the document sets a template."""
    result = _run(sources, {"output_dir": "out", "documents": [{"parts": [{"file": "a.md"}]}]})
    assert result.documents[0].outputs["latex"].main_output is None
    assert not (sources / "out" / "main.tex").exists()


def test_an_output_keeps_another_suffix_before_the_writer_suffix(sources: Path) -> None:
    """The writer appends its suffix after a suffix that the output path keeps."""
    result = _run(
        sources,
        {"output_dir": "out", "documents": [{"parts": [{"file": "a.md", "output": "a.part"}]}]},
    )
    assert result.documents[0].outputs["latex"].part_outputs == [sources / "out" / "a.part.tex"]


def test_title_templates_override_from_spec_to_part(sources: Path) -> None:
    """A part takes its title template from itself, else its document, else the spec."""
    _run(
        sources,
        {
            "output_dir": "out",
            "write": {"latex": {"title_file": {"template": "spec:{title}"}}},
            "documents": [
                {"parts": [{"file": "a.md", "title_output": "ta"}]},
                {
                    "write": {"latex": {"title_file": {"template": "document:{title}"}}},
                    "parts": [
                        {"file": "b.md", "title_output": "tb"},
                        {
                            "file": "c.md",
                            "title_output": "tc",
                            "write": {"latex": {"title_file": {"template": "part:{title}"}}},
                        },
                    ],
                },
            ],
        },
    )
    out = sources / "out"
    assert (out / "ta.tex").read_text(encoding="utf-8") == "spec:A"
    assert (out / "tb.tex").read_text(encoding="utf-8") == "document:B"
    assert (out / "tc.tex").read_text(encoding="utf-8") == "part:C"


def test_a_title_template_without_title_output_writes_no_title_file(sources: Path) -> None:
    """A spec-level title template serves only the parts that name a title output."""
    result = _run(
        sources,
        {
            "output_dir": "out",
            "write": {"latex": {"title_file": {"template": "{title}"}}},
            "documents": [{"parts": [{"file": "a.md"}]}],
        },
    )
    assert result.documents[0].outputs["latex"].auxiliary_outputs == []


def test_assembly_of_a_document_overrides_the_spec_key_by_key(sources: Path) -> None:
    """The assembly of a document replaces only the keys that it sets."""
    (sources / "plain.tex").write_text("{{content}}{{note}}", encoding="utf-8")
    _run(
        sources,
        {
            "output_dir": "out",
            "write": {
                "latex": {"assembly": {"template": "layout.tex", "template_vars": {"note": "!"}}}
            },
            "documents": [
                {
                    "write": {"latex": {"assembly": {"template": "plain.tex"}}},
                    "parts": [{"file": "a.md"}],
                }
            ],
        },
    )
    assert (sources / "out" / "main.tex").read_text(encoding="utf-8") == "\\input{a.tex}!"


def test_one_check_covers_the_outputs_of_every_document(sources: Path) -> None:
    """Two documents that write one path stop the run before any file is written."""
    with pytest.raises(ConversionError, match="duplicate output path"):
        _run(
            sources,
            {
                "output_dir": "out",
                "documents": [
                    {"parts": [{"file": "a.md", "output": "same"}]},
                    {"parts": [{"file": "b.md", "output": "same"}]},
                ],
            },
        )
    assert not (sources / "out").exists()


@pytest.mark.parametrize(
    ("document", "message"),
    [
        ({"parts": [{"file": "a.md", "output": "a.tex"}]}, "without the suffix '.tex'"),
        ({"parts": [{"file": "a.md", "title_output": "t.md"}]}, "without the suffix '.md'"),
        ({"parts": [{"file": "a.md", "title_output": "t"}]}, "requires the template"),
        ({"main_output": "m", "parts": [{"file": "a.md"}]}, "requires the assembly template"),
        ({"main_output": "m.tex", "parts": []}, "without the suffix"),
        ({"parts": [{"file": "a.md", "title": {}}]}, "Unknown part key"),
        ({"sections": []}, "Unknown document key"),
        ({"title": "T"}, "requires a list 'parts'"),
    ],
)
def test_invalid_documents_are_rejected(sources: Path, document: dict, message: str) -> None:
    """A path with a writer suffix, a path without its template, and an unknown key stop the run."""
    with pytest.raises(SpecValidationError, match=message):
        _run(sources, {"output_dir": "out", "documents": [document]})
