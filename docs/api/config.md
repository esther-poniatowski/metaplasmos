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

A spec lists its documents, and each document lists its parts. A part converts one source,
whole or reduced to a selected heading, into one output file. The paths of the outputs are
written without a suffix, and each writer appends its own. The forms of each writer, such as the
template of a title file and the assembly of a main file, sit in the group `write.<writer>` of
the spec, of a document or of a part, and merge key by key in this order.

### Notes

All classes are implemented using the attrs library for conciseness, immutability, and built-in
type validation. Construction from raw dictionaries is supported via class methods.

> **See also**
>
> `attrs.`
> : Library for creating classes with automatic attribute management and validation.

<a id="metaplasmos.config.params.OUTPUT_SUFFIXES"></a>

### metaplasmos.config.params.OUTPUT_SUFFIXES *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[Literal](https://docs.python.org/3/library/typing.html#typing.Literal)['latex', 'markdown'], [str](https://docs.python.org/3/builtins/stdtypes.html#str)]* *= {'latex': '.tex', 'markdown': '.md'}*

Suffix that each writer appends to the path of an output, by writer.

<a id="metaplasmos.config.params.WRITERS"></a>

### metaplasmos.config.params.WRITERS *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Literal](https://docs.python.org/3/library/typing.html#typing.Literal)['latex', 'markdown'], ...]* *= ('latex', 'markdown')*

Writers that the key `format` of a document may name.

<a id="metaplasmos.config.params.DEFAULT_FORMAT"></a>

### metaplasmos.config.params.DEFAULT_FORMAT *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Literal](https://docs.python.org/3/library/typing.html#typing.Literal)['latex', 'markdown'], ...]* *= ('latex',)*

Writers of a document without `format`.

<a id="metaplasmos.config.params.DEFAULT_MAIN_OUTPUT"></a>

### metaplasmos.config.params.DEFAULT_MAIN_OUTPUT *= 'main'*

Path of the main file of a document without `main_output`, inside its output folder.

<a id="metaplasmos.config.params.ASSEMBLY_KEYS"></a>

### metaplasmos.config.params.ASSEMBLY_KEYS *= frozenset({'bibliography', 'callout_body_font', 'callout_title_font', 'document_font', 'template', 'template_vars'})*

Keys of the group `write.latex.assembly`, which only the main LaTeX file uses.

<a id="metaplasmos.config.params.TITLE_FILE_KEYS"></a>

### metaplasmos.config.params.TITLE_FILE_KEYS *= frozenset({'template'})*

Keys of the group `write.<writer>.title_file`, which only the title file of a part uses.

<a id="metaplasmos.config.params.TitleOutput"></a>

### *class* metaplasmos.config.params.TitleOutput(output, templates)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Title file of a part, which holds the first heading of the part.

* **Parameters:**
  * **output** (*Path*) – Path of the title file without the suffix of a writer.
  * **templates** (*Mapping* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* [*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *]*) – Template of each writer of the document that writes the title file, from its group
    `write.<writer>.title_file`, in which `{title}` stands for the first heading of the
    part written by that writer.

<a id="metaplasmos.config.params.TitleOutput.output"></a>

#### output *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

<a id="metaplasmos.config.params.TitleOutput.templates"></a>

#### templates *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

<a id="metaplasmos.config.params.Part"></a>

### *class* metaplasmos.config.params.Part(source, output, settings, title, selection=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One source of a document, whole or selected, converted into one output file.

