# Metaplasmos

[![Conda](https://img.shields.io/badge/conda-eresthanaconda--channel-blue)](docs/guide/installation.md)
![Maintenance](https://img.shields.io/maintenance/yes/2026)
[![Last Commit](https://img.shields.io/github/last-commit/esther-poniatowski/metaplasmos)](https://github.com/esther-poniatowski/metaplasmos/commits/main)
[![Python](https://img.shields.io/badge/python-supported-blue)](https://www.python.org/)
[![License: GPL](https://img.shields.io/badge/License-GPL-yellow.svg)](https://opensource.org/licenses/GPL-3.0)

Converts Markdown documents and YAML records into LaTeX and Obsidian Markdown through one document model.

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Quick Start](#quick-start)
- [Documentation](#documentation)
- [Contributing](#contributing)
- [Acknowledgments](#acknowledgments)
- [License](#license)

## Overview

Metaplasmos reads Markdown notes and YAML records into one document model, then writes that model as LaTeX or as Obsidian Markdown. Each YAML record first becomes Markdown through the template assigned to its contract by the settings.

### Motivation

Markdown is commonly used to draft and organize content for its simplicity, while LaTeX remains the standard for precise typesetting. Complex document structures, hierarchical ordering, and custom styles are not supported by existing converters, so the final output must be adjusted by hand.

### Advantages

- **Content–typesetting separation** — the content is written in Markdown, whereas formatting and compiling are handled by LaTeX templates.
- **Declarative builds** — the document structure and the conversion rules are defined in an external YAML spec, so no manual editing is needed.
- **Scalable to large projects** — partial builds, hierarchical ordering, and incremental additions of parts are supported natively.
- **Customizable formatting** — extended Markdown syntax converts to LaTeX with fine control over rendering behavior.

---

## Features

- [x] **Modular document structure**: Generate standalone `.tex` files from individual or aggregated Markdown notes, producing composable fragments that integrate into a `main.tex` master file.
- [x] **Declarative configurations**: Define document structure, input/output paths, and conversion parameters in a static YAML spec.
- [x] **Precise hierarchy mapping**: Map Markdown headings (`#`, `##`, ...) to LaTeX sections (`\section{}`, `\subsection{}`, ...) with flexible anchoring logic.
- [x] **Formatting transforms**: Convert emphasis, code blocks, inline markers (`==TODO==`), horizontal rules, lists, tables, math expressions, and citations.
- [x] **Link and media resolution**: Translate internal links to `\ref{}`, external links to `\href{}{}` or `\url{}`, and HTML image tags to `\includegraphics{}`.
- [x] **Customizable admonitions**: Translate Markdown callouts (`> [!NOTE]`, `> [!WARNING]`, ...) into configurable LaTeX environments.
- [x] **Selective exclusions**: Omit specific content (e.g., YAML front matter) from the conversion output.
- [x] **Batch or partial builds**: Process full documents or selected subsets of notes.
- [x] **Template assembly**: Generate a `main.tex` with `\input{...}` statements, or a main Markdown note with embeds, from a template with configurable placeholders.
- [x] **Custom AST transforms**: Register and apply user-defined transforms via a plugin registry.
- [x] **YAML records**: Convert a `.yml` or `.yaml` file through the Jinja2 template mapped to its `_schema` contract by the settings.
- [x] **Obsidian Markdown output**: Write the document model as Obsidian Markdown, with each link in the syntax of its source.

---

## Quick Start

<!-- example: quick-start -->
Convert a single Markdown file:

```markdown file notes.md
# Notes

Some **bold** text.
```

```sh command
metaplasmos convert-file notes.md --output notes.tex
```

After the command, the file `notes.tex` holds:

```tex output notes.tex
\section{Notes}

Some \textbf{bold} text.
```

Convert the documents of a YAML spec, each assembled from parts:

```yaml file spec.yml
documents:
  - parts:
      - file: notes.md
```

```sh command
metaplasmos convert --spec spec.yml
```
<!-- /example -->

---

## Documentation

| Guide | Content |
| ----- | ------- |
| [Installation](docs/guide/installation.md) | Prerequisites, pip/conda/source setup |
| [Usage](docs/guide/usage.md) | Workflows, spec files, template assembly |
| [Usage Examples](docs/guide/usage-examples.md) | Input and output of the converted constructs |
| [CLI Reference](docs/guide/cli-reference.md) | Full command registry and options |
| [Configuration](docs/guide/configuration.md) | Conversion rules, callouts, labels, citations |
| [Architecture](docs/internals/architecture.md) | Module organization and data flow |
| [Development](docs/guide/development.md) | Developer notes, integration tests |
| [Release Checklist](docs/guide/release-checklist.md) | Pre-release verification steps |

Full API documentation and rendered guides are also available at [esther-poniatowski.github.io/metaplasmos](https://esther-poniatowski.github.io/metaplasmos/).

---

## Contributing

Contribution guidelines are described in [CONTRIBUTING.md](CONTRIBUTING.md).

---

## Acknowledgments

### Authors

**Author**: @esther-poniatowski

For academic use, citations in various formats can be generated with the GitHub feature "Cite this repository". The [citation metadata](CITATION.cff) file is also available.

### Third-Party Dependencies

- **[PyYAML](https://pyyaml.org/)** — YAML configuration parsing.
- **[attrs](https://www.attrs.org/)** — Lightweight data classes and validation helpers.
- **[Typer](https://typer.tiangolo.com/)** — CLI framework.
- **[Rich](https://rich.readthedocs.io/)** — Terminal formatting for CLI output.
- **[Merismos](https://github.com/esther-poniatowski/merismos)** — Regions of the Markdown source, under the contract `merismos:span-kinds@1`.
- **[Jinja2](https://jinja.palletsprojects.com/)** — Templates that turn YAML records into Markdown.

---

## License

This project is licensed under the terms of the [GNU General Public License v3.0](LICENSE).
