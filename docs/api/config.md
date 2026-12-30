<a id="config"></a>

# Config

<a id="module-metaplasmos.config.exceptions"></a>

<a id="exceptions"></a>

## Exceptions

Configuration and spec exceptions.

<a id="metaplasmos.config.exceptions.SpecValidationError"></a>

### *exception* metaplasmos.config.exceptions.SpecValidationError

Bases: [`ValueError`](https://docs.python.org/3/builtins/exceptions.html#ValueError)

Raised when a spec file fails validation.

<a id="module-metaplasmos.config.params"></a>

<a id="params"></a>

## Params

Module= metaplasmos.config.params

Structured representations of specification parameters for the metaplasmos package.

This module defines immutable data classes for storing and validating the parameters used in the
Markdown-to-LaTeX conversion pipeline.

### Notes

All classes are implemented using the attrs library for conciseness, immutability, and built-in
type validation. Construction from raw dictionaries is supported via class methods.

> **See also**
>
> `attrs.`
> : Library for creating classes with automatic attribute management and validation.

<a id="metaplasmos.config.params.TitleOutput"></a>

### *class* metaplasmos.config.params.TitleOutput(output, template)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Declared title fragment derived from a chapter’s first heading.

<a id="metaplasmos.config.params.TitleOutput.output"></a>

#### output *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

<a id="metaplasmos.config.params.TitleOutput.template"></a>

#### template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="metaplasmos.config.params.Chapter"></a>

### *class* metaplasmos.config.params.Chapter(md_path, tex_output, settings, title)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Structured representation of a single Markdown-to-LaTeX conversion unit.

* **Parameters:**
  * **md_path** (*Path*) – Path to the source Markdown file.
  * **tex_output** (*Path*) – Path to the output LaTeX file to be written.
  * **settings** ([*dict*](https://docs.python.org/3/builtins/stdtypes.html#dict)) – Overrides of the reader and writer settings for this chapter: its blocks `read` and
    `write`.
  * **title** ([*TitleOutput*](#metaplasmos.config.params.TitleOutput) *|* *None*) – Optional title fragment written apart from the chapter body.

<a id="metaplasmos.config.params.Chapter.md_path"></a>

#### md_path *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

<a id="metaplasmos.config.params.Chapter.tex_output"></a>

#### tex_output *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

<a id="metaplasmos.config.params.Chapter.settings"></a>

#### settings *: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)*

<a id="metaplasmos.config.params.Chapter.title"></a>

#### title *: [TitleOutput](#metaplasmos.config.params.TitleOutput) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="metaplasmos.config.params.Chapter.from_dict"></a>

#### *classmethod* from_dict(chapter_dict, output_dir, \*, base_dir=None)

Create a Chapter object from a chapter dictionary.

* **Parameters:**
  * **chapter_dict** ([*dict*](https://docs.python.org/3/builtins/stdtypes.html#dict)) – Dictionary describing the chapter entry in the specification.
  * **output_dir** (*Path*) – Output directory for generated LaTeX files.
* **Returns:**
  Fully initialized Chapter instance.
* **Return type:**
  [Chapter](#metaplasmos.config.params.Chapter)

<a id="metaplasmos.config.params.SpecParams"></a>

### *class* metaplasmos.config.params.SpecParams(output_dir, chapters, settings, template_path, main_output, template_vars, bibliography, title, author, date, callout_title_font, callout_body_font, document_font, base_dir=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Structured representation of a YAML specification file.

* **Parameters:**
  * **output_dir** (*Path*) – Directory to write all LaTeX output files.
  * **chapters** ([*List*](conversion.md#metaplasmos.conversion.nodes.List) *[*[*Chapter*](#metaplasmos.config.params.Chapter) *]*) – List of Chapter objects to be processed.
  * **settings** ([*dict*](https://docs.python.org/3/builtins/stdtypes.html#dict)) – Reader and writer settings of every chapter: the blocks `read` and `write`.
  * **template_path** (*Path* *|* *None*) – Path to a LaTeX template file containing the {{content}} placeholder.
  * **main_output** (*Path* *|* *None*) – Path to the assembled main .tex output file.
  * **template_vars** ([*dict*](https://docs.python.org/3/builtins/stdtypes.html#dict)) – Extra variables available to templates.
  * **bibliography** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Bibliography snippet inserted into templates.
  * **title** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Document title for templates.
  * **author** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Document author for templates.
  * **date** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Document date for templates.
  * **callout_title_font** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – LaTeX font command for callout titles (e.g. “sffamilybfseries”).
  * **callout_body_font** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – LaTeX font command for callout body text (e.g. “sffamily”).
  * **document_font** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – LaTeX command to set the default document font
    (e.g. “renewcommand{familydefault}{sfdefault}”).
  * **base_dir** (*Path* *|* *None*) – Folder of the specification, against which a relative path of a setting resolves, such
    as a template of `read.records`; `None` keeps such a path as written.

<a id="metaplasmos.config.params.SpecParams.output_dir"></a>

#### output_dir *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

<a id="metaplasmos.config.params.SpecParams.chapters"></a>

#### chapters *: [List](https://docs.python.org/3/library/typing.html#typing.List)[[Chapter](#metaplasmos.config.params.Chapter)]*

<a id="metaplasmos.config.params.SpecParams.settings"></a>

#### settings *: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)*

<a id="metaplasmos.config.params.SpecParams.template_path"></a>

#### template_path *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="metaplasmos.config.params.SpecParams.main_output"></a>

#### main_output *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="metaplasmos.config.params.SpecParams.template_vars"></a>

#### template_vars *: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)*

<a id="metaplasmos.config.params.SpecParams.bibliography"></a>

#### bibliography *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="metaplasmos.config.params.SpecParams.title"></a>

#### title *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="metaplasmos.config.params.SpecParams.author"></a>

#### author *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="metaplasmos.config.params.SpecParams.date"></a>

#### date *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="metaplasmos.config.params.SpecParams.callout_title_font"></a>

#### callout_title_font *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="metaplasmos.config.params.SpecParams.callout_body_font"></a>

#### callout_body_font *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="metaplasmos.config.params.SpecParams.document_font"></a>

#### document_font *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="metaplasmos.config.params.SpecParams.base_dir"></a>

#### base_dir *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="metaplasmos.config.params.SpecParams.from_spec"></a>

#### *classmethod* from_spec(spec, \*, base_dir=None)

Create a SpecParams object from a YAML specification.

* **Parameters:**
  **spec** ([*dict*](https://docs.python.org/3/builtins/stdtypes.html#dict)) – Dictionary loaded from the YAML specification file.
* **Returns:**
  Fully initialized specification object.
* **Return type:**
  [SpecParams](#metaplasmos.config.params.SpecParams)

<a id="metaplasmos.config.params.ASSEMBLY_KEYS"></a>

### metaplasmos.config.params.ASSEMBLY_KEYS *= frozenset({'bibliography', 'callout_body_font', 'callout_title_font', 'document_font', 'main_output', 'template', 'template_vars'})*

Keys of the group `write.latex.assembly`, which only the main LaTeX file uses.

<a id="module-metaplasmos.config.validate"></a>

<a id="validate"></a>

## Validate

Specification validation helpers.

<a id="metaplasmos.config.validate.SpecValidationError"></a>

### *exception* metaplasmos.config.validate.SpecValidationError

Bases: [`ValueError`](https://docs.python.org/3/builtins/exceptions.html#ValueError)

Raised when a spec file fails validation.

<a id="metaplasmos.config.validate.validate_spec"></a>

### metaplasmos.config.validate.validate_spec(spec, \*, base_dir=None)

Validate a spec by materializing the canonical typed model.
