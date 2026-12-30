"""Assembly of the main LaTeX file of a document: the group ``write.latex.assembly``.

The main file inputs the part files of the document with ``\\input``, in the order of the
parts, inside a template whose ``{{key}}`` placeholders the renderer of
:mod:`metaplasmos.pipeline.templates` fills.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import os
from pathlib import Path
from typing import Mapping, Sequence

from metaplasmos.pipeline.templates import (
    DocumentMetadata,
    TemplateContext,
    load_template,
    render_template,
)

DEFAULT_DOCUMENT_FONT: str = r"\renewcommand{\familydefault}{\sfdefault}"
DEFAULT_CALLOUT_TITLE_FONT: str = r"\sffamily\bfseries"
DEFAULT_CALLOUT_BODY_FONT: str = r"\sffamily"


def build_inputs(part_outputs: Sequence[Path], *, main_output: Path) -> str:
    """Return one ``\\input{...}`` line per part file, with its path relative to the main file.

    Examples
    --------
    >>> parts = [Path("out/a.tex"), Path("out/sub/b.tex")]
    >>> print(build_inputs(parts, main_output=Path("out/main.tex")))
    \\input{a.tex}
    \\input{sub/b.tex}
    """
    lines = []
    base_dir = main_output.parent
    for part in part_outputs:
        relative = os.path.relpath(Path(part).resolve(), base_dir.resolve())
        lines.append(f"\\input{{{Path(relative).as_posix()}}}")
    return "\n".join(lines)


@dataclass(frozen=True)
class LaTeXAssembly:
    """Form of the main LaTeX file of a document.

    Parameters
    ----------
    template : Path
        LaTeX template that contains the placeholder ``{{content}}``.
    template_vars : Mapping[str, str]
        Further placeholders of the template, by name.
    bibliography : str
        Text of the placeholder ``{{bibliography}}``.
    document_font : str
        Command of the placeholder ``{{document_font}}``.
    callout_title_font : str
        Font command of the titles of callouts, in the placeholder ``{{callout_title_font}}``.
    callout_body_font : str
        Font command of the bodies of callouts, in the placeholder ``{{callout_body_font}}``.
    """

    template: Path
    template_vars: Mapping[str, str] = field(default_factory=dict)
    bibliography: str = ""
    document_font: str = DEFAULT_DOCUMENT_FONT
    callout_title_font: str = DEFAULT_CALLOUT_TITLE_FONT
    callout_body_font: str = DEFAULT_CALLOUT_BODY_FONT

    def values(self, metadata: DocumentMetadata) -> dict[str, str]:
        """Return the value of each placeholder other than ``{{content}}``.

        The title, the author and the date are wrapped in braces, as the arguments of
        ``\\title``, ``\\author`` and ``\\date`` require; an absent value gives an empty text.
        """
        values = {
            "document_font": self.document_font,
            "title": f"{{{metadata.title}}}" if metadata.title else "",
            "author": f"{{{metadata.author}}}" if metadata.author else "",
            "date": f"{{{metadata.date}}}" if metadata.date else "",
            "bibliography": self.bibliography,
            "callout_title_font": (
                f"\\renewcommand{{\\metaplasmoscallouttitlefont}}{{{self.callout_title_font}}}"
            ),
            "callout_body_font": (
                f"\\renewcommand{{\\metaplasmoscalloutbodyfont}}{{{self.callout_body_font}}}"
            ),
        }
        values.update(self.template_vars)
        return values

    def render(
        self, part_outputs: Sequence[Path], main_output: Path, metadata: DocumentMetadata
    ) -> str:
        """Render the main file that inputs the part files, without writing it."""
        content = build_inputs(part_outputs, main_output=main_output)
        context = TemplateContext(content=content, values=self.values(metadata))
        return render_template(load_template(self.template), context)
