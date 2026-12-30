# Usage

Metaplasmos converts Markdown notes into LaTeX or Obsidian Markdown through two modes: single-file conversion and spec-based builds of documents. The CLI and the Python API expose the same functionality.

For the full list of commands and options, see [CLI Reference](cli-reference.md). For conversion rules and formatting options, see [Configuration](configuration.md).

## Single-File Conversion

Convert one Markdown file to LaTeX (output to stdout by default):

```sh
metaplasmos convert-file notes.md
```

Write the result to a file:

```sh
metaplasmos convert-file notes.md --output notes.tex
```

Pass a YAML settings file and set the anchor level:

```sh
metaplasmos convert-file notes.md --config settings.yaml --anchor 2
```

## Spec-Based Conversion

A YAML spec lists the documents of a build. Each document lists its parts, and each part converts one source, a Markdown file or a YAML record, into one file per writer of the document:

```yaml
output_dir: ./tex
read:
  headings:
    anchor_level: 1
documents:
  - parts:
      - file: notes/intro.md
      - file: notes/methods.md
```

```sh
metaplasmos convert --spec spec.yml
```

The paths written in a spec are relative to the folder of the spec, not to the current folder. An output path is written without a suffix, since each writer appends its own: `.tex` for the LaTeX writer and `.md` for the Markdown writer. A path that keeps another suffix, such as `intro.part`, gains the suffix of each writer after it. A path that ends in `.tex` or `.md` stops the run with an error.

> [!IMPORTANT]
> **Migration from the list chapters**
> A spec with the key `chapters`, or with `title`, `author` or `date` at its top level, stops with an error. The script `scripts/migrate_spec.py` rewrites such a spec into a spec with one document. The migrated spec writes the same files.

