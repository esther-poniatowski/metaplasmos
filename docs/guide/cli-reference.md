# CLI Reference

## Global Options

<!-- example: none (syntax of the command line) -->
```
metaplasmos [OPTIONS] COMMAND [ARGS]
```

| Option | Description |
| ------ | ----------- |
| `--version`, `-v` | Display the version and exit. |
| `--help` | Display the help message and exit. |

A path given on the command line is relative to the current folder. The conversion rules come only from the file given by the option `--config` or from the spec: Metaplasmos searches for no configuration file, hence has no root. An input of the conversion is never overwritten by an output unless the option `--force` is given, whereas a generated file is overwritten freely. The inputs are the Markdown source, a YAML record and its record template, the spec, the template, and the `--config` file. The exit status of every command is one of four values:

| Status | Cause |
| ------ | ----- |
| 0 | The command succeeded. |
| 1 | The Markdown or a record could not be converted, or a record template or its values failed a check. |
| 2 | The command line, the spec or the configuration is wrong: an absent `--spec` or `--config` file, a missing record template, file loaded by a template or file of values, a file of values that breaks its format, or an output that would overwrite an input. |
| 3 | The package named for a template or a file of values is not installed, or is not a folder on disk. |

## Commands

### `metaplasmos convert-file <path>`

Convert a single Markdown file or YAML record to LaTeX or Markdown. A YAML record, a file ending in `.yml` or `.yaml`, is rendered by the record template named in the group [`read.records`](configuration.md#readrecords) of the `--config` file.

<!-- example: convert-file -->
The commands below read a Markdown file, a settings file, a record template and a record:

```markdown file notes.md
# Notes

Some **bold** text.
```

```yaml file settings.yaml
read:
  records:
    templates:
      example:term@1: templates/term.md.j2
```

```jinja template templates/term.md.j2
{# metaplasmos:record-template@1 #}
{{ record.term | escape_markdown | heading(1) }}

{{ record.definition | escape_markdown }}
```

```yaml file term.yml
_schema: example:term@1
term: Fixed point
definition: A point that a map sends to itself.
```

```sh command
metaplasmos convert-file notes.md
metaplasmos convert-file notes.md --output notes.tex
metaplasmos convert-file notes.md --config settings.yaml --anchor 2
metaplasmos convert-file term.yml --config settings.yaml --to markdown
```
<!-- /example -->

| Option | Short | Description | Default |
| ------ | ----- | ----------- | ------- |
| `--output PATH` | `-o` | Write output to a file instead of stdout. | stdout |
| `--config PATH` | `-c` | YAML settings file with the blocks `read` and `write`, as in a spec. A relative template path of `read.records` is resolved against the folder of this file. | none |
| `--anchor INT` | `-a` | Markdown heading level read as the top section. Overrides `read.headings.anchor_level` of the settings file. | the settings file, else `1` |
| `--force` | | Overwrite an input of the conversion if it is named by `--output`. | off |
| `--to FORMAT` | | Output format: `latex`, or `markdown` for Obsidian Markdown. | `latex` |

### `metaplasmos convert`

Convert the documents of a YAML spec. The spec lists the documents and their parts, the conversion settings, and the optional template assembly of each document. The spec is a job file, not a configuration file. Its paths are relative to the folder of the spec, so the spec of a set of documents can be kept beside their Markdown.

<!-- example: convert -->
The commands below convert the spec `spec.yml`, whose one part is the file `notes.md`:

```yaml file spec.yml
documents:
  - parts:
      - file: notes.md
```

```markdown file notes.md
# Notes

Some **bold** text.
```

```sh command
metaplasmos convert --spec spec.yml
metaplasmos convert -s spec.yml
```
<!-- /example -->

| Option | Short | Description | Default |
| ------ | ----- | ----------- | ------- |
| `--spec PATH` | `-s` | Path to the YAML spec file. | Required |
| `--force` | | Overwrite an input of the run, such as a source or a template, if it is named by an output of the spec. | off |

### `metaplasmos template-declarations <template>`

Print the declarations of a record template: its contract, its parameters, its [wording slots](configuration.md#wording-slots) with their interface and language, and the files read. The list of files opens with the template, followed by each file imported, included or extended by the template or by a loaded file. Each declared slot is printed with the first file that declares it, and each implicit slot with `implicit: true` instead of a file. Under `@1` and `@2`, the list of files holds the template alone, and the wording is `null`. To check its own documentation of the template, a producer of records can compare it with these declarations, and need not parse the template comments.

<!-- example: template-declarations -->
The commands below print the declarations of the template `templates/glossary.md.j2`:

```jinja template templates/glossary.md.j2
{# metaplasmos:record-template@1 #}
{{ record.title | escape_markdown | heading(1) }}

{{ record.entries | map("escape_markdown") | list | bullet_list }}
```

```sh command
metaplasmos template-declarations templates/glossary.md.j2
metaplasmos template-declarations templates/glossary.md.j2 --format json -o declarations.json
```
<!-- /example -->

With the option `--package`, the command reads the template from an installed package, here `example_templates`:

<!-- example: none (the package example_templates is absent) -->
```sh
metaplasmos template-declarations templates/glossary.md.j2 --package example_templates
```

| Option | Short | Description | Default |
| ------ | ----- | ----------- | ------- |
| `--package NAME` | | Installed package that holds the template. With this option, `<template>` is the path of the template inside the package. | none |
| `--format FORMAT` | | Output format: `text` for YAML, or `json`. | `text` |
| `--output PATH` | `-o` | Write the declarations to a file instead of stdout. A path to the template or to a file loaded by it is refused, also inside a package. | stdout |

The exit status of this command is one of four values:

| Status | Cause |
| ------ | ----- |
| 0 | The declarations were printed. |
| 1 | A declaration is invalid, or a template holds a Jinja syntax error or loads a file by a computed name. |
| 2 | The command line is wrong, or the template or a file loaded by it is missing or named by `--output`. |
| 3 | The package is not installed, or is not a folder on disk. |

The same declarations are returned by the Python function `metaplasmos.read_template_declarations`, in an object `TemplateDeclarations`. They can be converted to plain values by the method `to_dict` of this object.

### `metaplasmos info`

Display version and platform diagnostics.

<!-- example: info -->
```sh command
metaplasmos info
```
<!-- /example -->
