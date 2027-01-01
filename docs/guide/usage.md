# Usage

Markdown notes and YAML records can be converted into LaTeX or Obsidian Markdown in two modes: single-file conversion and spec-based builds of documents. Both modes are available through the CLI and through the Python API. [Custom transforms](#custom-ast-transforms) are available through the Python API only.

For the full list of commands and options, see [CLI Reference](cli-reference.md). For conversion rules and formatting options, see [Configuration](configuration.md).

## Single-File Conversion

<!-- example: single-file -->
The commands of this section read the file `notes.md` and the settings file `settings.yaml`:

```markdown file notes.md
# Notes

Some **bold** text.
```

```yaml file settings.yaml
read:
  headings:
    drop_first_heading: true
```

Convert one Markdown file to LaTeX (output to stdout by default):

```sh command
metaplasmos convert-file notes.md
```

Write the result to a file:

```sh command
metaplasmos convert-file notes.md --output notes.tex
```

Pass a YAML settings file and set the anchor level:

```sh command
metaplasmos convert-file notes.md --config settings.yaml --anchor 2
```
<!-- /example -->

## Spec-Based Conversion

The documents of a build are listed in a YAML spec. Each document is made of parts. The source of each part, a Markdown file or a YAML record, is converted into one file per writer of the document:

<!-- example: spec -->
```yaml file spec.yml
output_dir: ./tex
read:
  headings:
    anchor_level: 1
documents:
  - parts:
      - file: notes/intro.md
      - file: notes/methods.md
```

With the two notes below, the command writes the files `tex/notes/intro.tex` and `tex/notes/methods.tex`:

```markdown file notes/intro.md
# Introduction

The first note.
```

```markdown file notes/methods.md
# Methods

The second note.
```

```sh command
metaplasmos convert --spec spec.yml
```

```tex output tex/notes/methods.tex
\section{Methods}

The second note.
```
<!-- /example -->

The paths written in a spec are relative to the folder of the spec, not to the current folder. An output path must not end in `.tex` or `.md`, because the suffix is appended by each writer: `.tex` by the LaTeX writer and `.md` by the Markdown writer. When an output path ends in one of these two suffixes, the run stops with an error. Any other suffix, as in `intro.part`, is kept before that of the writer.

> [!IMPORTANT]
> **Migration from the list chapters**
> A spec with the key `chapters`, or with `title`, `author` or `date` at its top level, stops with an error. Such a spec, when it has no list `documents`, can be rewritten into a spec with one document by the script `scripts/migrate_spec.py`. The same files are written from the migrated spec.

### Spec-Level Keys

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `output_dir` | `str` | `"./tex"` | Output folder of every document without its own. |
| `documents` | `list` | `[]` | Documents of the spec, with the [document keys](#document-entry-keys). |
| `language` | `str` | none | Language tag of the fixed text of record templates, as described in [Wording slots](configuration.md#wording-slots). |
| `read` | `map` | `{}` | Reader settings of every part, as listed in the [configuration guide](configuration.md). |
| `write` | `map` | `{}` | Writer settings of every part under `write.latex` and `write.markdown`. The form of the title files of a writer is set in the group `write.<writer>.title_file`, and the form of the main LaTeX files in the group `write.latex.assembly`. |

### Document Entry Keys

The keys below are accepted in each entry of `documents`, and only `parts` is required.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `output_dir` | `str` | the `output_dir` of the spec | Output folder of the parts, title files and main file of the document. |
| `format` | `str \| list` | `latex` | Writers of the document, `latex` or `markdown`, alone or in a list, as described in [Writers of a Document](#writers-of-a-document). |
| `title` | `str` | none | Document title, available in the main template as `{{title}}`. |
| `author` | `str` | none | Document author, available in the main template as `{{author}}`. |
| `date` | `str` | none | Document date, available in the main template as `{{date}}`. |
| `main_output` | `str` | `main` when an assembly sets a template | Path of the main file of each writer that assembles one, relative to the `output_dir` of the document. The key requires a writer of the `format` whose group `write.<writer>.assembly` sets a template. |
| `read` | `map` | `{}` | Reader settings of the parts of this document. These settings override the spec-level `read` block key by key. |
| `write` | `map` | `{}` | Writer settings and forms of this document. These settings override the spec-level `write` block key by key. |
| `language` | `str` | the `language` of the spec | Language tag of the fixed text of record templates for this document. |
| `parts` | `list` | required | Parts of the document, in order, with the [part keys](#part-entry-keys). |

A source may appear in several documents. The settings shared by the documents can be placed in the spec-level blocks, so that each shared setting is written once.

### Part Entry Keys

The keys below are accepted in each entry of `parts`, and only `file` is required:

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `file` | `str` | required | Path of the source: a Markdown file, or a YAML record rendered according to the group [`read.records`](configuration.md#readrecords). |
| `output` | `str` | the path of `file` without its suffix | Output path, relative to the `output_dir` of the document. Without `output`, a relative source keeps its folders, and an absolute source keeps only its file name. |
| `title_output` | `str` | none | Path of a title file that holds the first heading of the part. This file is written by each writer of the `format` with a template in `write.<writer>.title_file`, and at least one such writer is required. |
| `select` | `map` | none | Heading kept in the part with its subtree, given by a `heading` path and a `level`, as described in [Selection of a Part](#selection-of-a-part). |
| `language` | `str` | the `language` of the document | Language tag of the fixed text of record templates for this part. |
| `read` | `map` | `{}` | Reader settings of this part. These settings override those of its document key by key. |
| `write` | `map` | `{}` | Writer settings of this part, with its title templates under `write.<writer>.title_file`. These settings override those of its document key by key. |

<!-- example: part-keys -->
```yaml spec
write:
  latex:
    title_file:
      template: "\\title{{{title}}}\n"
documents:
  - parts:
      - file: notes/intro.md
        output: intro
        title_output: intro-title
        read:
          headings:
            anchor_level: 2
        write:
          latex:
            callouts:
              environment_map:
                note: notebox
```
<!-- /example -->

A title file is an auxiliary output: template assembly inserts only part outputs into the main file. A title template set at the spec or at a document is used for each part with a `title_output`.

### Writers of a Document

The writers of a document are named in its key `format`, and every part of the document is written by each of them. Without `format`, a document is written by the LaTeX writer alone.

<!-- example: writers -->
```yaml spec
write:
  latex:
    title_file:
      template: "\\title{{{title}}}\n"
  markdown:
    title_file:
      template: "title: {title}\n"
documents:
  - format: [latex, markdown]
    parts:
      - file: notes/intro.md
        output: intro
        title_output: intro-title
```

For this document, each writer writes a part and a title file. The LaTeX writer writes `intro.tex` and `intro-title.tex`, and the Markdown writer writes `intro.md` and `intro-title.md`. Each title file holds the first heading of the part, as its own writer writes it. For example, the heading `The *first* note` gives `\title{The \textit{first} note}` and `title: The *first* note`:

```markdown file notes/intro.md
# The *first* note

The text of the note.
```

```tex output tex/intro-title.tex
\title{The \textit{first} note}
```

```markdown output tex/intro-title.md
title: The *first* note
```
<!-- /example -->

- The forms of a writer outside the `format` are ignored. Therefore, no main LaTeX file is written for a Markdown document, even when the group `write.latex.assembly` is set in the spec.
- A title file is written by a writer of the `format` only when the title template of this writer is set.
- When the first heading is dropped by the setting `read.headings.drop_first_heading`, it is written back by the Markdown writer, so the setting changes the LaTeX output only.
- A Markdown output at the path of its source counts as an overwrite of an input. For example, a Markdown part without `output`, in the folder of its source, takes the path of its source, and the run stops unless `--force` is set.

Every part of every document is converted, and every declared output is rendered, before any target file is changed. Therefore, the previous output files are preserved after a failure of the conversion or of the rendering of a template. Duplicate target paths across all documents of the spec are also rejected before writing. Every output is then staged beside its target, and the targets are replaced one at a time. Hence, after a failure during this replacement, some targets can be new and others old.

### Selection of a Part

In a part with the key `select`, only one heading of the source is converted, with the subtree of that heading. The subtree ends at the next heading whose level number is less than or equal to its own.

<!-- example: select -->
```yaml spec
documents:
  - parts:
      - file: notes/source.md
        select:
          heading: "Methods#Estimation"
          level: 1
```
<!-- /example -->

- The selected heading is given in the key `heading` as a path: the texts of nested headings, joined with `#` as in an Obsidian link. Each text after the first names a heading below the previous one, at any depth.
- When a path names no heading, or more than one, the run stops before any file is written.
- The level of the selected heading in the output is set by the key `level`, `1` by default. Every heading of the subtree is shifted by the same number of levels. With the value `source`, the levels of the source are kept.
- The selection runs before the setting `read.headings.drop_first_heading`. Therefore, when this setting is on, the heading dropped from the LaTeX output is the selected heading. The heading written to a title file is also the selected heading. A dropped heading is written back by the Markdown writer.
- A record is rendered by its template before the selection runs.

## Template Assembly

A main file is written for the document by each writer of the `format` whose group `write.<writer>.assembly` sets a `template`. The path of the main file is the `main_output` of the document, with the suffix of the writer. The parts are inserted in their order at the placeholder `{{content}}` of the template:

- in the main LaTeX file, each part is input by one `\input{...}` statement;
- in the main Markdown note, each part is embedded by one Markdown link `![](PATH)`, and two embeds are separated by a blank line.

In both files, the path of each part is relative to the main file. In the PATH of a Markdown embed, a space is written as `%20`. The characters `#`, `^`, `[`, `]` and `|` in a link are read by Obsidian as its own syntax, and no escape of them is decoded. Therefore, when a main Markdown note is assembled, the run stops if the PATH of a part holds any of these characters. The keys of each group are listed in the [configuration guide](configuration.md#writelatexassembly).

<!-- example: latex-assembly -->
```yaml spec
output_dir: ./tex
write:
  latex:
    assembly:
      template: ./templates/main.tex
      bibliography: "\\bibliography{refs}"
documents:
  - title: "Lecture Notes"
    author: "J. Doe"
    date: "2025"
    main_output: main
    parts:
      - file: notes/intro.md
```

The template must contain the placeholder `{{content}}`. Metaplasmos replaces this placeholder by the statements `\input`, and also replaces these placeholders:

- `{{title}}`, `{{author}}` and `{{date}}`, by the keys of the document;
- `{{bibliography}}`, `{{document_font}}`, `{{callout_title_font}}` and `{{callout_body_font}}`, by the keys of `write.latex.assembly`;
- each key of `write.latex.assembly.template_vars`, by its value.

For the spec above, the template `templates/main.tex` may be:

```tex file templates/main.tex
\documentclass{article}
\title{{title}}
\author{{author}}
\date{{date}}
\begin{document}
\maketitle
{{content}}
{{bibliography}}
\end{document}
```
<!-- /example -->

The template of a main Markdown note is set in the group `write.markdown.assembly`. Its placeholders are `{{content}}`, `{{title}}`, `{{author}}`, `{{date}}` and those of `write.markdown.assembly.template_vars`. The title, the author and the date are written as plain text by the Markdown writer, whereas each of them is wrapped in braces by the LaTeX writer:

<!-- example: markdown-assembly -->
```yaml spec
write:
  markdown:
    assembly:
      template: ./templates/main.md
documents:
  - format: [latex, markdown]
    title: "Lecture Notes"
    main_output: notes/lecture-notes
    parts:
      - file: notes/intro.md
        output: part-one/intro
```

With the template `# {{title}}` followed by `{{content}}`, the note `notes/lecture-notes.md` reads `# Lecture Notes`, then `![](../part-one/intro.md)`:

```markdown file templates/main.md
# {{title}}

{{content}}
```

```markdown file notes/intro.md
# Introduction

The first note.
```

```markdown output tex/notes/lecture-notes.md
# Lecture Notes

![](../part-one/intro.md)
```
<!-- /example -->

An example template is provided in the file `config/template.tex`.

## Overrides by Document and Part

Settings of the spec-level blocks `read` and `write` apply to every part. The blocks of a document override the spec blocks key by key, and the blocks of a part override those of its document key by key. A block that sets one key leaves the other keys of the configuration in place:

<!-- example: overrides -->
```yaml spec
read:
  headings:
    anchor_level: 1
write:
  latex:
    callouts:
      environment_map:
        note: notebox
documents:
  - read:
      headings:
        drop_first_heading: true
    parts:
      - file: notes/intro.md
        read:
          headings:
            anchor_level: 2
```
<!-- /example -->

## Custom AST Transforms

To be applied by name during conversion, a user-defined transform must be registered in the transform registry:

<!-- example: transform -->
```python python
from metaplasmos.conversion import (
    Document,
    Paragraph,
    Text,
    register_transform,
    MarkdownToLaTeXConverter,
)

def add_notice(doc: Document) -> Document:
    return Document(children=[Paragraph([Text("NOTICE")])] + doc.children)

register_transform("notice", add_notice)
converter = MarkdownToLaTeXConverter(transform_names=["notice"])
latex = converter.convert_string("# Title")
```
<!-- /example -->

A transform is any callable that accepts a `Document` and returns a new `Document`. The blocks of a document hold inline nodes, not Markdown, so the content of a new block must be built from nodes such as `Text`, `Strong` and `Link`. With the function `register_transform`, the callable is stored under a name in the global `TransformRegistry`. This name is resolved to the callable when the converter is constructed.

## Python API

The same conversion functionality is accessible programmatically:

<!-- example: python-api -->
```python python
from metaplasmos import convert_string, convert_file, convert_spec

latex = convert_string("# Title\n\nSome **bold** text.")
markdown = convert_string("# Title\n\nSome **bold** text.", to="markdown")
```
<!-- /example -->

With `to="markdown"`, the source is read and written again as Obsidian Markdown, under the settings `write.markdown`.

## Next Steps

- [CLI Reference](cli-reference.md) -- Full command list and options.
- [Configuration](configuration.md) -- Conversion rules, callouts, labels, citations.
