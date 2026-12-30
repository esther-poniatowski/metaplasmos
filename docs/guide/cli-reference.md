# CLI Reference

## Global Options

```
metaplasmos [OPTIONS] COMMAND [ARGS]
```

| Option | Description |
| ------ | ----------- |
| `--version`, `-v` | Display the version and exit. |
| `--help` | Display the help message and exit. |

A path given on the command line is relative to the current folder. Metaplasmos searches for no configuration file, hence has no root: the conversion rules come from `--config` or from the spec. An output never overwrites an input of the conversion unless `--force` is given, and a generated `.tex` file is overwritten freely. The inputs are the Markdown source, a YAML record and its record template, the spec, the template, and the `--config` file. The exit status is 2 on a usage, spec or configuration error, such as an absent `--spec` or `--config` file, and 1 when the conversion of the Markdown or of a record fails.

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

### `metaplasmos info`

Display version and platform diagnostics.

```sh
metaplasmos info
```
