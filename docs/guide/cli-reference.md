# CLI Reference

## Global Options

```
metaplasmos [OPTIONS] COMMAND [ARGS]
```

| Option | Description |
| ------ | ----------- |
| `--version`, `-v` | Display the version and exit. |
| `--help` | Display the help message and exit. |

A path given on the command line is relative to the current folder. Metaplasmos searches for no configuration file, hence has no root: the conversion rules come from `--config` or from the spec. An output never overwrites an input of the conversion unless `--force` is given, and a generated `.tex` file is overwritten freely. The inputs are the Markdown source, a YAML record and its record template, the spec, the template, and the `--config` file. Every command exits with one of four statuses:

| Status | Cause |
| ------ | ----- |
| 0 | The command succeeded. |
| 1 | The Markdown or a record could not be converted, or a record template or its values failed a check. |
| 2 | The command line, the spec or the configuration is wrong: an absent `--spec` or `--config` file, a missing record template, file loaded by a template or file of values, a file of values that breaks its format, or an output that would overwrite an input. |
| 3 | The package named for a template or a file of values is not installed, or is not a folder on disk. |

## Commands

### `metaplasmos convert-file <path>`

Convert a single Markdown file or YAML record to LaTeX or Markdown. The record template named in [`read.records`](configuration.md#readrecords) of the `--config` file renders a YAML record, a file ending in `.yml` or `.yaml`.

```sh
metaplasmos convert-file notes.md
metaplasmos convert-file notes.md --output notes.tex
metaplasmos convert-file notes.md --config settings.yaml --anchor 2
metaplasmos convert-file term.yml --config settings.yaml --to markdown
```

| Option | Short | Description | Default |
| ------ | ----- | ----------- | ------- |
| `--output PATH` | `-o` | Write output to a file instead of stdout. | stdout |
| `--config PATH` | `-c` | YAML settings file with the blocks `read` and `write`, as in a spec. A relative template path of `read.records` resolves against its folder. | none |
| `--anchor INT` | `-a` | Markdown heading level read as the top section. Overrides `read.headings.anchor_level` of the settings file. | the settings file, else `1` |
| `--force` | | Overwrite an input of the conversion if `--output` names it. | off |
| `--to FORMAT` | | Output format: `latex`, or `markdown` for Obsidian Markdown. | `latex` |

### `metaplasmos convert`

Convert the documents of a YAML spec. The spec lists the documents and their parts, the conversion settings, and the optional template assembly of each document. The spec is a job file, not a configuration file. Its paths are relative to the folder of the spec, so a set of documents keeps its spec beside its Markdown.

```sh
metaplasmos convert --spec spec.yml
metaplasmos convert -s spec.yml
```

| Option | Short | Description | Default |
| ------ | ----- | ----------- | ------- |
| `--spec PATH` | `-s` | Path to the YAML spec file. | Required |
| `--force` | | Overwrite an input of the run, such as a source or a template, if an output of the spec names it. | off |

### `metaplasmos template-declarations <template>`

Print the declarations of a record template: its contract, its parameters, its [wording slots](configuration.md#wording-slots) with their interface and language, and the files read. The list of files opens with the template, followed by each file imported, included or extended by the template or by a loaded file. Each slot names the first file that declares it, and the implicit slots carry `implicit: true`. Under `@1` and `@2`, the list of files holds the template alone, and the wording is `null`. To check its own documentation of the template, a producer of records can compare that documentation with these declarations, and need not parse the template comments.

```sh
metaplasmos template-declarations templates/glossary.md.j2
metaplasmos template-declarations templates/glossary.md.j2 --format json -o declarations.json
metaplasmos template-declarations templates/glossary.md.j2 --package example_templates
```

| Option | Short | Description | Default |
| ------ | ----- | ----------- | ------- |
| `--package NAME` | | Installed package that holds the template. With this option, `<template>` names the path of the template inside the package. | none |
| `--format FORMAT` | | Output format: `text` for YAML, or `json`. | `text` |
| `--output PATH` | `-o` | Write the declarations to a file instead of stdout. A path to the template or to a file loaded by it is refused, also inside a package. | stdout |

The command exits with one of four statuses:

| Status | Cause |
| ------ | ----- |
| 0 | The declarations were printed. |
| 1 | A declaration is invalid, or a template holds a Jinja syntax error or loads a file by a computed name. |
| 2 | The command line is wrong, the template or a file loaded by it is missing, or `--output` names the template or a file loaded by it. |
| 3 | The package is not installed, or is not a folder on disk. |

The same declarations are returned as a `TemplateDeclarations` by the Python function `metaplasmos.read_template_declarations`, whose method `to_dict` writes them as plain values.

### `metaplasmos info`

Display version and platform diagnostics.

```sh
metaplasmos info
```