### Spec-Level Keys

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `output_dir` | `str` | `"./tex"` | Output folder of every document without its own. |
| `documents` | `list` | `[]` | Documents of the spec, with the [document keys](#document-entry-keys). |
| `read` | `map` | `{}` | Reader settings of every part, as the [configuration guide](configuration.md) lists them. |
| `write` | `map` | `{}` | Writer settings of every part under `write.latex` and `write.markdown`. The group `write.<writer>.title_file` holds the form of the title files of a writer, and `write.latex.assembly` holds the form of the main LaTeX files. |

### Document Entry Keys

Each entry in `documents` accepts the keys below and requires only `parts`.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `output_dir` | `str` | the `output_dir` of the spec | Output folder of the parts, title files and main file of the document. |
| `format` | `str \| list` | `latex` | Writers of the document, `latex` or `markdown`, alone or in a list, as the [writers of a document](#writers-of-a-document) describe. |
| `title` | `str` | none | Document title, available in the main template as `{{title}}`. |
| `author` | `str` | none | Document author, available in the main template as `{{author}}`. |
| `date` | `str` | none | Document date, available in the main template as `{{date}}`. |
| `main_output` | `str` | `main` when an assembly sets a template | Path of the main file of each writer that assembles one, relative to the `output_dir` of the document. The key requires a writer of the `format` whose group `write.<writer>.assembly` sets a template. |
| `read` | `map` | `{}` | Reader settings of the parts of this document. These settings override the spec-level `read` block key by key. |
| `write` | `map` | `{}` | Writer settings and forms of this document. These settings override the spec-level `write` block key by key. |
| `parts` | `list` | required | Parts of the document, in order, with the [part keys](#part-entry-keys). |

A source may appear in several documents. The spec-level blocks can hold the settings that the documents share, so that each shared setting is written once.

### Part Entry Keys

Each entry in `parts` accepts:

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `file` | `str` | required | Path of the source: a Markdown file, or a YAML record that [`read.records`](configuration.md#readrecords) renders. |
| `output` | `str` | the path of `file` without its suffix | Output path, relative to the `output_dir` of the document. Without `output`, a relative source keeps its folders, and an absolute source keeps only its file name. |
| `title_output` | `str` | none | Path of a title file that holds the first heading of the part. Each writer of the `format` with a template in `write.<writer>.title_file` writes this file, and the key requires at least one such writer. |
| `select` | `map` | none | Heading that the part keeps with its subtree, by a `heading` path and a `level`, as the [selection of a part](#selection-of-a-part) describes. |
| `read` | `map` | `{}` | Reader settings of this part. These settings override those of its document key by key. |
| `write` | `map` | `{}` | Writer settings of this part, with its title templates under `write.<writer>.title_file`. These settings override those of its document key by key. |

```yaml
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

A title file is an auxiliary output, and template assembly inputs or embeds only part outputs. A title template set at the spec or at a document serves each part that names a `title_output`.

### Writers of a Document

The key `format` of a document names its writers, and each writer writes every part of the document. A document without `format` takes the LaTeX writer alone.

```yaml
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

This document writes `intro.tex`, `intro.md`, `intro-title.tex` and `intro-title.md`. Each title file holds the first heading of the part as its own writer writes it. For example, the heading `The *first* note` gives `\title{The \textit{first} note}` and `title: The *first* note`.

- A writer outside the `format` ignores its forms. Therefore, a Markdown document writes no main LaTeX file, even when the spec sets `write.latex.assembly`.
- A writer of the `format` writes a title file only when its title template is set.
- When `read.headings.drop_first_heading` drops the first heading, the Markdown writer writes the heading back, so the setting changes the LaTeX output only.
- A Markdown output at the path of its source counts as an overwrite of an input. For example, a Markdown part without `output`, in the folder of its source, takes the path of its source, and the run stops unless `--force` is set.

Metaplasmos converts every part of every document and renders every declared output before changing a target file. Therefore, a conversion or template-rendering failure preserves the previous output files. Metaplasmos also rejects duplicate target paths across all documents of the spec before writing. Metaplasmos then stages every output beside its target and replaces the targets one at a time. A failure while Metaplasmos replaces the targets can therefore leave some targets new and others old.

### Selection of a Part

A part with `select` converts one heading of its source and the subtree of that heading. The subtree ends at the next heading whose level number is less than or equal to its own.

```yaml
documents:
  - parts:
      - file: notes/source.md
        select:
          heading: "Methods#Estimation"
          level: 1
```

- The key `heading` joins heading texts with `#`, as an Obsidian link to a nested heading does. Each text after the first names a heading below the previous one, at any depth.
- When a path names no heading, or more than one, the run stops before any file is written.
- The key `level` gives the level of the selected heading, `1` by default. Every heading of the subtree shifts by the same number of levels, and the value `source` keeps the levels of the source.
- The selection runs before the setting `read.headings.drop_first_heading`. Therefore, the setting drops the selected heading from the LaTeX output, and a title file receives the selected heading. The Markdown writer writes a dropped heading back.
- The template of a record renders the record before the selection runs.

## Template Assembly

A writer of the `format` writes a main file for the document when its group `write.<writer>.assembly` sets a `template`. The main file takes the path `main_output` of the document, with the suffix of the writer. The placeholder `{{content}}` of the template receives the parts in their order:

- the main LaTeX file inputs each part with one `\input{...}` statement;
- the main Markdown note embeds each part with one Markdown link `![](PATH)`, and a blank line separates two embeds.

Both writers write the path of each part relative to the main file. In PATH, Metaplasmos writes a space as `%20`. Obsidian reads the characters `#`, `^`, `[`, `]` and `|` in a link as its own syntax, and decodes no escape of them. Therefore, when the Markdown writer assembles a main note, a part whose PATH holds any of these characters stops the run. The [configuration guide](configuration.md#writelatexassembly) lists the keys of each group.

```yaml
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

The template must contain a `{{content}}` placeholder where `\input` statements are inserted. Additional built-in placeholders: `{{title}}`, `{{author}}`, `{{date}}`, `{{bibliography}}`, `{{document_font}}`, `{{callout_title_font}}`, `{{callout_body_font}}`. Custom placeholders defined in `write.latex.assembly.template_vars` are also replaced.

A main Markdown note takes its template from `write.markdown.assembly`. Its placeholders are `{{content}}`, `{{title}}`, `{{author}}`, `{{date}}` and those of `write.markdown.assembly.template_vars`. The Markdown writer writes the title, the author and the date as plain text, whereas the LaTeX writer wraps each of them in braces:

```yaml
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

With the template `# {{title}}` followed by `{{content}}`, the note `notes/lecture-notes.md` reads `# Lecture Notes`, then `![](../part-one/intro.md)`.

An example template ships at `config/template.tex`.

## Overrides by Document and Part

Settings of the spec-level blocks `read` and `write` apply to every part. The blocks of a document override the spec blocks key by key, and the blocks of a part override those of its document key by key. A block that sets one key leaves the other keys of the configuration in place:

```yaml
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

## Custom AST Transforms

User-defined transforms register in the transform registry and apply during conversion:

```python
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

A transform is any callable that accepts a `Document` and returns a new `Document`. The blocks of a document hold inline nodes, not Markdown, so a transform builds the content of a new block from nodes such as `Text`, `Strong` and `Link`. The `register_transform` function stores the callable by name in the global `TransformRegistry`. The converter resolves names to callables at construction time.

## Python API

The same conversion functionality is accessible programmatically:

```python
from metaplasmos import convert_string, convert_file, convert_spec

latex = convert_string("# Title\n\nSome **bold** text.")
markdown = convert_string("# Title\n\nSome **bold** text.", to="markdown")
```

With `to="markdown"`, the source is read and written again as Obsidian Markdown, under the settings `write.markdown`.

## Next Steps

- [CLI Reference](cli-reference.md) -- Full command list and options.
- [Configuration](configuration.md) -- Conversion rules, callouts, labels, citations.
