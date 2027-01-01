# Usage Examples

This document provides practical examples for all major features.

## 1. Quick Start (Single File)

[Single-File Conversion](usage.md#single-file-conversion) shows the commands that convert one file, and [Python API](usage.md#python-api) shows the function `convert_string`.

## 2. Spec-Based Conversion (Multiple Files)

[Spec-Based Conversion](usage.md#spec-based-conversion) shows a spec of two notes.

## 3. Template Assembly (main.tex)

<!-- example: template-assembly -->
Template file (`templates/main.tex`):

```tex file templates/main.tex
\documentclass{article}
\usepackage{hyperref}
\begin{document}
{{content}}
\end{document}
```

Spec file:

```yaml spec
output_dir: ./tex
write:
  latex:
    assembly:
      template: ./templates/main.tex
documents:
  - main_output: main
    parts:
      - file: notes/intro.md
```

Source file (`notes/intro.md`):

```markdown file notes/intro.md
# Introduction

The first note.
```

Result, the file `tex/main.tex`, with the statement `\input{notes/intro.tex}`:

```tex output tex/main.tex
\documentclass{article}
\usepackage{hyperref}
\begin{document}
\input{notes/intro.tex}
\end{document}
```
<!-- /example -->

## 4. Template Variables

<!-- example: template-variables -->
Template:

```tex file templates/main.tex
\title{{title}}
\author{{author}}
\date{{date}}
\begin{document}
\maketitle
{{bibliography}}
{{content}}
\end{document}
```

Spec:

```yaml spec
output_dir: ./tex

write:
  latex:
    assembly:
      template: ./templates/main.tex
      bibliography: "\\bibliography{refs}"

documents:
  - title: My Document
    author: Me
    date: "2026-02-03"
    parts:
      - file: notes/intro.md
```
<!-- /example -->

## 5. Reader and Writer Settings (Global + Per Part)

The settings of a document and of a part override those of the spec, as [Overrides by Document and Part](usage.md#overrides-by-document-and-part) shows.

## 6. Callouts + Fonts

<!-- example: callouts-and-fonts -->
Spec:

```yaml spec
write:
  latex:
    assembly:
      document_font: "\\renewcommand{\\familydefault}{\\sfdefault}"
      callout_title_font: "\\sffamily\\bfseries"
      callout_body_font: "\\sffamily"
    callouts:
      environment_map:
        note: notebox
        warning: warningbox
```

Ensure `metaplasmos-callouts.sty` and its `icons/` folder are available to LaTeX at compile time (e.g., in the same directory as `main.tex` or on the LaTeX path).
<!-- /example -->

## 7. Headings & Labels

[`write.latex.labels`](configuration.md#writelatexlabels) shows the label of a heading with its result. The same example converts a link to that heading into a reference.

## 8. Internal Links

<!-- example: internal-links -->
```markdown input
See [Introduction](#introduction).
```

Produces:

```tex output
See \ref{introduction}.
```
<!-- /example -->

## 9. External Links

<!-- example: external-links -->
```markdown input
Read [the docs](https://example.com).
<https://example.com>
```

Produces:

```tex output
Read \href{https://example.com}{the docs}.
\url{https://example.com}
```
<!-- /example -->

## 10. Citations (With Locators)

<!-- example: citations -->
```markdown input
See [@doe2020].
See [@doe2020, p. 12; @smith2021].
```

Produces:

```tex output
See \cite{doe2020}.
See \cite[p. 12]{doe2020} \cite{smith2021}.
```
<!-- /example -->

The default templates of [`write.latex.citations`](configuration.md#writelatexcitations) write these commands.

## 11. Footnotes

<!-- example: footnotes -->
```markdown input
Text with footnote.[^1]

[^1]: Footnote text.
```

Produces:

```tex output
Text with footnote.\footnote{Footnote text.}
```
<!-- /example -->

## 12. Wiki Links (Obsidian)

<!-- example: wiki-links -->
```markdown input
See [[My Note]] and [[My Note|alias]].
```

Produces:

```tex output
See \ref{my-note} and \ref{my-note}.
```
<!-- /example -->

## 13. Math Blocks

<!-- example: math-blocks -->
```markdown input
$$
E = mc^2
$$
```

With config:

```yaml settings
write:
  latex:
    math:
      block_style: brackets
```

Produces:

```tex output
\[E = mc^2\]
```
<!-- /example -->

## 14. Inline Math & Marked Spans

<!-- example: inline-math -->
Inline math is preserved and not altered by inline formatting:

```markdown input
Inline math $a_b + c$ stays as-is.
```

Produces:

```tex output
Inline math $a_b + c$ stays as-is.
```
<!-- /example -->

<!-- example: marked-spans -->
Marked spans are declared by name in the reader settings, and each name receives a template in the writer settings (by default, `==...==` is declared as `highlight`):

```yaml settings
read:
  inline:
    marked_spans:
      highlight: "=="
write:
  latex:
    inline:
      marked_spans:
        highlight: "\\textbf{{{text}}}"
```

Markdown:

```markdown input
This is ==important==.
```

Produces:

```tex output
This is \textbf{important}.
```
<!-- /example -->

## 15. Horizontal Rules

<!-- example: horizontal-rules -->
```markdown input
---
```

Produces:

```tex output
\hrule
```
<!-- /example -->

The command `\hrule` is the default template of [`write.latex.horizontal_rule`](configuration.md#writelatexhorizontal_rule).

## 16. Images

<!-- example: images -->
```markdown input
<img src="figs/diagram.svg" width="300">
```

Produces:

```tex output
\begin{center}
\includegraphics[width=300\htmlpx]{../figures-pdfs/figs/diagram.pdf}
\end{center}
```
<!-- /example -->

## 17. Tables with Colspan/Rowspan

<!-- example: tables -->
```markdown input
| A | B | C |
|---|---|---|
| Span{col=2} | | X |
```

Produces:

```tex output
\begin{tabular}{lll}
\hline
A & B & C \\
\hline
\multicolumn{2}{c}{Span} & X \\
\hline
\end{tabular}
```
<!-- /example -->

## 18. Transforms (Plugin Hook)

[Custom AST Transforms](usage.md#custom-ast-transforms) shows the code of a transform.

## 19. Image Validation Warnings

<!-- example: image-validation -->
With the settings below, an image absent from the folder `base_dir` raises a warning at conversion time:

```yaml settings
write:
  latex:
    images:
      validate_paths: true
      base_dir: .
```

```markdown input
<img src="figs/missing.svg" width="300">
```

```text warning UserWarning
figs/missing
```
<!-- /example -->

## 20. Spec Validation Errors

<!-- example: spec-validation -->
When a required field is missing, Metaplasmos raises a `SpecValidationError` that names the field. In the spec below, the part lacks its field `file`:

```yaml spec
documents:
  - parts:
      - output: intro
```

```text error SpecValidationError
file
```
<!-- /example -->
