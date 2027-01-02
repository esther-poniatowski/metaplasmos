<a id="top-level"></a>

# Top-level

Package entry point and modules outside any subpackage.

<a id="metaplasmos"></a>

## metaplasmos

<a id="metaplasmos.info"></a>

### metaplasmos.info()

Format diagnostic information on package and platform.

<a id="module-metaplasmos.api"></a>

<a id="api"></a>

## Api

Public API helpers for the metaplasmos package.

This module exposes simple, stable entry points for common conversion workflows.

<a id="metaplasmos.api.convert_string"></a>

### metaplasmos.api.convert_string(source, config=None, overrides=None, transforms=None, to='latex')

Convert a Markdown string to LaTeX, or to Obsidian Markdown with `to="markdown"`.

This is the canonical public entry point. All other helpers ultimately
delegate to `MarkdownToLaTeXConverter.convert_string()`.

<a id="metaplasmos.api.check_overwrites"></a>

### metaplasmos.api.check_overwrites(outputs, inputs, force=False)

Refuse an output that would overwrite an input of the conversion, unless `force` is set.

A generated `.tex` file is derived and may be overwritten freely. An input, such as the
Markdown source, a record, the template of a record, the spec, the template or a conversion
config, cannot be regenerated.

* **Raises:**
  [**OverwriteError**](conversion.md#metaplasmos.conversion.exceptions.OverwriteError) – If an output resolves to an input and `force` is `False`; the message names the file.

<a id="metaplasmos.api.convert_file"></a>

### metaplasmos.api.convert_file(input_path, output_path=None, config=None, overrides=None, transforms=None, \*, force=False, to='latex', base_dir=None)

Convert a Markdown file or a YAML record to LaTeX, or to Obsidian Markdown.

A file with the suffix `.yml` or `.yaml` is a record, which the template named for its
contract in `read.records.templates` renders into Markdown.

* **Parameters:**
  **base_dir** (*Path* *|* *None*) – Folder against which a relative template path of `read.records` resolves, such as the
  folder of the configuration file; `None` keeps the path as written.
* **Returns:**
  Converted text.
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)
* **Raises:**
  * [**OverwriteError**](conversion.md#metaplasmos.conversion.exceptions.OverwriteError) – If `output_path` is `input_path` or the template of the record, and `force` is
        `False`.
  * [**RecordError**](conversion.md#metaplasmos.conversion.exceptions.RecordError) – If the record or its template cannot be rendered.

<a id="metaplasmos.api.WriterOutputs"></a>

### *class* metaplasmos.api.WriterOutputs(part_outputs, auxiliary_outputs, main_output)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Files that one writer writes for one document.

* **Parameters:**
  * **part_outputs** ([*list*](https://docs.python.org/3/builtins/stdtypes.html#list) *[**Path* *]*) – Part files, in the order of the parts.
  * **auxiliary_outputs** ([*list*](https://docs.python.org/3/builtins/stdtypes.html#list) *[**Path* *]*) – Title files of the parts.
  * **main_output** (*Path* *|* *None*) – Main file, or `None` when the writer assembles none.

<a id="metaplasmos.api.WriterOutputs.part_outputs"></a>

#### part_outputs *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)]*

<a id="metaplasmos.api.WriterOutputs.auxiliary_outputs"></a>

#### auxiliary_outputs *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)]*

<a id="metaplasmos.api.WriterOutputs.main_output"></a>

#### main_output *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="metaplasmos.api.DocumentResult"></a>

### *class* metaplasmos.api.DocumentResult(outputs)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Files that a spec build writes for one document, by writer in the order of its format.

<a id="metaplasmos.api.DocumentResult.outputs"></a>

#### outputs *: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[Literal](https://docs.python.org/3/library/typing.html#typing.Literal)['latex', 'markdown'], [WriterOutputs](#metaplasmos.api.WriterOutputs)]*

<a id="metaplasmos.api.SpecResult"></a>

### *class* metaplasmos.api.SpecResult(documents)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Result of a spec-based batch conversion: the files of each document, in order.

<a id="metaplasmos.api.SpecResult.documents"></a>

#### documents *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[DocumentResult](#metaplasmos.api.DocumentResult)]*

<a id="metaplasmos.api.PlannedOutput"></a>

### *class* metaplasmos.api.PlannedOutput(path, text)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One fully rendered file awaiting its filesystem write.

<a id="metaplasmos.api.PlannedOutput.path"></a>

#### path *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

<a id="metaplasmos.api.PlannedOutput.text"></a>

#### text *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="metaplasmos.api.convert_spec"></a>

### metaplasmos.api.convert_spec(spec_input, \*, force=False)

Convert the documents of a YAML specification file (or pre-loaded dict).

The spec is a job file: the paths written in it are relative to its own folder. Every file
of every document is rendered and checked before the first one is written.

* **Parameters:**
  * **spec_input** (*Path* *|* [*dict*](https://docs.python.org/3/builtins/stdtypes.html#dict)) – Either the path to a YAML spec file, or an already-loaded spec dict.
  * **force** ([*bool*](https://docs.python.org/3/builtins/functions.html#bool)) – Allow an output to overwrite an input of the run: a source, the template of a record,
    an assembly template or the spec itself.
* **Returns:**
  Paths of the part files, title files and main file that each writer of each document
  writes.
* **Return type:**
  [SpecResult](#metaplasmos.api.SpecResult)
* **Raises:**
  * [**OverwriteError**](conversion.md#metaplasmos.conversion.exceptions.OverwriteError) – If an output resolves to an input of the run and `force` is `False`; nothing is
        written.
  * [**ConversionError**](conversion.md#metaplasmos.conversion.exceptions.ConversionError) – If two outputs of the spec share a path; nothing is written.

<a id="module-metaplasmos.cli"></a>

<a id="command-line"></a>

## Command Line

Module: metaplasmos.cli

Defines the command-line interface for the metaplasmos package.

This module declares command-line commands and associated logic using the typer library. The main
entry point is the convert subcommand, which transforms Markdown notes into LaTeX files according
to a YAML specification.

Every path given on the command line is read from the current folder. The spec of `convert` is a
job file, not a configuration file: the paths written in it are relative to its own folder, so that
a document keeps its spec beside its Markdown. Metaplasmos searches for no configuration file, hence
has no root: the conversion rules of `convert-file` come from `--config` only. An output never
overwrites an input of the conversion without `--force`. The exit status is 2 on a usage or spec
error or a missing template, 3 when the package of a template is not installed, and 1 when the
conversion of the Markdown fails.

> **See also**
>
> `typer.`
> : Library for building command-line interfaces with Python.

### Notes

In the Typer constructor, add_completion=False disables automatic installation of shell
completion support (e.g., Bash, Zsh) to keep the CLI interface minimal.

<a id="metaplasmos.cli.USAGE_ERROR"></a>

### metaplasmos.cli.USAGE_ERROR *= 2*

Exit status of a usage or spec error.

<a id="metaplasmos.cli.main_callback"></a>

### metaplasmos.cli.main_callback(\_version=<typer.models.OptionInfo object>)

Convert Markdown documents to LaTeX.

<a id="metaplasmos.cli.cli_info"></a>

### metaplasmos.cli.cli_info()

Display package version and platform information.

<a id="metaplasmos.cli.convert"></a>

### metaplasmos.cli.convert(spec_path=<typer.models.OptionInfo object>, force=<typer.models.OptionInfo object>)

Convert the documents of a specification, and write each part with each writer of the
format of its document, into the output folder of the document.

* **Parameters:**
  **spec_path** (*Path*) – Path to the YAML specification file defining the shared conversion settings and the
  documents with their parts.

> **See also**
>
> `metaplasmos.params.SpecParams`
> : Class representing the shared settings and the documents extracted from the spec.
>
> [`metaplasmos.utils.io.load_yaml_spec`](utils.md#metaplasmos.utils.io.load_yaml_spec)
> : Function to load and parse the YAML specification file.
>
> [`metaplasmos.utils.io.ensure_output_dir`](utils.md#metaplasmos.utils.io.ensure_output_dir)
> : Function to ensure the output directory exists before writing files.
>
> `metaplasmos.conversion.MarkdownToLaTeXConverter`
> : Conversion engine used to convert Markdown text to LaTeX format.

<a id="metaplasmos.cli.template_declarations"></a>

### metaplasmos.cli.template_declarations(template=<typer.models.ArgumentInfo object>, package=<typer.models.OptionInfo object>, output_format=<typer.models.OptionInfo object>, output_path=<typer.models.OptionInfo object>)

Print the contract, the parameters and the wording slots of a record template, with the
files that it imports, includes or extends.

<a id="metaplasmos.cli.convert_file"></a>

### metaplasmos.cli.convert_file(input_path=<typer.models.ArgumentInfo object>, output_path=<typer.models.OptionInfo object>, config_path=<typer.models.OptionInfo object>, anchor_level=<typer.models.OptionInfo object>, force=<typer.models.OptionInfo object>, to=<typer.models.OptionInfo object>)

Convert a single Markdown file or YAML record to LaTeX or Markdown, to stdout or a file.