* **Parameters:**
  * **source** (*Path*) – Path of the source: a Markdown file, or a YAML record.
  * **output** (*Path*) – Path of the output without the suffix of a writer.
  * **settings** ([*dict*](https://docs.python.org/3/builtins/stdtypes.html#dict)) – Overrides of the reader and writer settings for this part: its blocks `read` and
    `write`, without the forms of the writers.
  * **title** ([*TitleOutput*](#metaplasmos.config.params.TitleOutput) *|* *None*) – Title file of the part, or `None` without `title_output`.
  * **selection** ([*HeadingSelection*](conversion.md#metaplasmos.conversion.transforms.HeadingSelection) *|* *None*) – Heading of the source that the part keeps with its subtree, from the key `select`;
    `None` keeps the whole source.

<a id="metaplasmos.config.params.Part.source"></a>

#### source *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

<a id="metaplasmos.config.params.Part.output"></a>

#### output *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

<a id="metaplasmos.config.params.Part.settings"></a>

#### settings *: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)*

<a id="metaplasmos.config.params.Part.title"></a>

#### title *: [TitleOutput](#metaplasmos.config.params.TitleOutput) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="metaplasmos.config.params.Part.selection"></a>

#### selection *: [HeadingSelection](conversion.md#metaplasmos.conversion.transforms.HeadingSelection) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="metaplasmos.config.params.Part.from_dict"></a>

#### *classmethod* from_dict(part_dict, output_dir, \*, base_dir=None, forms=None, formats=('latex',))

Create a part from its entry in the list `parts` of a document.

* **Parameters:**
  * **part_dict** ([*dict*](https://docs.python.org/3/builtins/stdtypes.html#dict)) – Entry of the part in the specification.
  * **output_dir** (*Path*) – Output folder of the document.
  * **base_dir** (*Path* *|* *None*) – Folder of the specification, against which a relative source resolves.
  * **forms** (*Mapping* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* *Any* *]*  *|* *None*) – Forms of each writer that the document gives its parts, by writer and group, before
    the forms of the part override them.
  * **formats** ([*tuple*](https://docs.python.org/3/builtins/stdtypes.html#tuple) *[*[*OutputFormat*](conversion.md#metaplasmos.conversion.engine.OutputFormat) *,*  *...* *]*) – Writers of the document, whose title templates the part uses.
* **Returns:**
  Fully initialized part.
* **Return type:**
  [Part](#metaplasmos.config.params.Part)
* **Raises:**
  [**SpecValidationError**](#metaplasmos.config.exceptions.SpecValidationError) – If the entry holds an unknown key, lacks its source, writes an output path with
      the suffix of a writer, or declares a title file without a title template.

<a id="metaplasmos.config.params.DocumentParams"></a>

### *class* metaplasmos.config.params.DocumentParams(output_dir, parts, settings, formats, main_output, template_path, template_vars, bibliography, title, author, date, callout_title_font, callout_body_font, document_font)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One document of a spec: its parts, its settings, its metadata and its main file.

* **Parameters:**
  * **output_dir** (*Path*) – Output folder of the document, by default the output folder of the spec.
  * **parts** ([*List*](conversion.md#metaplasmos.conversion.nodes.List) *[*[*Part*](#metaplasmos.config.params.Part) *]*) – Parts of the document, in their order.
  * **settings** ([*dict*](https://docs.python.org/3/builtins/stdtypes.html#dict)) – Reader and writer settings of every part: the blocks `read` and `write` of the
    spec, overridden key by key by those of the document, without the forms of the writers.
  * **formats** ([*tuple*](https://docs.python.org/3/builtins/stdtypes.html#tuple) *[*[*OutputFormat*](conversion.md#metaplasmos.conversion.engine.OutputFormat) *,*  *...* *]*) – Writers of the document, from the key `format`, in their order; each writes every
    part.
  * **main_output** (*Path* *|* *None*) – Path of the main LaTeX file without its suffix; `None` without an assembly template.
  * **template_path** (*Path* *|* *None*) – Path to a LaTeX template file containing the {{content}} placeholder.
  * **template_vars** ([*dict*](https://docs.python.org/3/builtins/stdtypes.html#dict)) – Extra variables available to templates.
  * **bibliography** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Bibliography snippet inserted into templates.
  * **title** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Document title for templates.
  * **author** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Document author for templates.
  * **date** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Document date for templates.
  * **callout_title_font** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – LaTeX font command for callout titles (e.g. “sffamilybfseries”).
  * **callout_body_font** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – LaTeX font command for callout body text (e.g. “sffamily”).
  * **document_font** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – LaTeX command to set the default document font
    (e.g. “renewcommand{familydefault}{sfdefault}”).

<a id="metaplasmos.config.params.DocumentParams.output_dir"></a>

#### output_dir *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

<a id="metaplasmos.config.params.DocumentParams.parts"></a>

#### parts *: [List](https://docs.python.org/3/library/typing.html#typing.List)[[Part](#metaplasmos.config.params.Part)]*

<a id="metaplasmos.config.params.DocumentParams.settings"></a>

#### settings *: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)*

<a id="metaplasmos.config.params.DocumentParams.formats"></a>

#### formats *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Literal](https://docs.python.org/3/library/typing.html#typing.Literal)['latex', 'markdown'], ...]*

<a id="metaplasmos.config.params.DocumentParams.main_output"></a>

#### main_output *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="metaplasmos.config.params.DocumentParams.template_path"></a>

#### template_path *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="metaplasmos.config.params.DocumentParams.template_vars"></a>

#### template_vars *: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)*

<a id="metaplasmos.config.params.DocumentParams.bibliography"></a>

#### bibliography *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="metaplasmos.config.params.DocumentParams.title"></a>

#### title *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="metaplasmos.config.params.DocumentParams.author"></a>

#### author *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="metaplasmos.config.params.DocumentParams.date"></a>

#### date *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="metaplasmos.config.params.DocumentParams.callout_title_font"></a>

#### callout_title_font *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="metaplasmos.config.params.DocumentParams.callout_body_font"></a>

#### callout_body_font *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="metaplasmos.config.params.DocumentParams.document_font"></a>

#### document_font *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="metaplasmos.config.params.DocumentParams.from_dict"></a>

#### *classmethod* from_dict(document_dict, \*, output_dir, settings, forms, base_dir=None)

Create a document from its entry in the list `documents` of a spec.

* **Parameters:**
  * **document_dict** ([*dict*](https://docs.python.org/3/builtins/stdtypes.html#dict)) – Entry of the document in the specification.
  * **output_dir** (*Path*) – Output folder of the spec, which a document without `output_dir` takes.
  * **settings** ([*dict*](https://docs.python.org/3/builtins/stdtypes.html#dict)) – Blocks `read` and `write` of the spec, without the forms of the writers.
  * **forms** (*Mapping* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* *Any* *]*) – Forms of each writer at the spec level, by writer and group.
  * **base_dir** (*Path* *|* *None*) – Folder of the specification, against which a relative path resolves.
* **Returns:**
  Fully initialized document.
* **Return type:**
  [DocumentParams](#metaplasmos.config.params.DocumentParams)
* **Raises:**
  [**SpecValidationError**](#metaplasmos.config.exceptions.SpecValidationError) – If the entry holds an unknown key, lacks its list `parts`, holds a value of a
      wrong type, or names a main file without an assembly template.

<a id="metaplasmos.config.params.SpecParams"></a>

### *class* metaplasmos.config.params.SpecParams(output_dir, documents, base_dir=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Structured representation of a YAML specification file.

* **Parameters:**
  * **output_dir** (*Path*) – Output folder of the spec, which each document without its own takes.
  * **documents** ([*List*](conversion.md#metaplasmos.conversion.nodes.List) *[*[*DocumentParams*](#metaplasmos.config.params.DocumentParams) *]*) – Documents of the spec, in their order.
  * **base_dir** (*Path* *|* *None*) – Folder of the specification, against which a relative path of a setting resolves, such
    as a template of `read.records`; `None` keeps such a path as written.

<a id="metaplasmos.config.params.SpecParams.output_dir"></a>

#### output_dir *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

<a id="metaplasmos.config.params.SpecParams.documents"></a>

#### documents *: [List](https://docs.python.org/3/library/typing.html#typing.List)[[DocumentParams](#metaplasmos.config.params.DocumentParams)]*

<a id="metaplasmos.config.params.SpecParams.base_dir"></a>

#### base_dir *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="metaplasmos.config.params.SpecParams.from_spec"></a>

#### *classmethod* from_spec(spec, \*, base_dir=None)

Create a SpecParams object from a YAML specification.

* **Parameters:**
  * **spec** ([*dict*](https://docs.python.org/3/builtins/stdtypes.html#dict)) – Dictionary loaded from the YAML specification file.
  * **base_dir** (*Path* *|* *None*) – Folder of the specification.
* **Returns:**
  Fully initialized specification object.
* **Return type:**
  [SpecParams](#metaplasmos.config.params.SpecParams)
* **Raises:**
  [**SpecValidationError**](#metaplasmos.config.exceptions.SpecValidationError) – If the spec is of the former format, or holds an unknown key or an invalid value.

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
