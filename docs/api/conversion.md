<a id="conversion"></a>

# Conversion

<a id="module-metaplasmos.conversion.config"></a>

<a id="config"></a>

## Config

Settings of one conversion: the blocks `read` and `write` and the key `language`.

A specification, each of its documents and parts, and the configuration file of
`convert-file` share one schema:

```default
read:          # how the Markdown source is read into the document model
  headings: {anchor_level: 2}
write:
  latex:       # how the LaTeX writer writes the model
    headings: {commands: {1: chapter}}
language: fr   # selects the values of the wording slots of record templates
```

[`ConversionConfig`](#metaplasmos.conversion.config.ConversionConfig) holds both blocks; the reader receives [`ConversionConfig.read`](#metaplasmos.conversion.config.ConversionConfig.read)
and the LaTeX writer [`ConversionConfig.latex`](#metaplasmos.conversion.config.ConversionConfig.latex).

<a id="metaplasmos.conversion.config.WRITERS"></a>

### metaplasmos.conversion.config.WRITERS *= ('latex', 'markdown')*

Output formats that the block `write` admits, each with the settings of its writer.

<a id="metaplasmos.conversion.config.WHOLE_ENTRIES"></a>

### metaplasmos.conversion.config.WHOLE_ENTRIES *= (('read', 'records', 'templates', '\*'), ('read', 'records', 'wording', '\*', 'values_file'))*

Settings that a lower block replaces whole instead of merging key by key.

An entry of `read.records.templates` and a `values_file` of `read.records.wording` each
name one file, either as a path or as a package and a path. A merge key by key would join the
package of an inherited entry to the path of a lower one, and so read a file of the consumer
from the package of a producer.

<a id="metaplasmos.conversion.config.merge_settings"></a>

### metaplasmos.conversion.config.merge_settings(base, override)

Merge the settings of a lower level into those of a higher one.

Each key merges key by key, except the entries of [`WHOLE_ENTRIES`](#metaplasmos.conversion.config.WHOLE_ENTRIES), which the lower
block replaces whole.

### Examples

```pycon
>>> inherited = {"read": {"records": {"templates": {"x@1": {"package": "p", "path": "a"}}}}}
>>> merge_settings(inherited, {"read": {"records": {"templates": {"x@1": {"path": "b"}}}}})
{'read': {'records': {'templates': {'x@1': {'path': 'b'}}}}}
```

<a id="metaplasmos.conversion.config.ConversionConfig"></a>

### *class* metaplasmos.conversion.config.ConversionConfig(read=<factory>, latex=<factory>, markdown=<factory>, language=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Settings of the reader and of each writer.

### Examples

```pycon
>>> config = ConversionConfig.from_dict({"read": {"headings": {"anchor_level": 2}}})
>>> config.read.headings.anchor_level, config.latex.headings.fallback_command
(2, 'paragraph')
```

<a id="metaplasmos.conversion.config.ConversionConfig.read"></a>

#### read *: [ReadConfig](#metaplasmos.conversion.read_config.ReadConfig)*

<a id="metaplasmos.conversion.config.ConversionConfig.latex"></a>

#### latex *: [LaTeXConfig](#metaplasmos.conversion.latex_config.LaTeXConfig)*

<a id="metaplasmos.conversion.config.ConversionConfig.markdown"></a>

#### markdown *: [MarkdownConfig](#metaplasmos.conversion.markdown_config.MarkdownConfig)*

<a id="metaplasmos.conversion.config.ConversionConfig.language"></a>

#### language *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

Language tag of BCP 47 that selects the values of the wording slots, such as `fr`;
`None` prints the defaults of each template.

<a id="metaplasmos.conversion.config.ConversionConfig.from_dict"></a>

#### *classmethod* from_dict(data)

Read the blocks `read` and `write` and the key `language`.

An absent key keeps its default.

* **Raises:**
  * [**ValueError**](https://docs.python.org/3/builtins/exceptions.html#ValueError) – If a block holds an unknown key, such as the former block `conversion`.
  * [**TypeError**](https://docs.python.org/3/builtins/exceptions.html#TypeError) – If a value has the wrong type.

<a id="metaplasmos.conversion.config.ConversionConfig.to_dict"></a>

#### to_dict()

Write the settings as the plain values of the blocks `read` and `write`.

<a id="metaplasmos.conversion.config.ConversionConfig.with_overrides"></a>

#### with_overrides(overrides)

Return the settings where the overrides replace the current values, key by key.

<a id="module-metaplasmos.conversion.constants"></a>

<a id="constants"></a>

## Constants

Default constants for the metaplasmos Markdown-to-LaTeX conversion engine.

<a id="metaplasmos.conversion.constants.TAB_WIDTH"></a>

### metaplasmos.conversion.constants.TAB_WIDTH *: [int](https://docs.python.org/3/builtins/functions.html#int)* *= 4*

Number of spaces equivalent to one tab character.

<a id="metaplasmos.conversion.constants.DEFAULT_SECTION_COMMANDS"></a>

### metaplasmos.conversion.constants.DEFAULT_SECTION_COMMANDS *: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[int](https://docs.python.org/3/builtins/functions.html#int), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]* *= {1: 'section', 2: 'subsection', 3: 'subsubsection', 4: 'paragraph'}*

Mapping from relative heading level to LaTeX section command.

<a id="metaplasmos.conversion.constants.DEFAULT_TEXT_ESCAPE_MAP"></a>

### metaplasmos.conversion.constants.DEFAULT_TEXT_ESCAPE_MAP *: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]* *= {'#': '\\\\#', '%': '\\\\%', '&': '\\\\&'}*

Escape sequences for the special characters of literal text that raw TeX never needs.

The other special characters (backslash, braces, `$`, `_`, `^`, `~`) stay unescaped,
because prose written for LaTeX uses them in raw commands that the reader does not yet
delimit.

<a id="metaplasmos.conversion.constants.DEFAULT_LITERAL_ESCAPE_MAP"></a>

### metaplasmos.conversion.constants.DEFAULT_LITERAL_ESCAPE_MAP *: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]* *= {'#': '\\\\#', '$': '\\\\$', '%': '\\\\%', '&': '\\\\&', '\\\\': '\\\\textbackslash{}', '^': '\\\\textasciicircum{}', '_': '\\\\_', '{': '\\\\{', '}': '\\\\}', '~': '\\\\textasciitilde{}'}*

Escape sequences of the characters of literal text that the source escapes, such as `\_`.

An escaped character stands for itself in every output format, so the writer escapes every
special character of LaTeX in it.

<a id="metaplasmos.conversion.constants.DEFAULT_TEXTTT_ESCAPE_MAP"></a>

### metaplasmos.conversion.constants.DEFAULT_TEXTTT_ESCAPE_MAP *: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]* *= {'#': '\\\\#', '$': '\\\\$', '%': '\\\\%', '&': '\\\\&', '\\\\': '\\\\textbackslash{}', '^': '\\\\textasciicircum{}', '_': '\\\\_', '{': '\\\\{', '}': '\\\\}', '~': '\\\\textasciitilde{}'}*

Escape sequences for special characters inside  exttt{}.

<a id="metaplasmos.conversion.constants.DEFAULT_CHARACTER_NORMALIZATION"></a>

### metaplasmos.conversion.constants.DEFAULT_CHARACTER_NORMALIZATION *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)], ...]* *= (('’', "'"), ('≤', '\\\\leq'), ('≥', '\\\\geq'), ('œ', 'oe'), ('–', '-'))*

Replacement pairs for typographic character normalization.

<a id="metaplasmos.conversion.constants.DEFAULT_FIGURES_PDF_PATH"></a>

### metaplasmos.conversion.constants.DEFAULT_FIGURES_PDF_PATH *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '../figures-pdfs'*

Default path prefix for PDF figure includes.

<a id="metaplasmos.conversion.constants.DEFAULT_CALLOUT_ENV_TEMPLATE"></a>

### metaplasmos.conversion.constants.DEFAULT_CALLOUT_ENV_TEMPLATE *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '{type}box'*

Template used to build LaTeX environments from callout types.

<a id="metaplasmos.conversion.constants.DEFAULT_IMAGE_BLOCK_TEMPLATE"></a>

### metaplasmos.conversion.constants.DEFAULT_IMAGE_BLOCK_TEMPLATE *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\\\\\begin{{center}}\\\\n{include_command}[width={width}{unit}]{{{path_prefix}/{source}{path_suffix}}}\\\\n\\\\\\\\end{{center}}'*

Default LaTeX block template for image includes.

<a id="module-metaplasmos.conversion.engine"></a>

<a id="engine"></a>

## Engine

Conversion engine entry points.

<a id="metaplasmos.conversion.engine.OutputFormat"></a>

### metaplasmos.conversion.engine.OutputFormat

LaTeX, or Obsidian Markdown.

* **Type:**
  Output format of a conversion

alias of [`Literal`](https://docs.python.org/3/library/typing.html#typing.Literal)[‘latex’, ‘markdown’]

<a id="metaplasmos.conversion.engine.ConversionResult"></a>

### *class* metaplasmos.conversion.engine.ConversionResult(text, first_heading)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Body and first heading of one source, both written by one writer.

* **Parameters:**
  * **text** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Body of the source, written by the writer.
  * **first_heading** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Text of the first heading, written by the same writer; `None` without a heading.

<a id="metaplasmos.conversion.engine.ConversionResult.text"></a>

#### text *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="metaplasmos.conversion.engine.ConversionResult.first_heading"></a>

#### first_heading *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="metaplasmos.conversion.engine.MarkdownToLaTeXConverter"></a>

### *class* metaplasmos.conversion.engine.MarkdownToLaTeXConverter(parser=None, generator=None, config=None, transforms=None, transform_names=None, transform_registry=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Main converter orchestrating the transformation.

<a id="metaplasmos.conversion.engine.MarkdownToLaTeXConverter.convert_string"></a>

#### convert_string(source, overrides=None, to='latex', literals=(), selection=None)

Convert a Markdown string to LaTeX, or read and write it again as Markdown.

* **Parameters:**
  * **source** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Markdown source content.
  * **overrides** (*Mapping* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* [*object*](https://docs.python.org/3/builtins/functions.html#object) *]* *,* *optional*) – Partial conversion configuration overrides.
  * **to** ([*OutputFormat*](#metaplasmos.conversion.engine.OutputFormat)) – Output format: `"latex"`, or `"markdown"` for Obsidian Markdown.
  * **literals** (*Sequence* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *]*) – Values behind the markers of a rendered record, as
    [`RenderedRecord`](#metaplasmos.conversion.records.RenderedRecord) holds them; empty for a
    Markdown source.
  * **selection** ([*HeadingSelection*](#metaplasmos.conversion.transforms.HeadingSelection) *,* *optional*) – Heading that the conversion keeps with its subtree; `None` keeps the whole source.
* **Returns:**
  Converted text.
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)
* **Raises:**
  [**SelectionError**](#metaplasmos.conversion.exceptions.SelectionError) – If `selection` names no heading of the source, or more than one.

<a id="metaplasmos.conversion.engine.MarkdownToLaTeXConverter.convert_markdown"></a>

#### convert_markdown(source, overrides=None, literals=(), selection=None)

Read a Markdown source and write its model as Obsidian Markdown.

<a id="metaplasmos.conversion.engine.MarkdownToLaTeXConverter.convert_result"></a>

#### convert_result(source, overrides=None, literals=(), selection=None, \*, to='latex')

Convert a source once into its body and first heading, both written by one writer.

* **Parameters:**
  * **source** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Markdown source content.
  * **overrides** (*Mapping* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* [*object*](https://docs.python.org/3/builtins/functions.html#object) *]* *,* *optional*) – Partial conversion configuration overrides.
  * **literals** (*Sequence* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *]*) – Values behind the markers of a rendered record; empty for a Markdown source.
  * **selection** ([*HeadingSelection*](#metaplasmos.conversion.transforms.HeadingSelection) *,* *optional*) – Heading that the conversion keeps with its subtree; `None` keeps the whole source.
  * **to** ([*OutputFormat*](#metaplasmos.conversion.engine.OutputFormat)) – Writer of the body and of the first heading: `"latex"` or `"markdown"`.
* **Returns:**
  Body and first heading, written by the writer.
* **Return type:**
  [ConversionResult](#metaplasmos.conversion.engine.ConversionResult)
* **Raises:**
  [**SelectionError**](#metaplasmos.conversion.exceptions.SelectionError) – If `selection` names no heading of the source, or more than one.

<a id="metaplasmos.conversion.engine.convert_string"></a>

### metaplasmos.conversion.engine.convert_string(source, config=None, overrides=None)

Convenience helper for converting Markdown to LaTeX.

This is a thin wrapper that delegates to
[`MarkdownToLaTeXConverter.convert_string()`](#metaplasmos.conversion.engine.MarkdownToLaTeXConverter.convert_string), the single authoritative
conversion path.  Prefer `metaplasmos.api.convert_string` for new code.

<a id="module-metaplasmos.conversion.exceptions"></a>

<a id="exceptions"></a>

## Exceptions

Custom exception hierarchy for metaplasmos conversion errors.

<a id="metaplasmos.conversion.exceptions.MetaplasmosError"></a>

### *exception* metaplasmos.conversion.exceptions.MetaplasmosError(message, \*\*context)

Bases: [`Exception`](https://docs.python.org/3/builtins/exceptions.html#Exception)

Base exception for metaplasmos errors.

* **Parameters:**
  * **message** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Human-readable error description.
  * **\*\*context** (*Any*) – Additional context about the error (line number, content, etc.).

<a id="metaplasmos.conversion.exceptions.MetaplasmosError.context"></a>

#### context

Additional context passed to the exception.

* **Type:**
  [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), Any]

<a id="metaplasmos.conversion.exceptions.MetaplasmosError.exit_code"></a>

#### exit_code *: [int](https://docs.python.org/3/builtins/functions.html#int)* *= 1*

<a id="metaplasmos.conversion.exceptions.ConversionError"></a>

### *exception* metaplasmos.conversion.exceptions.ConversionError(message, \*\*context)

Bases: [`MetaplasmosError`](#metaplasmos.conversion.exceptions.MetaplasmosError)

Raised when conversion fails.

<a id="metaplasmos.conversion.exceptions.SelectionError"></a>

### *exception* metaplasmos.conversion.exceptions.SelectionError(message, \*\*context)

Bases: [`ConversionError`](#metaplasmos.conversion.exceptions.ConversionError)

Raised when the heading path of a part names no heading, or more than one.

<a id="metaplasmos.conversion.exceptions.RecordError"></a>

### *exception* metaplasmos.conversion.exceptions.RecordError(message, \*\*context)

Bases: [`ConversionError`](#metaplasmos.conversion.exceptions.ConversionError)

Raised when a record, its template or the rendering of the record fails.

<a id="metaplasmos.conversion.exceptions.TemplateNotFoundError"></a>

### *exception* metaplasmos.conversion.exceptions.TemplateNotFoundError(message, \*\*context)

Bases: [`RecordError`](#metaplasmos.conversion.exceptions.RecordError)

Raised when the file of a template, an imported file or a file of values is missing.

<a id="metaplasmos.conversion.exceptions.TemplateNotFoundError.exit_code"></a>

#### exit_code *: [int](https://docs.python.org/3/builtins/functions.html#int)* *= 2*

<a id="metaplasmos.conversion.exceptions.FileFormatError"></a>

### *exception* metaplasmos.conversion.exceptions.FileFormatError(message, \*\*context)

Bases: [`RecordError`](#metaplasmos.conversion.exceptions.RecordError)

Raised when a file of a format of Metaplasmos, such as a file of values, declares no format
or another format in its first key `_schema`, or breaks the structure of its format.

The exit status is 2, as the workspace command-line conventions fix for a wrong `_schema`.

<a id="metaplasmos.conversion.exceptions.FileFormatError.exit_code"></a>

#### exit_code *: [int](https://docs.python.org/3/builtins/functions.html#int)* *= 2*

<a id="metaplasmos.conversion.exceptions.PackageNotFoundError"></a>

### *exception* metaplasmos.conversion.exceptions.PackageNotFoundError(message, \*\*context)

Bases: [`RecordError`](#metaplasmos.conversion.exceptions.RecordError)

Raised when the package named for a template or a file of values is not installed.

<a id="metaplasmos.conversion.exceptions.PackageNotFoundError.exit_code"></a>

#### exit_code *: [int](https://docs.python.org/3/builtins/functions.html#int)* *= 3*

<a id="metaplasmos.conversion.exceptions.OverwriteError"></a>

### *exception* metaplasmos.conversion.exceptions.OverwriteError(message, \*\*context)

Bases: [`MetaplasmosError`](#metaplasmos.conversion.exceptions.MetaplasmosError)

Raised when an output would overwrite an input of the conversion, without `--force`.

An input, such as the Markdown source, the spec, the template or a conversion config, is not
derived by metaplasmos and cannot be regenerated, unlike a generated `.tex` file.

<a id="metaplasmos.conversion.exceptions.OverwriteError.exit_code"></a>

#### exit_code *: [int](https://docs.python.org/3/builtins/functions.html#int)* *= 2*

<a id="metaplasmos.conversion.exceptions.ParsingError"></a>

### *exception* metaplasmos.conversion.exceptions.ParsingError(message, \*\*context)

Bases: [`ConversionError`](#metaplasmos.conversion.exceptions.ConversionError)

Raised when parsing encounters invalid Markdown syntax.

* **Parameters:**
  * **message** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Description of the parsing failure.
  * **line** ([*int*](https://docs.python.org/3/builtins/functions.html#int) *,* *optional*) – Line number where the error occurred.
  * **content** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* *optional*) – The problematic content.

<a id="metaplasmos.conversion.exceptions.ParsingError.exit_code"></a>

#### exit_code *: [int](https://docs.python.org/3/builtins/functions.html#int)* *= 2*

<a id="metaplasmos.conversion.exceptions.InvalidCodeFenceError"></a>

### *exception* metaplasmos.conversion.exceptions.InvalidCodeFenceError(line, content)

Bases: [`ParsingError`](#metaplasmos.conversion.exceptions.ParsingError)

Raised when a code fence is malformed.

<a id="metaplasmos.conversion.exceptions.InvalidMathBlockError"></a>

### *exception* metaplasmos.conversion.exceptions.InvalidMathBlockError(line, content)

Bases: [`ParsingError`](#metaplasmos.conversion.exceptions.ParsingError)

Raised when a display-math block has no closing delimiter.

<a id="metaplasmos.conversion.exceptions.InvalidCalloutError"></a>

### *exception* metaplasmos.conversion.exceptions.InvalidCalloutError(line, content)

Bases: [`ParsingError`](#metaplasmos.conversion.exceptions.ParsingError)

Raised when a callout header is malformed.

<a id="metaplasmos.conversion.exceptions.InvalidHeadingError"></a>

### *exception* metaplasmos.conversion.exceptions.InvalidHeadingError(line, content)

Bases: [`ParsingError`](#metaplasmos.conversion.exceptions.ParsingError)

Raised when a heading line is malformed.

<a id="metaplasmos.conversion.exceptions.InvalidListError"></a>

### *exception* metaplasmos.conversion.exceptions.InvalidListError(line, content)

Bases: [`ParsingError`](#metaplasmos.conversion.exceptions.ParsingError)

Raised when a list structure is malformed.

<a id="metaplasmos.conversion.exceptions.InvalidImageError"></a>

### *exception* metaplasmos.conversion.exceptions.InvalidImageError(line, content)

Bases: [`ParsingError`](#metaplasmos.conversion.exceptions.ParsingError)

Raised when an image tag is malformed.

<a id="module-metaplasmos.conversion.generator"></a>

<a id="generator"></a>

## Generator

LaTeX writer of the document model.

<a id="metaplasmos.conversion.generator.LaTeXGenerator"></a>

### *class* metaplasmos.conversion.generator.LaTeXGenerator(config=None)

Bases: [`NodeVisitor`](#metaplasmos.conversion.nodes.NodeVisitor)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]

Write LaTeX from the nodes of the document model.

Literal text is escaped with the map `inline.text_escape_map`, then its typographic
characters are normalized with `inline.character_normalization`. Raw TeX is normalized
and never escaped, so that a command written in the source keeps working.

* **Parameters:**
  **config** ([*LaTeXConfig*](#metaplasmos.conversion.latex_config.LaTeXConfig) *,* *optional*) – Settings of the LaTeX writer, the block `write.latex` of a specification.

<a id="metaplasmos.conversion.generator.LaTeXGenerator.visit_document"></a>

#### visit_document(node)

Write the full document.

<a id="metaplasmos.conversion.generator.LaTeXGenerator.render_inlines"></a>

#### render_inlines(nodes)

Write a sequence of inline nodes, such as the title of a heading.

<a id="metaplasmos.conversion.generator.LaTeXGenerator.visit_section"></a>

#### visit_section(node)

Write a heading as a sectioning command, with its label when configured.

<a id="metaplasmos.conversion.generator.LaTeXGenerator.visit_paragraph"></a>

#### visit_paragraph(node)

Write a paragraph.

<a id="metaplasmos.conversion.generator.LaTeXGenerator.visit_list"></a>

#### visit_list(node)

Write a list as its configured environment.

<a id="metaplasmos.conversion.generator.LaTeXGenerator.visit_list_item"></a>

#### visit_list_item(node)

Write a list item as `\item`.

<a id="metaplasmos.conversion.generator.LaTeXGenerator.visit_block_quote"></a>

#### visit_block_quote(node)

Write a quotation in its configured environment.

<a id="metaplasmos.conversion.generator.LaTeXGenerator.visit_raw_block"></a>

#### visit_raw_block(node)

Write a raw TeX block as is; drop a block of another format.

<a id="metaplasmos.conversion.generator.LaTeXGenerator.visit_code_block"></a>

#### visit_code_block(node)

Write a code block in its configured environment.

<a id="metaplasmos.conversion.generator.LaTeXGenerator.visit_horizontal_rule"></a>

#### visit_horizontal_rule(node)

Write a horizontal rule.

<a id="metaplasmos.conversion.generator.LaTeXGenerator.visit_math_block"></a>

#### visit_math_block(node)

Write a display equation.

<a id="metaplasmos.conversion.generator.LaTeXGenerator.visit_callout"></a>

#### visit_callout(node)

Write a callout as the environment of its type.

<a id="metaplasmos.conversion.generator.LaTeXGenerator.visit_image"></a>

#### visit_image(node)

Write an image with the configured graphics block.

<a id="metaplasmos.conversion.generator.LaTeXGenerator.visit_table"></a>

#### visit_table(node)

Write a table in its configured environment.

<a id="metaplasmos.conversion.generator.LaTeXGenerator.visit_text"></a>

#### visit_text(node)

Write literal text, escaped and then normalized.

Text that the source escapes, such as `\_`, is escaped with every special character
of LaTeX; other text only with `inline.text_escape_map`.

<a id="metaplasmos.conversion.generator.LaTeXGenerator.visit_raw_inline"></a>

#### visit_raw_inline(node)

Write raw TeX as is, apart from its typographic characters; drop other formats.

<a id="metaplasmos.conversion.generator.LaTeXGenerator.visit_code"></a>

#### visit_code(node)

Write inline code with the configured command, escaped with the code map.

<a id="metaplasmos.conversion.generator.LaTeXGenerator.visit_math"></a>

#### visit_math(node)

Write an inline equation in the template, or a display equation as a display block.

An inline template without a placeholder precedes the equation.

<a id="metaplasmos.conversion.generator.LaTeXGenerator.visit_line_break"></a>

#### visit_line_break(node)

Write a line break with the configured command, followed by a space.

<a id="metaplasmos.conversion.generator.LaTeXGenerator.visit_strong"></a>

#### visit_strong(node)

Write strong emphasis with the configured command.

<a id="metaplasmos.conversion.generator.LaTeXGenerator.visit_emphasis"></a>

#### visit_emphasis(node)

Write emphasis with the configured command.

<a id="metaplasmos.conversion.generator.LaTeXGenerator.visit_marked_span"></a>

#### visit_marked_span(node)

Write a marked span in the template of its marker, or as a command argument.

<a id="metaplasmos.conversion.generator.LaTeXGenerator.visit_link"></a>

#### visit_link(node)

Write a link; a URL that starts with `#` refers to a heading of the document.

An embed keeps the `!` that the source writes before the link, as before the reader
recognized embeds.

<a id="metaplasmos.conversion.generator.LaTeXGenerator.visit_citation"></a>

#### visit_citation(node)

Write a citation group.

A group without any locator is written as one command. Otherwise each key has its own
command, and the commands are joined by the configured separator.

<a id="metaplasmos.conversion.generator.LaTeXGenerator.visit_cross_reference"></a>

#### visit_cross_reference(node)

Write a cross-reference to a full label.

<a id="metaplasmos.conversion.generator.LaTeXGenerator.visit_footnote"></a>

#### visit_footnote(node)

Write a footnote at its reference.

<a id="metaplasmos.conversion.generator.LaTeXGenerator.visit_wiki_link"></a>

#### visit_wiki_link(node)

Write a wiki link to the label derived from its target.

<a id="metaplasmos.conversion.generator.LaTeXGenerator.visit_quoted"></a>

#### visit_quoted(node)

Write a quotation with the configured template.

<a id="metaplasmos.conversion.generator.LaTeXGenerator.visit_lead_in"></a>

#### visit_lead_in(node)

Write the lead-in of a paragraph with the template of its terminator.

The terminator written in the source and the qualifier are written as literal text, since
a record supplies them from its data; without a terminator, the terminator is
`default_terminator`, which is LaTeX already.

<a id="module-metaplasmos.conversion.inline_parser"></a>

<a id="inline-parser"></a>

## Inline Parser

Reading of inline Markdown into inline nodes.

[`InlineParser`](#metaplasmos.conversion.inline_parser.InlineParser) reads the text of one block in two passes. The first pass takes the inline
regions that Merismos returns for the text: code spans, formulas, Markdown links and wikilinks.
The second pass reads the constructs that Merismos does not define, such as emphasis, citations
and footnotes, with rules applied one after the other in a fixed order.

Both passes replace what they read with markers that stand for nodes, so that each later rule
sees the remaining text in place. A construct that encloses content, such as emphasis or the
text of a link, writes an opening and a closing marker around that content, and the later rules
read the content between them. The markers are characters of the Unicode private use areas,
which no rule matches; a final pass builds the node tree from the markers and splits the
remaining text into literal text and raw TeX.

<a id="metaplasmos.conversion.inline_parser.RAW_TEX_ESCAPES"></a>

### metaplasmos.conversion.inline_parser.RAW_TEX_ESCAPES *= frozenset({'(', ')', ',', ':', ';', '[', '\\\\', ']'})*

the formula delimiters `\(`, `\)`, `\[` and
`\]`, the spaces `\,`, `\;` and `\:`, and the line break `\\`.

Obsidian reads these escapes as literal characters. A source written for LaTeX means the TeX
command, and Merismos reads the same regions in both cases, so the reader keeps the command.

* **Type:**
  Characters whose escape stays raw TeX

<a id="metaplasmos.conversion.inline_parser.INLINE_KINDS"></a>

### metaplasmos.conversion.inline_parser.INLINE_KINDS *= frozenset({'display-math', 'inline-code', 'inline-math', 'link'})*

Kinds of the Merismos regions that the inline reader takes; their child regions follow.

<a id="metaplasmos.conversion.inline_parser.InlineParser"></a>

### *class* metaplasmos.conversion.inline_parser.InlineParser(config=None, footnotes=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Read inline Markdown into inline nodes.

* **Parameters:**
  * **config** ([*ReadConfig*](#metaplasmos.conversion.read_config.ReadConfig) *,* *optional*) – Settings of the reader: the prefixes of cross-references, the markers of marked spans
    and the separators of the identifiers.
  * **footnotes** (*Mapping* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* [*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *]* *,* *optional*) – Text of each footnote definition by its key; a reference to a key without a
    definition stays literal text.

### Examples

```pycon
>>> InlineParser().parse("a **b** 50%")
[Text(text='a ', literal=False), Strong(children=[Text(text='b', literal=False)]), Text(text=' 50%', literal=False)]
```

<a id="metaplasmos.conversion.inline_parser.InlineParser.parse"></a>

#### parse(text)

Read a text as the inline content of one paragraph.

* **Parameters:**
  **text** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Inline Markdown, which may span several lines.
* **Returns:**
  Inline nodes in reading order.
* **Return type:**
  [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Inline](#metaplasmos.conversion.nodes.Inline)]

<a id="metaplasmos.conversion.inline_parser.InlineParser.parse_views"></a>

#### parse_views(views, regions)

Read the lines of one block, given the regions that Merismos returns for the source.

* **Parameters:**
  * **views** (*Sequence* *[**LineView* *]*) – Lines of the block, without their container prefixes, in order.
  * **regions** (*Sequence* *[**Region* *]*) – Regions of the source in the order of Merismos; the regions outside the lines and
    the regions of other kinds are ignored.
* **Returns:**
  Inline nodes in reading order.
* **Return type:**
  [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Inline](#metaplasmos.conversion.nodes.Inline)]

<a id="metaplasmos.conversion.inline_parser.InlineParser.wiki_link"></a>

#### wiki_link(target, alias, embed)

Build a wikilink, with the identifier derived from its target.

<a id="metaplasmos.conversion.inline_parser.InlineParser.heading_identifier"></a>

#### heading_identifier(text)

Derive the identifier of a heading or of a link to a heading from its text.

<a id="metaplasmos.conversion.inline_parser.decode_references"></a>

### metaplasmos.conversion.inline_parser.decode_references(text)

Replace each character reference of a text by its character.

### Examples

```pycon
>>> decode_references("&#91;a&#x5D; &amp; &unknown;")
'[a] & &unknown;'
```

<a id="module-metaplasmos.conversion.latex_assembly"></a>

<a id="latex-assembly"></a>

## LaTeX Assembly

Assembly of the main LaTeX file of a document: the group `write.latex.assembly`.

The main file inputs the part files of the document with `\input`, in the order of the
parts, inside a template whose `{{key}}` placeholders the renderer of
[`metaplasmos.pipeline.templates`](pipeline.md#module-metaplasmos.pipeline.templates) fills.

<a id="metaplasmos.conversion.latex_assembly.build_inputs"></a>

### metaplasmos.conversion.latex_assembly.build_inputs(part_outputs, \*, main_output)

Return one `\input{...}` line per part file, with its path relative to the main file.

### Examples

```pycon
>>> parts = [Path("out/a.tex"), Path("out/sub/b.tex")]
>>> print(build_inputs(parts, main_output=Path("out/main.tex")))
\input{a.tex}
\input{sub/b.tex}
```

<a id="metaplasmos.conversion.latex_assembly.LaTeXAssembly"></a>

### *class* metaplasmos.conversion.latex_assembly.LaTeXAssembly(template, template_vars=<factory>, bibliography='', document_font='\\\\renewcommand{\\\\familydefault}{\\\\sfdefault}', callout_title_font='\\\\sffamily\\\\bfseries', callout_body_font='\\\\sffamily')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Form of the main LaTeX file of a document.

* **Parameters:**
  * **template** (*Path*) – LaTeX template that contains the placeholder `{{content}}`.
  * **template_vars** (*Mapping* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* [*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *]*) – Further placeholders of the template, by name.
  * **bibliography** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Text of the placeholder `{{bibliography}}`.
  * **document_font** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Command of the placeholder `{{document_font}}`.
  * **callout_title_font** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Font command of the titles of callouts, in the placeholder `{{callout_title_font}}`.
  * **callout_body_font** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Font command of the bodies of callouts, in the placeholder `{{callout_body_font}}`.

<a id="metaplasmos.conversion.latex_assembly.LaTeXAssembly.template"></a>

#### template *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

<a id="metaplasmos.conversion.latex_assembly.LaTeXAssembly.template_vars"></a>

#### template_vars *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

<a id="metaplasmos.conversion.latex_assembly.LaTeXAssembly.bibliography"></a>

#### bibliography *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= ''*

<a id="metaplasmos.conversion.latex_assembly.LaTeXAssembly.document_font"></a>

#### document_font *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\renewcommand{\\\\familydefault}{\\\\sfdefault}'*

<a id="metaplasmos.conversion.latex_assembly.LaTeXAssembly.callout_title_font"></a>

#### callout_title_font *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\sffamily\\\\bfseries'*

<a id="metaplasmos.conversion.latex_assembly.LaTeXAssembly.callout_body_font"></a>

#### callout_body_font *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\sffamily'*

<a id="metaplasmos.conversion.latex_assembly.LaTeXAssembly.values"></a>

#### values(metadata)

Return the value of each placeholder other than `{{content}}`.

The title, the author and the date are wrapped in braces, as the arguments of
`\title`, `\author` and `\date` require; an absent value gives an empty text.

<a id="metaplasmos.conversion.latex_assembly.LaTeXAssembly.render"></a>

#### render(part_outputs, main_output, metadata)

Render the main file that inputs the part files, without writing it.

<a id="module-metaplasmos.conversion.latex_config"></a>

<a id="latex-config"></a>

## LaTeX Config

Settings of the LaTeX writer: the block `write.latex` of a specification.

Each group of [`LaTeXConfig`](#metaplasmos.conversion.latex_config.LaTeXConfig) fixes the LaTeX that the writer produces for one kind of
node, such as the command of a heading level or the template of a citation. The settings that
change how the source is read live in [`metaplasmos.conversion.read_config`](#module-metaplasmos.conversion.read_config).

<a id="metaplasmos.conversion.latex_config.TemplateEntry"></a>

### metaplasmos.conversion.latex_config.TemplateEntry

Key of a template within its group, the template or `None`, and the fields it may hold.

alias of [`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), str | None, [`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), …]]

<a id="metaplasmos.conversion.latex_config.HeadingEnvironment"></a>

### *class* metaplasmos.conversion.latex_config.HeadingEnvironment(environment, title_template=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

LaTeX environment that replaces one heading and encloses the content under it.

* **Parameters:**
  * **environment** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Name of the LaTeX environment.
  * **title_template** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Template of the argument that passes the heading text to the environment, such as
    `"[{title}]"` for an optional argument. `{title}` stands for the converted heading.
    `None` opens the environment without an argument.

### Examples

```pycon
>>> HeadingEnvironment("summarybox", "[{title}]").begin("Overview")
'\\begin{summarybox}[Overview]'
>>> HeadingEnvironment("abstract").begin("Abstract")
'\\begin{abstract}'
```

<a id="metaplasmos.conversion.latex_config.HeadingEnvironment.environment"></a>

#### environment *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="metaplasmos.conversion.latex_config.HeadingEnvironment.title_template"></a>

#### title_template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

<a id="metaplasmos.conversion.latex_config.HeadingEnvironment.begin"></a>

#### begin(title)

Return the command that opens the environment for a converted heading text.

<a id="metaplasmos.conversion.latex_config.HeadingEnvironment.end"></a>

#### end()

Return the command that closes the environment.

<a id="metaplasmos.conversion.latex_config.HeadingEnvironment.to_value"></a>

#### to_value()

Return the spec value of the environment: its name alone when it takes no title.

<a id="metaplasmos.conversion.latex_config.HeadingConfig"></a>

### *class* metaplasmos.conversion.latex_config.HeadingConfig(commands=<factory>, fallback_command='paragraph', environments=<factory>)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Sectioning commands of the heading levels, and the environments that replace headings.

The level of a heading is relative to the anchor of the reader: level 1 is the top section.

<a id="metaplasmos.conversion.latex_config.HeadingConfig.commands"></a>

#### commands *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[int](https://docs.python.org/3/builtins/functions.html#int), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

<a id="metaplasmos.conversion.latex_config.HeadingConfig.fallback_command"></a>

#### fallback_command *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'paragraph'*

<a id="metaplasmos.conversion.latex_config.HeadingConfig.environments"></a>

#### environments *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [HeadingEnvironment](#metaplasmos.conversion.latex_config.HeadingEnvironment)]*

<a id="metaplasmos.conversion.latex_config.HeadingConfig.resolve_command"></a>

#### resolve_command(level)

Return the sectioning command of a heading level.

<a id="metaplasmos.conversion.latex_config.HeadingConfig.resolve_environment"></a>

#### resolve_environment(title)

Return the environment mapped to a heading text, or `None` for a plain heading.

<a id="metaplasmos.conversion.latex_config.HeadingConfig.templates"></a>

#### templates()

Yield the title template of each environment, which receives `{title}`.

<a id="metaplasmos.conversion.latex_config.InlineConfig"></a>

### *class* metaplasmos.conversion.latex_config.InlineConfig(bold_command='textbf', italic_command='textit', code_command='texttt', line_break_command='newline', inline_math_template='${content}$', marked_spans=<factory>, texttt_escape_map=<factory>, text_escape_map=<factory>, character_normalization=(('’', "'"), ('≤', '\\\\leq'), ('≥', '\\\\geq'), ('œ', 'oe'), ('–', '-')), quotation_template="\`\`{text}''")

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Commands and templates of inline content, and the escaping of literal text.

<a id="metaplasmos.conversion.latex_config.InlineConfig.bold_command"></a>

#### bold_command *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'textbf'*

<a id="metaplasmos.conversion.latex_config.InlineConfig.italic_command"></a>

#### italic_command *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'textit'*

<a id="metaplasmos.conversion.latex_config.InlineConfig.code_command"></a>

#### code_command *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'texttt'*

<a id="metaplasmos.conversion.latex_config.InlineConfig.line_break_command"></a>

#### line_break_command *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'newline'*

<a id="metaplasmos.conversion.latex_config.InlineConfig.inline_math_template"></a>

#### inline_math_template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '${content}$'*

<a id="metaplasmos.conversion.latex_config.InlineConfig.marked_spans"></a>

#### marked_spans *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

<a id="metaplasmos.conversion.latex_config.InlineConfig.texttt_escape_map"></a>

#### texttt_escape_map *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

<a id="metaplasmos.conversion.latex_config.InlineConfig.text_escape_map"></a>

#### text_escape_map *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

<a id="metaplasmos.conversion.latex_config.InlineConfig.character_normalization"></a>

#### character_normalization *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)], ...]* *= (('’', "'"), ('≤', '\\\\leq'), ('≥', '\\\\geq'), ('œ', 'oe'), ('–', '-'))*

<a id="metaplasmos.conversion.latex_config.InlineConfig.quotation_template"></a>

#### quotation_template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= "\`\`{text}''"*

<a id="metaplasmos.conversion.latex_config.InlineConfig.templates"></a>

#### templates()

Yield the templates of inline math, of each marked span and of quotations.

The writer passes the same text as `{content}` and `{text}` to inline math and to a
marked span; a marked span without a field names a command.

<a id="metaplasmos.conversion.latex_config.ParagraphConfig"></a>

### *class* metaplasmos.conversion.latex_config.ParagraphConfig(lead_in_template='\\\\textbf{{{label}{terminator}}} ', qualified_lead_in_template='\\\\textbf{{{label}{terminator}}} ({qualifier}) ', default_terminator='.', terminator_templates=<factory>, qualified_terminator_templates=<factory>)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Templates of the lead-in that opens a paragraph.

`{label}` stands for the label, `{qualifier}` for its qualifier, and `{terminator}`
for the mark that ends the label as written, or `default_terminator` when the source writes
none. The defaults print the strong label with its terminator, so that reading the lead-ins
changes no output by itself. `terminator_templates` and `qualified_terminator_templates`
map a terminator, as written or `default_terminator`, to the template of its lead-ins; a
terminator absent from them takes `lead_in_template` or `qualified_lead_in_template`.

<a id="metaplasmos.conversion.latex_config.ParagraphConfig.lead_in_template"></a>

#### lead_in_template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\textbf{{{label}{terminator}}} '*

<a id="metaplasmos.conversion.latex_config.ParagraphConfig.qualified_lead_in_template"></a>

#### qualified_lead_in_template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\textbf{{{label}{terminator}}} ({qualifier}) '*

<a id="metaplasmos.conversion.latex_config.ParagraphConfig.default_terminator"></a>

#### default_terminator *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '.'*

<a id="metaplasmos.conversion.latex_config.ParagraphConfig.terminator_templates"></a>

#### terminator_templates *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

<a id="metaplasmos.conversion.latex_config.ParagraphConfig.qualified_terminator_templates"></a>

#### qualified_terminator_templates *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

<a id="metaplasmos.conversion.latex_config.ParagraphConfig.templates"></a>

#### templates()

Yield the lead-in templates; a qualified template also receives `{qualifier}`.

<a id="metaplasmos.conversion.latex_config.ParagraphConfig.template_for"></a>

#### template_for(terminator, qualified)

Return the template of a lead-in from its terminator, as written or the default.

<a id="metaplasmos.conversion.latex_config.LinkConfig"></a>

### *class* metaplasmos.conversion.latex_config.LinkConfig(external_link_template='\\\\href{{{url}}}{{{text}}}', url_only_template='\\\\url{{{url}}}', autolink_template='\\\\url{{{url}}}', internal_ref_template='\\\\ref{{{label}}}')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Templates of Markdown links.

<a id="metaplasmos.conversion.latex_config.LinkConfig.external_link_template"></a>

#### external_link_template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\href{{{url}}}{{{text}}}'*

<a id="metaplasmos.conversion.latex_config.LinkConfig.url_only_template"></a>

#### url_only_template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\url{{{url}}}'*

<a id="metaplasmos.conversion.latex_config.LinkConfig.autolink_template"></a>

#### autolink_template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\url{{{url}}}'*

<a id="metaplasmos.conversion.latex_config.LinkConfig.internal_ref_template"></a>

#### internal_ref_template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\ref{{{label}}}'*

<a id="metaplasmos.conversion.latex_config.LinkConfig.templates"></a>

#### templates()

Yield the link templates: `{url}` and `{text}`, `{url}`, or `{label}`.

<a id="metaplasmos.conversion.latex_config.LinkConfig.format_external"></a>

#### format_external(url, text)

Render a link to a URL under a link text.

<a id="metaplasmos.conversion.latex_config.LinkConfig.format_url_only"></a>

#### format_url_only(url)

Render a link whose text is its URL.

<a id="metaplasmos.conversion.latex_config.LinkConfig.format_autolink"></a>

#### format_autolink(url)

Render a URL written between angle brackets.

<a id="metaplasmos.conversion.latex_config.LinkConfig.format_internal"></a>

#### format_internal(label)

Render a reference to a label of the document.

<a id="metaplasmos.conversion.latex_config.CrossReferenceConfig"></a>

### *class* metaplasmos.conversion.latex_config.CrossReferenceConfig(template='\\\\ref{{{label}}}')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Template of a cross-reference to a full label.

<a id="metaplasmos.conversion.latex_config.CrossReferenceConfig.template"></a>

#### template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\ref{{{label}}}'*

<a id="metaplasmos.conversion.latex_config.CrossReferenceConfig.templates"></a>

#### templates()

Yield the template, which receives `{label}`.

<a id="metaplasmos.conversion.latex_config.CrossReferenceConfig.format"></a>

#### format(label)

Render one full target label, including its prefix.

<a id="metaplasmos.conversion.latex_config.CitationConfig"></a>

### *class* metaplasmos.conversion.latex_config.CitationConfig(cite_template='\\\\cite{{{keys}}}', cite_with_locator_template='\\\\cite[{locator}]{{{keys}}}', separator=',', multi_cite_separator=' ')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Templates of citations.

<a id="metaplasmos.conversion.latex_config.CitationConfig.cite_template"></a>

#### cite_template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\cite{{{keys}}}'*

<a id="metaplasmos.conversion.latex_config.CitationConfig.cite_with_locator_template"></a>

#### cite_with_locator_template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\cite[{locator}]{{{keys}}}'*

<a id="metaplasmos.conversion.latex_config.CitationConfig.separator"></a>

#### separator *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= ','*

<a id="metaplasmos.conversion.latex_config.CitationConfig.multi_cite_separator"></a>

#### multi_cite_separator *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= ' '*

<a id="metaplasmos.conversion.latex_config.CitationConfig.templates"></a>

#### templates()

Yield the citation templates: `{keys}`, and `{locator}` with a locator.

<a id="metaplasmos.conversion.latex_config.CitationConfig.format_citation"></a>

#### format_citation(keys)

Render one citation of several keys, joined by the separator.

<a id="metaplasmos.conversion.latex_config.CitationConfig.format_citation_with_locator"></a>

#### format_citation_with_locator(keys, locator)

Render one citation of several keys with a locator, such as a page.

<a id="metaplasmos.conversion.latex_config.FootnoteConfig"></a>

### *class* metaplasmos.conversion.latex_config.FootnoteConfig(footnote_template='\\\\footnote{{{text}}}')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Template of a footnote.

<a id="metaplasmos.conversion.latex_config.FootnoteConfig.footnote_template"></a>

#### footnote_template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\footnote{{{text}}}'*

<a id="metaplasmos.conversion.latex_config.FootnoteConfig.templates"></a>

#### templates()

Yield the footnote template, which receives `{text}`.

<a id="metaplasmos.conversion.latex_config.FootnoteConfig.format_footnote"></a>

#### format_footnote(text)

Render the text of a footnote at the place of its reference.

<a id="metaplasmos.conversion.latex_config.ImageConfig"></a>

### *class* metaplasmos.conversion.latex_config.ImageConfig(path_prefix='../figures-pdfs', path_suffix='.pdf', width_unit='\\\\htmlpx', include_command='\\\\includegraphics', block_template='\\\\\\\\begin{{center}}\\\\n{include_command}[width={width}{unit}]{{{path_prefix}/{source}{path_suffix}}}\\\\n\\\\\\\\end{{center}}', base_dir=None, validate_paths=False)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Graphics block of an image, and the check that the included file exists.

<a id="metaplasmos.conversion.latex_config.ImageConfig.path_prefix"></a>

#### path_prefix *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '../figures-pdfs'*

<a id="metaplasmos.conversion.latex_config.ImageConfig.path_suffix"></a>

#### path_suffix *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '.pdf'*

<a id="metaplasmos.conversion.latex_config.ImageConfig.width_unit"></a>

#### width_unit *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\htmlpx'*

<a id="metaplasmos.conversion.latex_config.ImageConfig.include_command"></a>

#### include_command *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\includegraphics'*

<a id="metaplasmos.conversion.latex_config.ImageConfig.block_template"></a>

#### block_template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\\\\\begin{{center}}\\\\n{include_command}[width={width}{unit}]{{{path_prefix}/{source}{path_suffix}}}\\\\n\\\\\\\\end{{center}}'*

<a id="metaplasmos.conversion.latex_config.ImageConfig.base_dir"></a>

#### base_dir *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

<a id="metaplasmos.conversion.latex_config.ImageConfig.validate_paths"></a>

#### validate_paths *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= False*

<a id="metaplasmos.conversion.latex_config.ImageConfig.templates"></a>

#### templates()

Yield the block template, with the fields that [`format_block()`](#metaplasmos.conversion.latex_config.ImageConfig.format_block) passes.

<a id="metaplasmos.conversion.latex_config.ImageConfig.format_block"></a>

#### format_block(source_path, width_px)

Render an image, and warn if the paths are validated and the file does not exist.

* **Parameters:**
  * **source_path** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Path of the image, without the prefix and the suffix of the configuration.
  * **width_px** ([*int*](https://docs.python.org/3/builtins/functions.html#int)) – Width of the image, in pixels.
* **Returns:**
  LaTeX block that includes the image.
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)

<a id="metaplasmos.conversion.latex_config.ListConfig"></a>

### *class* metaplasmos.conversion.latex_config.ListConfig(unordered_environment='itemize', ordered_environment='enumerate')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Environments of lists.

<a id="metaplasmos.conversion.latex_config.ListConfig.unordered_environment"></a>

#### unordered_environment *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'itemize'*

<a id="metaplasmos.conversion.latex_config.ListConfig.ordered_environment"></a>

#### ordered_environment *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'enumerate'*

<a id="metaplasmos.conversion.latex_config.CodeBlockConfig"></a>

### *class* metaplasmos.conversion.latex_config.CodeBlockConfig(environment='lstlisting', options_template=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Environment of code blocks.

<a id="metaplasmos.conversion.latex_config.CodeBlockConfig.environment"></a>

#### environment *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'lstlisting'*

<a id="metaplasmos.conversion.latex_config.CodeBlockConfig.options_template"></a>

#### options_template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

<a id="metaplasmos.conversion.latex_config.CodeBlockConfig.templates"></a>

#### templates()

Yield the options template, which receives `{language}`.

<a id="metaplasmos.conversion.latex_config.CodeBlockConfig.begin"></a>

#### begin(language)

Open the environment of a code block, with the options that the language fills.

<a id="metaplasmos.conversion.latex_config.CodeBlockConfig.end"></a>

#### end()

Close the environment of a code block.

<a id="metaplasmos.conversion.latex_config.HorizontalRuleConfig"></a>

### *class* metaplasmos.conversion.latex_config.HorizontalRuleConfig(template='\\\\hrule')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Command of a horizontal rule.

<a id="metaplasmos.conversion.latex_config.HorizontalRuleConfig.template"></a>

#### template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\hrule'*

<a id="metaplasmos.conversion.latex_config.HorizontalRuleConfig.render"></a>

#### render()

Return the LaTeX command of a horizontal rule.

<a id="metaplasmos.conversion.latex_config.CalloutConfig"></a>

### *class* metaplasmos.conversion.latex_config.CalloutConfig(environment_map=<factory>, default_environment_template='{type}box', title_template='[{title}]', type_normalization='lower')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Environments of callouts, selected by the type of each callout.

<a id="metaplasmos.conversion.latex_config.CalloutConfig.environment_map"></a>

#### environment_map *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

<a id="metaplasmos.conversion.latex_config.CalloutConfig.default_environment_template"></a>

#### default_environment_template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '{type}box'*

<a id="metaplasmos.conversion.latex_config.CalloutConfig.title_template"></a>

#### title_template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= '[{title}]'*

<a id="metaplasmos.conversion.latex_config.CalloutConfig.type_normalization"></a>

#### type_normalization *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'lower'*

<a id="metaplasmos.conversion.latex_config.CalloutConfig.templates"></a>

#### templates()

Yield the environment template, with `{type}`, and the title template.

<a id="metaplasmos.conversion.latex_config.CalloutConfig.normalize_type"></a>

#### normalize_type(callout_type)

Change the case of a callout type as the configuration requires.

<a id="metaplasmos.conversion.latex_config.CalloutConfig.resolve_environment"></a>

#### resolve_environment(callout_type)

Resolve a callout type to its LaTeX environment.

The map is read with the normalized type, then with the type as written. A type absent
from the map takes the default template.

<a id="metaplasmos.conversion.latex_config.QuotationConfig"></a>

### *class* metaplasmos.conversion.latex_config.QuotationConfig(environment='quote')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Environment of a quotation that is not a callout.

<a id="metaplasmos.conversion.latex_config.QuotationConfig.environment"></a>

#### environment *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'quote'*

<a id="metaplasmos.conversion.latex_config.TableConfig"></a>

### *class* metaplasmos.conversion.latex_config.TableConfig(environment='tabular', include_hlines=True, multicolumn_align='c', multirow_command='multirow')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Environment and spanning commands of tables.

<a id="metaplasmos.conversion.latex_config.TableConfig.environment"></a>

#### environment *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'tabular'*

<a id="metaplasmos.conversion.latex_config.TableConfig.include_hlines"></a>

#### include_hlines *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= True*

<a id="metaplasmos.conversion.latex_config.TableConfig.multicolumn_align"></a>

#### multicolumn_align *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'c'*

<a id="metaplasmos.conversion.latex_config.TableConfig.multirow_command"></a>

#### multirow_command *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'multirow'*

<a id="metaplasmos.conversion.latex_config.MathConfig"></a>

### *class* metaplasmos.conversion.latex_config.MathConfig(block_style='dollars', label_template='\\\\label{{{label}}}')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Writing of display equations.

<a id="metaplasmos.conversion.latex_config.MathConfig.block_style"></a>

#### block_style *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'dollars'*

<a id="metaplasmos.conversion.latex_config.MathConfig.label_template"></a>

#### label_template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\label{{{label}}}'*

<a id="metaplasmos.conversion.latex_config.MathConfig.templates"></a>

#### templates()

Yield the label template, which receives `{label}`.

<a id="metaplasmos.conversion.latex_config.MathConfig.format_block"></a>

#### format_block(content, label=None)

Render a display equation, in a numbered environment if it has a label.

<a id="metaplasmos.conversion.latex_config.LabelConfig"></a>

### *class* metaplasmos.conversion.latex_config.LabelConfig(auto_label_headings=False, label_template='\\\\label{{{label}}}', label_prefix='')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Labels written after headings.

The label of a heading is `label_prefix` followed by the identifier that the reader
derives from the heading; the prefix carries its own separator, such as `sec-`.

<a id="metaplasmos.conversion.latex_config.LabelConfig.auto_label_headings"></a>

#### auto_label_headings *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= False*

<a id="metaplasmos.conversion.latex_config.LabelConfig.label_template"></a>

#### label_template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\label{{{label}}}'*

<a id="metaplasmos.conversion.latex_config.LabelConfig.label_prefix"></a>

#### label_prefix *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= ''*

<a id="metaplasmos.conversion.latex_config.LabelConfig.templates"></a>

#### templates()

Yield the label template, which receives `{label}`.

<a id="metaplasmos.conversion.latex_config.LabelConfig.label"></a>

#### label(identifier)

Return the label of an identifier.

<a id="metaplasmos.conversion.latex_config.WikiLinkConfig"></a>

### *class* metaplasmos.conversion.latex_config.WikiLinkConfig(link_template='\\\\ref{{{label}}}', alias_template='\\\\ref{{{label}}}')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Templates of wiki links, which receive the identifier of the target.

<a id="metaplasmos.conversion.latex_config.WikiLinkConfig.link_template"></a>

#### link_template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\ref{{{label}}}'*

<a id="metaplasmos.conversion.latex_config.WikiLinkConfig.alias_template"></a>

#### alias_template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '\\\\ref{{{label}}}'*

<a id="metaplasmos.conversion.latex_config.WikiLinkConfig.templates"></a>

#### templates()

Yield the link and alias templates, which receive `{label}`.

<a id="metaplasmos.conversion.latex_config.WikiLinkConfig.format_link"></a>

#### format_link(label)

Render a wiki link without an alias.

<a id="metaplasmos.conversion.latex_config.WikiLinkConfig.format_alias"></a>

#### format_alias(label, \_alias)

Render a wiki link with an alias, which the template does not receive.

<a id="metaplasmos.conversion.latex_config.Substitution"></a>

### *class* metaplasmos.conversion.latex_config.Substitution(pattern, replacement)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Regular-expression substitution applied to the LaTeX of a document.

<a id="metaplasmos.conversion.latex_config.Substitution.pattern"></a>

#### pattern *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="metaplasmos.conversion.latex_config.Substitution.replacement"></a>

#### replacement *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="metaplasmos.conversion.latex_config.LaTeXConfig"></a>

### *class* metaplasmos.conversion.latex_config.LaTeXConfig(headings=<factory>, inline=<factory>, paragraphs=<factory>, links=<factory>, cross_references=<factory>, citations=<factory>, footnotes=<factory>, images=<factory>, lists=<factory>, code_blocks=<factory>, horizontal_rule=<factory>, callouts=<factory>, quotations=<factory>, tables=<factory>, math=<factory>, labels=<factory>, wiki_links=<factory>, substitutions=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Settings of the LaTeX writer, one group per kind of node, and the final substitutions.

* **Raises:**
  [**ValueError**](https://docs.python.org/3/builtins/exceptions.html#ValueError) – If a template holds a field that its writer does not pass, or is not a valid template.
      The error names the key, such as `write.latex.footnotes.footnote_template`.

<a id="metaplasmos.conversion.latex_config.LaTeXConfig.headings"></a>

#### headings *: [HeadingConfig](#metaplasmos.conversion.latex_config.HeadingConfig)*

<a id="metaplasmos.conversion.latex_config.LaTeXConfig.inline"></a>

#### inline *: [InlineConfig](#metaplasmos.conversion.latex_config.InlineConfig)*

<a id="metaplasmos.conversion.latex_config.LaTeXConfig.paragraphs"></a>

#### paragraphs *: [ParagraphConfig](#metaplasmos.conversion.latex_config.ParagraphConfig)*

<a id="metaplasmos.conversion.latex_config.LaTeXConfig.links"></a>

#### links *: [LinkConfig](#metaplasmos.conversion.latex_config.LinkConfig)*

<a id="metaplasmos.conversion.latex_config.LaTeXConfig.cross_references"></a>

#### cross_references *: [CrossReferenceConfig](#metaplasmos.conversion.latex_config.CrossReferenceConfig)*

<a id="metaplasmos.conversion.latex_config.LaTeXConfig.citations"></a>

#### citations *: [CitationConfig](#metaplasmos.conversion.latex_config.CitationConfig)*

<a id="metaplasmos.conversion.latex_config.LaTeXConfig.footnotes"></a>

#### footnotes *: [FootnoteConfig](#metaplasmos.conversion.latex_config.FootnoteConfig)*

<a id="metaplasmos.conversion.latex_config.LaTeXConfig.images"></a>

#### images *: [ImageConfig](#metaplasmos.conversion.latex_config.ImageConfig)*

<a id="metaplasmos.conversion.latex_config.LaTeXConfig.lists"></a>

#### lists *: [ListConfig](#metaplasmos.conversion.latex_config.ListConfig)*

<a id="metaplasmos.conversion.latex_config.LaTeXConfig.code_blocks"></a>

#### code_blocks *: [CodeBlockConfig](#metaplasmos.conversion.latex_config.CodeBlockConfig)*

<a id="metaplasmos.conversion.latex_config.LaTeXConfig.horizontal_rule"></a>

#### horizontal_rule *: [HorizontalRuleConfig](#metaplasmos.conversion.latex_config.HorizontalRuleConfig)*

<a id="metaplasmos.conversion.latex_config.LaTeXConfig.callouts"></a>

#### callouts *: [CalloutConfig](#metaplasmos.conversion.latex_config.CalloutConfig)*

<a id="metaplasmos.conversion.latex_config.LaTeXConfig.quotations"></a>

#### quotations *: [QuotationConfig](#metaplasmos.conversion.latex_config.QuotationConfig)*

<a id="metaplasmos.conversion.latex_config.LaTeXConfig.tables"></a>

#### tables *: [TableConfig](#metaplasmos.conversion.latex_config.TableConfig)*

<a id="metaplasmos.conversion.latex_config.LaTeXConfig.math"></a>

#### math *: [MathConfig](#metaplasmos.conversion.latex_config.MathConfig)*

<a id="metaplasmos.conversion.latex_config.LaTeXConfig.labels"></a>

#### labels *: [LabelConfig](#metaplasmos.conversion.latex_config.LabelConfig)*

<a id="metaplasmos.conversion.latex_config.LaTeXConfig.wiki_links"></a>

#### wiki_links *: [WikiLinkConfig](#metaplasmos.conversion.latex_config.WikiLinkConfig)*

<a id="metaplasmos.conversion.latex_config.LaTeXConfig.substitutions"></a>

#### substitutions *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Substitution](#metaplasmos.conversion.latex_config.Substitution), ...]* *= ()*

<a id="metaplasmos.conversion.latex_config.LaTeXConfig.from_dict"></a>

#### *classmethod* from_dict(data, context='write.latex')

Read the block `write.latex`, where an absent key keeps its default.

* **Raises:**
  * [**ValueError**](https://docs.python.org/3/builtins/exceptions.html#ValueError) – If the block holds an unknown key, an invalid substitution pattern, or a template
        with a field that its writer does not pass.
  * [**TypeError**](https://docs.python.org/3/builtins/exceptions.html#TypeError) – If a value has the wrong type.

<a id="metaplasmos.conversion.latex_config.LaTeXConfig.to_dict"></a>

#### to_dict()

Write the settings as the plain values of the block `write.latex`.

<a id="module-metaplasmos.conversion.labels"></a>

<a id="labels"></a>

## Labels

Label normalization helpers.

<a id="metaplasmos.conversion.labels.slugify"></a>

### metaplasmos.conversion.labels.slugify(text, separator='-')

Normalize a text into a label.

* **Parameters:**
  * **text** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Text to normalize, such as the title of a heading.
  * **separator** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Character that replaces each run of non-alphanumeric characters.
* **Returns:**
  Text in lower case, without a separator at either end.
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)

<a id="module-metaplasmos.conversion.markdown_assembly"></a>

<a id="markdown-assembly"></a>

## Markdown Assembly

Assembly of the main Markdown note of a document: the group `write.markdown.assembly`.

The main note embeds the part files of the document, in the order of the parts, inside a
template whose `{{key}}` placeholders the renderer of [`metaplasmos.pipeline.templates`](pipeline.md#module-metaplasmos.pipeline.templates)
fills. Each embed is a Markdown link `![](PATH)`, in which PATH is the path of the part
relative to the main note, so that the note keeps its embeds wherever its folder moves. A
path that holds a character of [`LINK_BREAKING_CHARACTERS`](#metaplasmos.conversion.markdown_assembly.LINK_BREAKING_CHARACTERS) has no embed.

<a id="metaplasmos.conversion.markdown_assembly.LINK_BREAKING_CHARACTERS"></a>

### metaplasmos.conversion.markdown_assembly.LINK_BREAKING_CHARACTERS *: [frozenset](https://docs.python.org/3/builtins/stdtypes.html#frozenset)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]* *= frozenset({'#', '[', ']', '^', '|'})*

Characters that Obsidian reads in a link as syntax, so that no link reaches a note whose path
holds one: `#` opens a heading, `^` a block, `[` and `]` a link, and `|` an alias.
Obsidian decodes no escape of them.

<a id="metaplasmos.conversion.markdown_assembly.link_breaking_characters"></a>

### metaplasmos.conversion.markdown_assembly.link_breaking_characters(path)

Return the characters of a path that no link of Obsidian can reach, in sorted order.

### Examples

```pycon
>>> link_breaking_characters(Path("notes/a#b|c.md"))
['#', '|']
```

<a id="metaplasmos.conversion.markdown_assembly.embed_path"></a>

### metaplasmos.conversion.markdown_assembly.embed_path(path)

Write a relative path as the destination of a Markdown link.

* **Raises:**
  [**ValueError**](https://docs.python.org/3/builtins/exceptions.html#ValueError) – If the path holds a character of [`LINK_BREAKING_CHARACTERS`](#metaplasmos.conversion.markdown_assembly.LINK_BREAKING_CHARACTERS).

### Examples

```pycon
>>> embed_path(Path("part one/notes (2).md"))
'part%20one/notes%20(2).md'
```

<a id="metaplasmos.conversion.markdown_assembly.embed_relpath"></a>

### metaplasmos.conversion.markdown_assembly.embed_relpath(part, main_output)

Return the path of a part file relative to the folder of the main note.

<a id="metaplasmos.conversion.markdown_assembly.build_embeds"></a>

### metaplasmos.conversion.markdown_assembly.build_embeds(part_outputs, \*, main_output)

Return one embed per part file, with its path relative to the main note.

Two embeds are separated by a blank line, so that each embed forms its own paragraph.

### Examples

```pycon
>>> parts = [Path("out/a.md"), Path("out/sub/b.md")]
>>> print(build_embeds(parts, main_output=Path("out/main.md")))
![](a.md)

![](sub/b.md)
```

<a id="metaplasmos.conversion.markdown_assembly.MarkdownAssembly"></a>

### *class* metaplasmos.conversion.markdown_assembly.MarkdownAssembly(template, template_vars=<factory>)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Form of the main Markdown note of a document.

* **Parameters:**
  * **template** (*Path*) – Markdown template that contains the placeholder `{{content}}`.
  * **template_vars** (*Mapping* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* [*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *]*) – Further placeholders of the template, by name.

<a id="metaplasmos.conversion.markdown_assembly.MarkdownAssembly.template"></a>

#### template *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

<a id="metaplasmos.conversion.markdown_assembly.MarkdownAssembly.template_vars"></a>

#### template_vars *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

<a id="metaplasmos.conversion.markdown_assembly.MarkdownAssembly.values"></a>

#### values(metadata)

Return the value of each placeholder other than `{{content}}`.

The title, the author and the date are written as plain text; an absent value gives
an empty text.

<a id="metaplasmos.conversion.markdown_assembly.MarkdownAssembly.render"></a>

#### render(part_outputs, main_output, metadata)

Render the main note that embeds the part files, without writing it.

<a id="module-metaplasmos.conversion.markdown_config"></a>

<a id="markdown-config"></a>

## Markdown Config

Settings of the Markdown writer: the block `write.markdown` of a specification.

The Markdown writer produces Obsidian Markdown, the dialect that the reader reads, so that a
document written and read again yields the same regions. Each group fixes one choice that the
document model leaves open, such as the marker of a marked span.

<a id="metaplasmos.conversion.markdown_config.MarkdownHeadingConfig"></a>

### *class* metaplasmos.conversion.markdown_config.MarkdownHeadingConfig(anchor_level=1)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Level of the Markdown heading written for level 1 of the model.

<a id="metaplasmos.conversion.markdown_config.MarkdownHeadingConfig.anchor_level"></a>

#### anchor_level *: [int](https://docs.python.org/3/builtins/functions.html#int)* *= 1*

<a id="metaplasmos.conversion.markdown_config.MarkdownHeadingConfig.source_level"></a>

#### source_level(level)

Return the number of `#` of a heading of a model level.

<a id="metaplasmos.conversion.markdown_config.MarkdownInlineConfig"></a>

### *class* metaplasmos.conversion.markdown_config.MarkdownInlineConfig(marked_spans=<factory>)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Marker written around each marked span, by the name of the span.

<a id="metaplasmos.conversion.markdown_config.MarkdownInlineConfig.marked_spans"></a>

#### marked_spans *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

<a id="metaplasmos.conversion.markdown_config.MarkdownCodeBlockConfig"></a>

### *class* metaplasmos.conversion.markdown_config.MarkdownCodeBlockConfig(raw_tex_language='latex')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Fence language of a raw TeX block, which the reader reads back as raw TeX.

<a id="metaplasmos.conversion.markdown_config.MarkdownCodeBlockConfig.raw_tex_language"></a>

#### raw_tex_language *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= 'latex'*

<a id="metaplasmos.conversion.markdown_config.MarkdownConfig"></a>

### *class* metaplasmos.conversion.markdown_config.MarkdownConfig(headings=<factory>, inline=<factory>, code_blocks=<factory>)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Settings of the Markdown writer.

<a id="metaplasmos.conversion.markdown_config.MarkdownConfig.headings"></a>

#### headings *: [MarkdownHeadingConfig](#metaplasmos.conversion.markdown_config.MarkdownHeadingConfig)*

<a id="metaplasmos.conversion.markdown_config.MarkdownConfig.inline"></a>

#### inline *: [MarkdownInlineConfig](#metaplasmos.conversion.markdown_config.MarkdownInlineConfig)*

<a id="metaplasmos.conversion.markdown_config.MarkdownConfig.code_blocks"></a>

#### code_blocks *: [MarkdownCodeBlockConfig](#metaplasmos.conversion.markdown_config.MarkdownCodeBlockConfig)*

<a id="metaplasmos.conversion.markdown_config.MarkdownConfig.from_dict"></a>

#### *classmethod* from_dict(data, context='write.markdown')

Read the block `write.markdown`, where an absent key keeps its default.

* **Raises:**
  * [**ValueError**](https://docs.python.org/3/builtins/exceptions.html#ValueError) – If the block holds an unknown key.
  * [**TypeError**](https://docs.python.org/3/builtins/exceptions.html#TypeError) – If a value has the wrong type.

<a id="metaplasmos.conversion.markdown_config.MarkdownConfig.to_dict"></a>

#### to_dict()

Write the settings as the plain values of the block `write.markdown`.

<a id="module-metaplasmos.conversion.markdown_writer"></a>

<a id="markdown-writer"></a>

## Markdown Writer

Markdown writer of the document model, in the dialect of Obsidian.

[`MarkdownWriter`](#metaplasmos.conversion.markdown_writer.MarkdownWriter) writes each node in the syntax that the Markdown reader reads back into
the same node, so that a document read, written and read again yields the same regions. Text
that the reader took from a source stays as written. A character of literal text, such as an
escaped character, is escaped only where it could open or close a construct. Each link keeps
its syntax: a Markdown link stays a Markdown link, and a wikilink stays a wikilink.

<a id="metaplasmos.conversion.markdown_writer.MarkdownWriter"></a>

### *class* metaplasmos.conversion.markdown_writer.MarkdownWriter(config=None)

Bases: [`NodeVisitor`](#metaplasmos.conversion.nodes.NodeVisitor)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]

Write Obsidian Markdown from the nodes of the document model.

* **Parameters:**
  **config** ([*MarkdownConfig*](#metaplasmos.conversion.markdown_config.MarkdownConfig) *,* *optional*) – Settings of the Markdown writer, the block `write.markdown` of a specification.

### Examples

```pycon
>>> from metaplasmos.conversion import MarkdownParser
>>> MarkdownWriter().visit_document(MarkdownParser().parse("# Title\n\nSome **bold** text."))
'# Title\n\nSome **bold** text.\n'
```

<a id="metaplasmos.conversion.markdown_writer.MarkdownWriter.visit_document"></a>

#### visit_document(node)

Write a document: its front matter, its blocks, then its footnote definitions.

<a id="metaplasmos.conversion.markdown_writer.MarkdownWriter.render_inlines"></a>

#### render_inlines(nodes)

Write a sequence of inline nodes.

<a id="metaplasmos.conversion.markdown_writer.MarkdownWriter.visit_section"></a>

#### visit_section(node)

Write a heading as a run of `#`.

<a id="metaplasmos.conversion.markdown_writer.MarkdownWriter.visit_paragraph"></a>

#### visit_paragraph(node)

Write a paragraph.

<a id="metaplasmos.conversion.markdown_writer.MarkdownWriter.visit_list"></a>

#### visit_list(node)

Write the items of a list, one after the other.

<a id="metaplasmos.conversion.markdown_writer.MarkdownWriter.visit_list_item"></a>

#### visit_list_item(node)

Write the blocks of a list item, separated by blank lines.

<a id="metaplasmos.conversion.markdown_writer.MarkdownWriter.visit_code_block"></a>

#### visit_code_block(node)

Write a fenced code block, with a fence longer than any backtick run inside it.

<a id="metaplasmos.conversion.markdown_writer.MarkdownWriter.visit_raw_block"></a>

#### visit_raw_block(node)

Write a raw TeX block as a code block of the raw TeX language; drop other formats.

<a id="metaplasmos.conversion.markdown_writer.MarkdownWriter.visit_horizontal_rule"></a>

#### visit_horizontal_rule(node)

Write a horizontal rule as `***`, which no reader takes for front matter.

<a id="metaplasmos.conversion.markdown_writer.MarkdownWriter.visit_math_block"></a>

#### visit_math_block(node)

Write a display formula between `$$` lines, with its label after the closing one.

<a id="metaplasmos.conversion.markdown_writer.MarkdownWriter.visit_callout"></a>

#### visit_callout(node)

Write a callout as a quotation that opens with its type and title.

<a id="metaplasmos.conversion.markdown_writer.MarkdownWriter.visit_block_quote"></a>

#### visit_block_quote(node)

Write a quotation, each of its lines after a `>` marker.

<a id="metaplasmos.conversion.markdown_writer.MarkdownWriter.visit_image"></a>

#### visit_image(node)

Write an image as the HTML tag that the reader reads.

<a id="metaplasmos.conversion.markdown_writer.MarkdownWriter.visit_table"></a>

#### visit_table(node)

Write a table; a cell spanning columns is followed by the empty cells it covers.

<a id="metaplasmos.conversion.markdown_writer.MarkdownWriter.visit_text"></a>

#### visit_text(node)

Write text as the source wrote it, or protect its syntax characters if it is literal.

<a id="metaplasmos.conversion.markdown_writer.MarkdownWriter.visit_raw_inline"></a>

#### visit_raw_inline(node)

Write raw TeX as is, since prose written for LaTeX holds it; drop other formats.

<a id="metaplasmos.conversion.markdown_writer.MarkdownWriter.visit_code"></a>

#### visit_code(node)

Write a code span between backtick runs longer than any run inside it.

<a id="metaplasmos.conversion.markdown_writer.MarkdownWriter.visit_math"></a>

#### visit_math(node)

Write an equation between `$`, or between `$$` for a display equation.

<a id="metaplasmos.conversion.markdown_writer.MarkdownWriter.visit_line_break"></a>

#### visit_line_break(node)

Write a line break as the HTML tag that the reader reads.

<a id="metaplasmos.conversion.markdown_writer.MarkdownWriter.visit_strong"></a>

#### visit_strong(node)

Write strong emphasis.

<a id="metaplasmos.conversion.markdown_writer.MarkdownWriter.visit_emphasis"></a>

#### visit_emphasis(node)

Write emphasis.

<a id="metaplasmos.conversion.markdown_writer.MarkdownWriter.visit_marked_span"></a>

#### visit_marked_span(node)

Write a marked span between the markers of its name; without one, its content.

<a id="metaplasmos.conversion.markdown_writer.MarkdownWriter.visit_link"></a>

#### visit_link(node)

Write a Markdown link, an autolink, or an embed, in the form of the source.

<a id="metaplasmos.conversion.markdown_writer.MarkdownWriter.visit_citation"></a>

#### visit_citation(node)

Write a citation group, each key with its locator, separated by semicolons.

<a id="metaplasmos.conversion.markdown_writer.MarkdownWriter.visit_cross_reference"></a>

#### visit_cross_reference(node)

Write a cross-reference to a full label.

<a id="metaplasmos.conversion.markdown_writer.MarkdownWriter.visit_footnote"></a>

#### visit_footnote(node)

Write the reference of a footnote; its definition follows the blocks.

<a id="metaplasmos.conversion.markdown_writer.MarkdownWriter.visit_wiki_link"></a>

#### visit_wiki_link(node)

Write a wikilink, with its alias after `|`.

<a id="metaplasmos.conversion.markdown_writer.MarkdownWriter.visit_quoted"></a>

#### visit_quoted(node)

Write a quotation between straight double quotes.

<a id="metaplasmos.conversion.markdown_writer.MarkdownWriter.visit_lead_in"></a>

#### visit_lead_in(node)

Write a lead-in as strong emphasis with its written terminator, then its qualifier.

A lead-in without a terminator or a qualifier ends its line, since the reader reads
unmarked strong emphasis as a lead-in only when the line ends after it. The terminator
and the qualifier are written as literal text, since a record supplies them from its data.

<a id="module-metaplasmos.conversion.nodes"></a>

<a id="nodes"></a>

## Nodes

Nodes of the document model, and the visitor that traverses them.

The model holds two kinds of nodes. Block nodes, such as [`Paragraph`](#metaplasmos.conversion.nodes.Paragraph) and [`Table`](#metaplasmos.conversion.nodes.Table),
structure the document. Inline nodes, such as [`Text`](#metaplasmos.conversion.nodes.Text) and [`Link`](#metaplasmos.conversion.nodes.Link), structure the
content of a block. Readers build the model; writers traverse it with a [`NodeVisitor`](#metaplasmos.conversion.nodes.NodeVisitor),
whose type parameter is the type that each visit returns.

<a id="metaplasmos.conversion.nodes.Node"></a>

### *class* metaplasmos.conversion.nodes.Node

Bases: [`ABC`](https://docs.python.org/3/library/abc.html#abc.ABC)

Abstract base of all nodes, which a visitor traverses through [`accept()`](#metaplasmos.conversion.nodes.Node.accept).

<a id="metaplasmos.conversion.nodes.Node.accept"></a>

#### *abstractmethod* accept(visitor)

Dispatch the node to the visit method of its class.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#metaplasmos.conversion.nodes.NodeVisitor) *[**T* *]*) – Visitor that implements one method per node class.
* **Returns:**
  Value returned by the visit method, such as LaTeX for a LaTeX writer.
* **Return type:**
  T

<a id="metaplasmos.conversion.nodes.Text"></a>

### *class* metaplasmos.conversion.nodes.Text(text, literal=False)

Bases: [`Node`](#metaplasmos.conversion.nodes.Node)

Literal text, which a writer escapes for its output format.

* **Parameters:**
  * **text** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Characters of the text.
  * **literal** ([*bool*](https://docs.python.org/3/builtins/functions.html#bool)) – Whether the source escapes the characters, as `\_` does, so that a writer escapes
    every special character of its format. Prose written for LaTeX may hold raw commands, so
    a writer escapes only a few characters of the other texts.

<a id="metaplasmos.conversion.nodes.Text.text"></a>

#### text *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="metaplasmos.conversion.nodes.Text.literal"></a>

#### literal *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= False*

<a id="metaplasmos.conversion.nodes.Text.accept"></a>

#### accept(visitor)

Dispatch the node to the visit method of its class.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#metaplasmos.conversion.nodes.NodeVisitor) *[**T* *]*) – Visitor that implements one method per node class.
* **Returns:**
  Value returned by the visit method, such as LaTeX for a LaTeX writer.
* **Return type:**
  T

<a id="metaplasmos.conversion.nodes.RawInline"></a>

### *class* metaplasmos.conversion.nodes.RawInline(format, text)

Bases: [`Node`](#metaplasmos.conversion.nodes.Node)

Content written directly in an output format, which a writer of that format keeps.

* **Parameters:**
  * **format** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Output format of the content, such as `"tex"` for a TeX command.
  * **text** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Content as written.

<a id="metaplasmos.conversion.nodes.RawInline.format"></a>

#### format *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="metaplasmos.conversion.nodes.RawInline.text"></a>

#### text *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="metaplasmos.conversion.nodes.RawInline.accept"></a>

#### accept(visitor)

Dispatch the node to the visit method of its class.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#metaplasmos.conversion.nodes.NodeVisitor) *[**T* *]*) – Visitor that implements one method per node class.
* **Returns:**
  Value returned by the visit method, such as LaTeX for a LaTeX writer.
* **Return type:**
  T

<a id="metaplasmos.conversion.nodes.Code"></a>

### *class* metaplasmos.conversion.nodes.Code(text)

Bases: [`Node`](#metaplasmos.conversion.nodes.Node)

Inline code, whose text no rule reads.

<a id="metaplasmos.conversion.nodes.Code.text"></a>

#### text *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="metaplasmos.conversion.nodes.Code.accept"></a>

#### accept(visitor)

Dispatch the node to the visit method of its class.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#metaplasmos.conversion.nodes.NodeVisitor) *[**T* *]*) – Visitor that implements one method per node class.
* **Returns:**
  Value returned by the visit method, such as LaTeX for a LaTeX writer.
* **Return type:**
  T

<a id="metaplasmos.conversion.nodes.Math"></a>

### *class* metaplasmos.conversion.nodes.Math(content, display=False)

Bases: [`Node`](#metaplasmos.conversion.nodes.Node)

Equation inside a paragraph, whose content is TeX mathematics.

* **Parameters:**
  * **content** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – TeX between the delimiters.
  * **display** ([*bool*](https://docs.python.org/3/builtins/functions.html#bool)) – Whether the source writes the equation with the display delimiter `$$`.

<a id="metaplasmos.conversion.nodes.Math.content"></a>

#### content *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="metaplasmos.conversion.nodes.Math.display"></a>

#### display *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= False*

<a id="metaplasmos.conversion.nodes.Math.accept"></a>

#### accept(visitor)

Dispatch the node to the visit method of its class.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#metaplasmos.conversion.nodes.NodeVisitor) *[**T* *]*) – Visitor that implements one method per node class.
* **Returns:**
  Value returned by the visit method, such as LaTeX for a LaTeX writer.
* **Return type:**
  T

<a id="metaplasmos.conversion.nodes.LineBreak"></a>

### *class* metaplasmos.conversion.nodes.LineBreak

Bases: [`Node`](#metaplasmos.conversion.nodes.Node)

Forced line break inside a block.

<a id="metaplasmos.conversion.nodes.LineBreak.accept"></a>

#### accept(visitor)

Dispatch the node to the visit method of its class.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#metaplasmos.conversion.nodes.NodeVisitor) *[**T* *]*) – Visitor that implements one method per node class.
* **Returns:**
  Value returned by the visit method, such as LaTeX for a LaTeX writer.
* **Return type:**
  T

<a id="metaplasmos.conversion.nodes.Strong"></a>

### *class* metaplasmos.conversion.nodes.Strong(children=<factory>)

Bases: [`Node`](#metaplasmos.conversion.nodes.Node)

Strong emphasis, written `**text**`.

<a id="metaplasmos.conversion.nodes.Strong.children"></a>

#### children *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Text](#metaplasmos.conversion.nodes.Text) | [RawInline](#metaplasmos.conversion.nodes.RawInline) | [Code](#metaplasmos.conversion.nodes.Code) | [Math](#metaplasmos.conversion.nodes.Math) | [LineBreak](#metaplasmos.conversion.nodes.LineBreak) | [Strong](#metaplasmos.conversion.nodes.Strong) | [Emphasis](#metaplasmos.conversion.nodes.Emphasis) | [MarkedSpan](#metaplasmos.conversion.nodes.MarkedSpan) | [Link](#metaplasmos.conversion.nodes.Link) | [Citation](#metaplasmos.conversion.nodes.Citation) | [CrossReference](#metaplasmos.conversion.nodes.CrossReference) | [Footnote](#metaplasmos.conversion.nodes.Footnote) | [WikiLink](#metaplasmos.conversion.nodes.WikiLink) | [Image](#metaplasmos.conversion.nodes.Image) | [Quoted](#metaplasmos.conversion.nodes.Quoted) | [LeadIn](#metaplasmos.conversion.nodes.LeadIn)]*

<a id="metaplasmos.conversion.nodes.Strong.accept"></a>

#### accept(visitor)

Dispatch the node to the visit method of its class.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#metaplasmos.conversion.nodes.NodeVisitor) *[**T* *]*) – Visitor that implements one method per node class.
* **Returns:**
  Value returned by the visit method, such as LaTeX for a LaTeX writer.
* **Return type:**
  T

<a id="metaplasmos.conversion.nodes.Emphasis"></a>

### *class* metaplasmos.conversion.nodes.Emphasis(children=<factory>)

Bases: [`Node`](#metaplasmos.conversion.nodes.Node)

Emphasis, written `*text*` or `_text_`.

<a id="metaplasmos.conversion.nodes.Emphasis.children"></a>

#### children *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Text](#metaplasmos.conversion.nodes.Text) | [RawInline](#metaplasmos.conversion.nodes.RawInline) | [Code](#metaplasmos.conversion.nodes.Code) | [Math](#metaplasmos.conversion.nodes.Math) | [LineBreak](#metaplasmos.conversion.nodes.LineBreak) | [Strong](#metaplasmos.conversion.nodes.Strong) | [Emphasis](#metaplasmos.conversion.nodes.Emphasis) | [MarkedSpan](#metaplasmos.conversion.nodes.MarkedSpan) | [Link](#metaplasmos.conversion.nodes.Link) | [Citation](#metaplasmos.conversion.nodes.Citation) | [CrossReference](#metaplasmos.conversion.nodes.CrossReference) | [Footnote](#metaplasmos.conversion.nodes.Footnote) | [WikiLink](#metaplasmos.conversion.nodes.WikiLink) | [Image](#metaplasmos.conversion.nodes.Image) | [Quoted](#metaplasmos.conversion.nodes.Quoted) | [LeadIn](#metaplasmos.conversion.nodes.LeadIn)]*

<a id="metaplasmos.conversion.nodes.Emphasis.accept"></a>

#### accept(visitor)

Dispatch the node to the visit method of its class.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#metaplasmos.conversion.nodes.NodeVisitor) *[**T* *]*) – Visitor that implements one method per node class.
* **Returns:**
  Value returned by the visit method, such as LaTeX for a LaTeX writer.
* **Return type:**
  T

<a id="metaplasmos.conversion.nodes.MarkedSpan"></a>

### *class* metaplasmos.conversion.nodes.MarkedSpan(name, children=<factory>)

Bases: [`Node`](#metaplasmos.conversion.nodes.Node)

Content enclosed by a pair of configured markers, such as `==text==`.

* **Parameters:**
  * **name** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Name that the reader settings give to the marker, such as `highlight`; a writer
    selects the rendering of the span by it.
  * **children** ([*list*](https://docs.python.org/3/builtins/stdtypes.html#list) *[*[*Inline*](#metaplasmos.conversion.nodes.Inline) *]*) – Content between the markers.

<a id="metaplasmos.conversion.nodes.MarkedSpan.name"></a>

#### name *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="metaplasmos.conversion.nodes.MarkedSpan.children"></a>

#### children *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Text](#metaplasmos.conversion.nodes.Text) | [RawInline](#metaplasmos.conversion.nodes.RawInline) | [Code](#metaplasmos.conversion.nodes.Code) | [Math](#metaplasmos.conversion.nodes.Math) | [LineBreak](#metaplasmos.conversion.nodes.LineBreak) | [Strong](#metaplasmos.conversion.nodes.Strong) | [Emphasis](#metaplasmos.conversion.nodes.Emphasis) | [MarkedSpan](#metaplasmos.conversion.nodes.MarkedSpan) | [Link](#metaplasmos.conversion.nodes.Link) | [Citation](#metaplasmos.conversion.nodes.Citation) | [CrossReference](#metaplasmos.conversion.nodes.CrossReference) | [Footnote](#metaplasmos.conversion.nodes.Footnote) | [WikiLink](#metaplasmos.conversion.nodes.WikiLink) | [Image](#metaplasmos.conversion.nodes.Image) | [Quoted](#metaplasmos.conversion.nodes.Quoted) | [LeadIn](#metaplasmos.conversion.nodes.LeadIn)]*

<a id="metaplasmos.conversion.nodes.MarkedSpan.accept"></a>

#### accept(visitor)

Dispatch the node to the visit method of its class.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#metaplasmos.conversion.nodes.NodeVisitor) *[**T* *]*) – Visitor that implements one method per node class.
* **Returns:**
  Value returned by the visit method, such as LaTeX for a LaTeX writer.
* **Return type:**
  T

<a id="metaplasmos.conversion.nodes.LinkForm"></a>

### metaplasmos.conversion.nodes.LinkForm

a text that differs from the URL, a text equal to the URL, or `<url>`.

* **Type:**
  Form of a link

alias of [`Literal`](https://docs.python.org/3/library/typing.html#typing.Literal)[‘text’, ‘url’, ‘auto’]

<a id="metaplasmos.conversion.nodes.Link"></a>

### *class* metaplasmos.conversion.nodes.Link(url, children=<factory>, form='text', identifier=None, embed=False)

Bases: [`Node`](#metaplasmos.conversion.nodes.Node)

Link to a URL, or to a heading of the document when the URL starts with `#`.

* **Parameters:**
  * **url** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Target of the link, as written.
  * **children** ([*list*](https://docs.python.org/3/builtins/stdtypes.html#list) *[*[*Inline*](#metaplasmos.conversion.nodes.Inline) *]*) – Link text; empty for the forms `"url"` and `"auto"`, whose text is the URL.
  * **form** ([*LinkForm*](#metaplasmos.conversion.nodes.LinkForm)) – Form in which the source writes the link.
  * **identifier** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Identifier of the heading that a link to `#heading` targets, derived by the reader;
    `None` for a link to a URL.
  * **embed** ([*bool*](https://docs.python.org/3/builtins/functions.html#bool)) – Whether the source embeds the target, as `![text](url)` does.

<a id="metaplasmos.conversion.nodes.Link.url"></a>

#### url *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="metaplasmos.conversion.nodes.Link.children"></a>

#### children *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Text](#metaplasmos.conversion.nodes.Text) | [RawInline](#metaplasmos.conversion.nodes.RawInline) | [Code](#metaplasmos.conversion.nodes.Code) | [Math](#metaplasmos.conversion.nodes.Math) | [LineBreak](#metaplasmos.conversion.nodes.LineBreak) | [Strong](#metaplasmos.conversion.nodes.Strong) | [Emphasis](#metaplasmos.conversion.nodes.Emphasis) | [MarkedSpan](#metaplasmos.conversion.nodes.MarkedSpan) | [Link](#metaplasmos.conversion.nodes.Link) | [Citation](#metaplasmos.conversion.nodes.Citation) | [CrossReference](#metaplasmos.conversion.nodes.CrossReference) | [Footnote](#metaplasmos.conversion.nodes.Footnote) | [WikiLink](#metaplasmos.conversion.nodes.WikiLink) | [Image](#metaplasmos.conversion.nodes.Image) | [Quoted](#metaplasmos.conversion.nodes.Quoted) | [LeadIn](#metaplasmos.conversion.nodes.LeadIn)]*

<a id="metaplasmos.conversion.nodes.Link.form"></a>

#### form *: [Literal](https://docs.python.org/3/library/typing.html#typing.Literal)['text', 'url', 'auto']* *= 'text'*

<a id="metaplasmos.conversion.nodes.Link.identifier"></a>

#### identifier *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

<a id="metaplasmos.conversion.nodes.Link.embed"></a>

#### embed *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= False*

<a id="metaplasmos.conversion.nodes.Link.accept"></a>

#### accept(visitor)

Dispatch the node to the visit method of its class.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#metaplasmos.conversion.nodes.NodeVisitor) *[**T* *]*) – Visitor that implements one method per node class.
* **Returns:**
  Value returned by the visit method, such as LaTeX for a LaTeX writer.
* **Return type:**
  T

<a id="metaplasmos.conversion.nodes.Quoted"></a>

### *class* metaplasmos.conversion.nodes.Quoted(children=<factory>)

Bases: [`Node`](#metaplasmos.conversion.nodes.Node)

Quotation inside a paragraph, written between straight double quotes.

<a id="metaplasmos.conversion.nodes.Quoted.children"></a>

#### children *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Text](#metaplasmos.conversion.nodes.Text) | [RawInline](#metaplasmos.conversion.nodes.RawInline) | [Code](#metaplasmos.conversion.nodes.Code) | [Math](#metaplasmos.conversion.nodes.Math) | [LineBreak](#metaplasmos.conversion.nodes.LineBreak) | [Strong](#metaplasmos.conversion.nodes.Strong) | [Emphasis](#metaplasmos.conversion.nodes.Emphasis) | [MarkedSpan](#metaplasmos.conversion.nodes.MarkedSpan) | [Link](#metaplasmos.conversion.nodes.Link) | [Citation](#metaplasmos.conversion.nodes.Citation) | [CrossReference](#metaplasmos.conversion.nodes.CrossReference) | [Footnote](#metaplasmos.conversion.nodes.Footnote) | [WikiLink](#metaplasmos.conversion.nodes.WikiLink) | [Image](#metaplasmos.conversion.nodes.Image) | [Quoted](#metaplasmos.conversion.nodes.Quoted) | [LeadIn](#metaplasmos.conversion.nodes.LeadIn)]*

<a id="metaplasmos.conversion.nodes.Quoted.accept"></a>

#### accept(visitor)

Dispatch the node to the visit method of its class.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#metaplasmos.conversion.nodes.NodeVisitor) *[**T* *]*) – Visitor that implements one method per node class.
* **Returns:**
  Value returned by the visit method, such as LaTeX for a LaTeX writer.
* **Return type:**
  T

<a id="metaplasmos.conversion.nodes.LeadIn"></a>

### *class* metaplasmos.conversion.nodes.LeadIn(children=<factory>, qualifier=None, qualifier_text=None, terminator='')

Bases: [`Node`](#metaplasmos.conversion.nodes.Node)

Label that opens a paragraph, such as `Method` in `**Method.** We measure`.

* **Parameters:**
  * **children** ([*list*](https://docs.python.org/3/builtins/stdtypes.html#list) *[*[*Inline*](#metaplasmos.conversion.nodes.Inline) *]*) – Content of the label, without its terminator.
  * **qualifier** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Qualifier written in parentheses after the label, as its pattern selects it.
  * **qualifier_text** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Whole text between the parentheses, as written.
  * **terminator** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Mark that ends the label as written, such as `.` or `:`; empty when the source
    writes none. The writers decide the printed mark.

<a id="metaplasmos.conversion.nodes.LeadIn.children"></a>

#### children *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Text](#metaplasmos.conversion.nodes.Text) | [RawInline](#metaplasmos.conversion.nodes.RawInline) | [Code](#metaplasmos.conversion.nodes.Code) | [Math](#metaplasmos.conversion.nodes.Math) | [LineBreak](#metaplasmos.conversion.nodes.LineBreak) | [Strong](#metaplasmos.conversion.nodes.Strong) | [Emphasis](#metaplasmos.conversion.nodes.Emphasis) | [MarkedSpan](#metaplasmos.conversion.nodes.MarkedSpan) | [Link](#metaplasmos.conversion.nodes.Link) | [Citation](#metaplasmos.conversion.nodes.Citation) | [CrossReference](#metaplasmos.conversion.nodes.CrossReference) | [Footnote](#metaplasmos.conversion.nodes.Footnote) | [WikiLink](#metaplasmos.conversion.nodes.WikiLink) | [Image](#metaplasmos.conversion.nodes.Image) | [Quoted](#metaplasmos.conversion.nodes.Quoted) | [LeadIn](#metaplasmos.conversion.nodes.LeadIn)]*

<a id="metaplasmos.conversion.nodes.LeadIn.qualifier"></a>

#### qualifier *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

<a id="metaplasmos.conversion.nodes.LeadIn.qualifier_text"></a>

#### qualifier_text *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

<a id="metaplasmos.conversion.nodes.LeadIn.terminator"></a>

#### terminator *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= ''*

<a id="metaplasmos.conversion.nodes.LeadIn.accept"></a>

#### accept(visitor)

Dispatch the node to the visit method of its class.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#metaplasmos.conversion.nodes.NodeVisitor) *[**T* *]*) – Visitor that implements one method per node class.
* **Returns:**
  Value returned by the visit method, such as LaTeX for a LaTeX writer.
* **Return type:**
  T

<a id="metaplasmos.conversion.nodes.CitationEntry"></a>

### *class* metaplasmos.conversion.nodes.CitationEntry(key, locator=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One cited key, with its locator, such as `p. 12`, if any.

<a id="metaplasmos.conversion.nodes.CitationEntry.key"></a>

#### key *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="metaplasmos.conversion.nodes.CitationEntry.locator"></a>

#### locator *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

<a id="metaplasmos.conversion.nodes.Citation"></a>

### *class* metaplasmos.conversion.nodes.Citation(entries=<factory>, bare=False)

Bases: [`Node`](#metaplasmos.conversion.nodes.Node)

Group of citations written in one pair of brackets, such as `[@doe2020; @roe2021]`.

* **Parameters:**
  * **entries** ([*list*](https://docs.python.org/3/builtins/stdtypes.html#list) *[*[*CitationEntry*](#metaplasmos.conversion.nodes.CitationEntry) *]*) – Cited keys in order.
  * **bare** ([*bool*](https://docs.python.org/3/builtins/functions.html#bool)) – Whether the source writes the keys without `@`, separated by commas, as
    `[doe2020, roe2021]`.

<a id="metaplasmos.conversion.nodes.Citation.entries"></a>

#### entries *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[CitationEntry](#metaplasmos.conversion.nodes.CitationEntry)]*

<a id="metaplasmos.conversion.nodes.Citation.bare"></a>

#### bare *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= False*

<a id="metaplasmos.conversion.nodes.Citation.accept"></a>

#### accept(visitor)

Dispatch the node to the visit method of its class.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#metaplasmos.conversion.nodes.NodeVisitor) *[**T* *]*) – Visitor that implements one method per node class.
* **Returns:**
  Value returned by the visit method, such as LaTeX for a LaTeX writer.
* **Return type:**
  T

<a id="metaplasmos.conversion.nodes.CrossReference"></a>

### *class* metaplasmos.conversion.nodes.CrossReference(label)

Bases: [`Node`](#metaplasmos.conversion.nodes.Node)

Reference to a label of the document, written `@label` with a configured prefix.

<a id="metaplasmos.conversion.nodes.CrossReference.label"></a>

#### label *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="metaplasmos.conversion.nodes.CrossReference.accept"></a>

#### accept(visitor)

Dispatch the node to the visit method of its class.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#metaplasmos.conversion.nodes.NodeVisitor) *[**T* *]*) – Visitor that implements one method per node class.
* **Returns:**
  Value returned by the visit method, such as LaTeX for a LaTeX writer.
* **Return type:**
  T

<a id="metaplasmos.conversion.nodes.Footnote"></a>

### *class* metaplasmos.conversion.nodes.Footnote(children=<factory>, key='')

Bases: [`Node`](#metaplasmos.conversion.nodes.Node)

Footnote placed at its reference, with the content of its definition.

* **Parameters:**
  * **children** ([*list*](https://docs.python.org/3/builtins/stdtypes.html#list) *[*[*Inline*](#metaplasmos.conversion.nodes.Inline) *]*) – Content of the definition.
  * **key** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Key of the footnote in the source, such as `n` in `[^n]`; empty when no source names
    it.

<a id="metaplasmos.conversion.nodes.Footnote.children"></a>

#### children *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Text](#metaplasmos.conversion.nodes.Text) | [RawInline](#metaplasmos.conversion.nodes.RawInline) | [Code](#metaplasmos.conversion.nodes.Code) | [Math](#metaplasmos.conversion.nodes.Math) | [LineBreak](#metaplasmos.conversion.nodes.LineBreak) | [Strong](#metaplasmos.conversion.nodes.Strong) | [Emphasis](#metaplasmos.conversion.nodes.Emphasis) | [MarkedSpan](#metaplasmos.conversion.nodes.MarkedSpan) | [Link](#metaplasmos.conversion.nodes.Link) | [Citation](#metaplasmos.conversion.nodes.Citation) | [CrossReference](#metaplasmos.conversion.nodes.CrossReference) | [Footnote](#metaplasmos.conversion.nodes.Footnote) | [WikiLink](#metaplasmos.conversion.nodes.WikiLink) | [Image](#metaplasmos.conversion.nodes.Image) | [Quoted](#metaplasmos.conversion.nodes.Quoted) | [LeadIn](#metaplasmos.conversion.nodes.LeadIn)]*

<a id="metaplasmos.conversion.nodes.Footnote.key"></a>

#### key *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= ''*

<a id="metaplasmos.conversion.nodes.Footnote.accept"></a>

#### accept(visitor)

Dispatch the node to the visit method of its class.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#metaplasmos.conversion.nodes.NodeVisitor) *[**T* *]*) – Visitor that implements one method per node class.
* **Returns:**
  Value returned by the visit method, such as LaTeX for a LaTeX writer.
* **Return type:**
  T

<a id="metaplasmos.conversion.nodes.WikiLink"></a>

### *class* metaplasmos.conversion.nodes.WikiLink(target, alias=None, identifier='', embed=False)

Bases: [`Node`](#metaplasmos.conversion.nodes.Node)

Wiki link, written `[[target]]` or `[[target|alias]]`.

* **Parameters:**
  * **target** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Target as written.
  * **alias** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Text written after `|`, if any.
  * **identifier** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Identifier derived from the target by the reader.
  * **embed** ([*bool*](https://docs.python.org/3/builtins/functions.html#bool)) – Whether the source embeds the target, as `![[target]]` does.

<a id="metaplasmos.conversion.nodes.WikiLink.target"></a>

#### target *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="metaplasmos.conversion.nodes.WikiLink.alias"></a>

#### alias *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

<a id="metaplasmos.conversion.nodes.WikiLink.identifier"></a>

#### identifier *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= ''*

<a id="metaplasmos.conversion.nodes.WikiLink.embed"></a>

#### embed *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= False*

<a id="metaplasmos.conversion.nodes.WikiLink.accept"></a>

#### accept(visitor)

Dispatch the node to the visit method of its class.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#metaplasmos.conversion.nodes.NodeVisitor) *[**T* *]*) – Visitor that implements one method per node class.
* **Returns:**
  Value returned by the visit method, such as LaTeX for a LaTeX writer.
* **Return type:**
  T

<a id="metaplasmos.conversion.nodes.Document"></a>

### *class* metaplasmos.conversion.nodes.Document(children=<factory>, title=None, front_matter=None, dropped_heading=None)

Bases: [`Node`](#metaplasmos.conversion.nodes.Node)

Root node, which holds the blocks of the document in order.

* **Parameters:**
  * **children** ([*list*](https://docs.python.org/3/builtins/stdtypes.html#list) *[*[*Node*](#metaplasmos.conversion.nodes.Node) *]*) – Blocks of the body.
  * **title** ([*list*](https://docs.python.org/3/builtins/stdtypes.html#list) *[*[*Inline*](#metaplasmos.conversion.nodes.Inline) *]*  *|* *None*) – Content of the first heading of the source, which titles the document whether the
    heading stays in the body or not; `None` for a source without a heading.
  * **front_matter** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – YAML that opens the source, when the reader sets it apart from the body.
  * **dropped_heading** ([*Section*](#metaplasmos.conversion.nodes.Section) *|* *None*) – First heading, when the reader removes it from the body; a writer of the source
    format writes it back before the body.

<a id="metaplasmos.conversion.nodes.Document.children"></a>

#### children *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Node](#metaplasmos.conversion.nodes.Node)]*

<a id="metaplasmos.conversion.nodes.Document.title"></a>

#### title *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Text](#metaplasmos.conversion.nodes.Text) | [RawInline](#metaplasmos.conversion.nodes.RawInline) | [Code](#metaplasmos.conversion.nodes.Code) | [Math](#metaplasmos.conversion.nodes.Math) | [LineBreak](#metaplasmos.conversion.nodes.LineBreak) | [Strong](#metaplasmos.conversion.nodes.Strong) | [Emphasis](#metaplasmos.conversion.nodes.Emphasis) | [MarkedSpan](#metaplasmos.conversion.nodes.MarkedSpan) | [Link](#metaplasmos.conversion.nodes.Link) | [Citation](#metaplasmos.conversion.nodes.Citation) | [CrossReference](#metaplasmos.conversion.nodes.CrossReference) | [Footnote](#metaplasmos.conversion.nodes.Footnote) | [WikiLink](#metaplasmos.conversion.nodes.WikiLink) | [Image](#metaplasmos.conversion.nodes.Image) | [Quoted](#metaplasmos.conversion.nodes.Quoted) | [LeadIn](#metaplasmos.conversion.nodes.LeadIn)] | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

<a id="metaplasmos.conversion.nodes.Document.front_matter"></a>

#### front_matter *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

<a id="metaplasmos.conversion.nodes.Document.dropped_heading"></a>

#### dropped_heading *: [Section](#metaplasmos.conversion.nodes.Section) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

<a id="metaplasmos.conversion.nodes.Document.accept"></a>

#### accept(visitor)

Dispatch the node to the visit method of its class.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#metaplasmos.conversion.nodes.NodeVisitor) *[**T* *]*) – Visitor that implements one method per node class.
* **Returns:**
  Value returned by the visit method, such as LaTeX for a LaTeX writer.
* **Return type:**
  T

<a id="metaplasmos.conversion.nodes.Section"></a>

### *class* metaplasmos.conversion.nodes.Section(level, title=<factory>, text='', identifier='')

Bases: [`Node`](#metaplasmos.conversion.nodes.Node)

Heading of a section.

* **Parameters:**
  * **level** ([*int*](https://docs.python.org/3/builtins/functions.html#int)) – Level of the heading relative to the anchor of the reader, from 1 for the top section.
  * **title** ([*list*](https://docs.python.org/3/builtins/stdtypes.html#list) *[*[*Inline*](#metaplasmos.conversion.nodes.Inline) *]*) – Content of the heading.
  * **text** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Heading as written in the source, by which a writer selects the environment that
    replaces the heading.
  * **identifier** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Identifier derived from the heading text by the reader, from which a writer derives
    the label of the heading.

<a id="metaplasmos.conversion.nodes.Section.level"></a>

#### level *: [int](https://docs.python.org/3/builtins/functions.html#int)*

<a id="metaplasmos.conversion.nodes.Section.title"></a>

#### title *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Text](#metaplasmos.conversion.nodes.Text) | [RawInline](#metaplasmos.conversion.nodes.RawInline) | [Code](#metaplasmos.conversion.nodes.Code) | [Math](#metaplasmos.conversion.nodes.Math) | [LineBreak](#metaplasmos.conversion.nodes.LineBreak) | [Strong](#metaplasmos.conversion.nodes.Strong) | [Emphasis](#metaplasmos.conversion.nodes.Emphasis) | [MarkedSpan](#metaplasmos.conversion.nodes.MarkedSpan) | [Link](#metaplasmos.conversion.nodes.Link) | [Citation](#metaplasmos.conversion.nodes.Citation) | [CrossReference](#metaplasmos.conversion.nodes.CrossReference) | [Footnote](#metaplasmos.conversion.nodes.Footnote) | [WikiLink](#metaplasmos.conversion.nodes.WikiLink) | [Image](#metaplasmos.conversion.nodes.Image) | [Quoted](#metaplasmos.conversion.nodes.Quoted) | [LeadIn](#metaplasmos.conversion.nodes.LeadIn)]*

<a id="metaplasmos.conversion.nodes.Section.text"></a>

#### text *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= ''*

<a id="metaplasmos.conversion.nodes.Section.identifier"></a>

#### identifier *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= ''*

<a id="metaplasmos.conversion.nodes.Section.accept"></a>

#### accept(visitor)

Dispatch the node to the visit method of its class.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#metaplasmos.conversion.nodes.NodeVisitor) *[**T* *]*) – Visitor that implements one method per node class.
* **Returns:**
  Value returned by the visit method, such as LaTeX for a LaTeX writer.
* **Return type:**
  T

<a id="metaplasmos.conversion.nodes.Paragraph"></a>

### *class* metaplasmos.conversion.nodes.Paragraph(children=<factory>)

Bases: [`Node`](#metaplasmos.conversion.nodes.Node)

Paragraph, which holds inline content.

<a id="metaplasmos.conversion.nodes.Paragraph.children"></a>

#### children *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Text](#metaplasmos.conversion.nodes.Text) | [RawInline](#metaplasmos.conversion.nodes.RawInline) | [Code](#metaplasmos.conversion.nodes.Code) | [Math](#metaplasmos.conversion.nodes.Math) | [LineBreak](#metaplasmos.conversion.nodes.LineBreak) | [Strong](#metaplasmos.conversion.nodes.Strong) | [Emphasis](#metaplasmos.conversion.nodes.Emphasis) | [MarkedSpan](#metaplasmos.conversion.nodes.MarkedSpan) | [Link](#metaplasmos.conversion.nodes.Link) | [Citation](#metaplasmos.conversion.nodes.Citation) | [CrossReference](#metaplasmos.conversion.nodes.CrossReference) | [Footnote](#metaplasmos.conversion.nodes.Footnote) | [WikiLink](#metaplasmos.conversion.nodes.WikiLink) | [Image](#metaplasmos.conversion.nodes.Image) | [Quoted](#metaplasmos.conversion.nodes.Quoted) | [LeadIn](#metaplasmos.conversion.nodes.LeadIn)]*

<a id="metaplasmos.conversion.nodes.Paragraph.accept"></a>

#### accept(visitor)

Dispatch the node to the visit method of its class.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#metaplasmos.conversion.nodes.NodeVisitor) *[**T* *]*) – Visitor that implements one method per node class.
* **Returns:**
  Value returned by the visit method, such as LaTeX for a LaTeX writer.
* **Return type:**
  T

<a id="metaplasmos.conversion.nodes.List"></a>

### *class* metaplasmos.conversion.nodes.List(ordered, items=<factory>)

Bases: [`Node`](#metaplasmos.conversion.nodes.Node)

Ordered or unordered list.

<a id="metaplasmos.conversion.nodes.List.ordered"></a>

#### ordered *: [bool](https://docs.python.org/3/builtins/functions.html#bool)*

<a id="metaplasmos.conversion.nodes.List.items"></a>

#### items *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[ListItem](#metaplasmos.conversion.nodes.ListItem)]*

<a id="metaplasmos.conversion.nodes.List.accept"></a>

#### accept(visitor)

Dispatch the node to the visit method of its class.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#metaplasmos.conversion.nodes.NodeVisitor) *[**T* *]*) – Visitor that implements one method per node class.
* **Returns:**
  Value returned by the visit method, such as LaTeX for a LaTeX writer.
* **Return type:**
  T

<a id="metaplasmos.conversion.nodes.ListItem"></a>

### *class* metaplasmos.conversion.nodes.ListItem(content=<factory>)

Bases: [`Node`](#metaplasmos.conversion.nodes.Node)

Item of a list, which holds blocks.

<a id="metaplasmos.conversion.nodes.ListItem.content"></a>

#### content *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Node](#metaplasmos.conversion.nodes.Node)]*

<a id="metaplasmos.conversion.nodes.ListItem.accept"></a>

#### accept(visitor)

Dispatch the node to the visit method of its class.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#metaplasmos.conversion.nodes.NodeVisitor) *[**T* *]*) – Visitor that implements one method per node class.
* **Returns:**
  Value returned by the visit method, such as LaTeX for a LaTeX writer.
* **Return type:**
  T

<a id="metaplasmos.conversion.nodes.CodeBlock"></a>

### *class* metaplasmos.conversion.nodes.CodeBlock(language, content)

Bases: [`Node`](#metaplasmos.conversion.nodes.Node)

Fenced code block.

<a id="metaplasmos.conversion.nodes.CodeBlock.language"></a>

#### language *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="metaplasmos.conversion.nodes.CodeBlock.content"></a>

#### content *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="metaplasmos.conversion.nodes.CodeBlock.accept"></a>

#### accept(visitor)

Dispatch the node to the visit method of its class.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#metaplasmos.conversion.nodes.NodeVisitor) *[**T* *]*) – Visitor that implements one method per node class.
* **Returns:**
  Value returned by the visit method, such as LaTeX for a LaTeX writer.
* **Return type:**
  T

<a id="metaplasmos.conversion.nodes.BlockQuote"></a>

### *class* metaplasmos.conversion.nodes.BlockQuote(children=<factory>)

Bases: [`Node`](#metaplasmos.conversion.nodes.Node)

Quotation that is not a callout, which holds blocks.

<a id="metaplasmos.conversion.nodes.BlockQuote.children"></a>

#### children *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Node](#metaplasmos.conversion.nodes.Node)]*

<a id="metaplasmos.conversion.nodes.BlockQuote.accept"></a>

#### accept(visitor)

Dispatch the node to the visit method of its class.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#metaplasmos.conversion.nodes.NodeVisitor) *[**T* *]*) – Visitor that implements one method per node class.
* **Returns:**
  Value returned by the visit method, such as LaTeX for a LaTeX writer.
* **Return type:**
  T

<a id="metaplasmos.conversion.nodes.RawBlock"></a>

### *class* metaplasmos.conversion.nodes.RawBlock(format, text)

Bases: [`Node`](#metaplasmos.conversion.nodes.Node)

Block written directly in an output format, which a writer of that format keeps.

* **Parameters:**
  * **format** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Output format of the content, such as `"tex"`.
  * **text** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Content as written.

<a id="metaplasmos.conversion.nodes.RawBlock.format"></a>

#### format *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="metaplasmos.conversion.nodes.RawBlock.text"></a>

#### text *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="metaplasmos.conversion.nodes.RawBlock.accept"></a>

#### accept(visitor)

Dispatch the node to the visit method of its class.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#metaplasmos.conversion.nodes.NodeVisitor) *[**T* *]*) – Visitor that implements one method per node class.
* **Returns:**
  Value returned by the visit method, such as LaTeX for a LaTeX writer.
* **Return type:**
  T

<a id="metaplasmos.conversion.nodes.HorizontalRule"></a>

### *class* metaplasmos.conversion.nodes.HorizontalRule

Bases: [`Node`](#metaplasmos.conversion.nodes.Node)

Horizontal rule.

<a id="metaplasmos.conversion.nodes.HorizontalRule.accept"></a>

#### accept(visitor)

Dispatch the node to the visit method of its class.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#metaplasmos.conversion.nodes.NodeVisitor) *[**T* *]*) – Visitor that implements one method per node class.
* **Returns:**
  Value returned by the visit method, such as LaTeX for a LaTeX writer.
* **Return type:**
  T

<a id="metaplasmos.conversion.nodes.MathBlock"></a>

### *class* metaplasmos.conversion.nodes.MathBlock(content, label=None, paragraph_break_before=True, paragraph_break_after=True)

Bases: [`Node`](#metaplasmos.conversion.nodes.Node)

Display equation, with its label and the paragraph boundaries around it.

<a id="metaplasmos.conversion.nodes.MathBlock.content"></a>

#### content *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="metaplasmos.conversion.nodes.MathBlock.label"></a>

#### label *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

<a id="metaplasmos.conversion.nodes.MathBlock.paragraph_break_before"></a>

#### paragraph_break_before *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= True*

<a id="metaplasmos.conversion.nodes.MathBlock.paragraph_break_after"></a>

#### paragraph_break_after *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= True*

<a id="metaplasmos.conversion.nodes.MathBlock.accept"></a>

#### accept(visitor)

Dispatch the node to the visit method of its class.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#metaplasmos.conversion.nodes.NodeVisitor) *[**T* *]*) – Visitor that implements one method per node class.
* **Returns:**
  Value returned by the visit method, such as LaTeX for a LaTeX writer.
* **Return type:**
  T

<a id="metaplasmos.conversion.nodes.Callout"></a>

### *class* metaplasmos.conversion.nodes.Callout(callout_type, title, children=<factory>)

Bases: [`Node`](#metaplasmos.conversion.nodes.Node)

Callout block with an optional title.

<a id="metaplasmos.conversion.nodes.Callout.callout_type"></a>

#### callout_type *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="metaplasmos.conversion.nodes.Callout.title"></a>

#### title *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Text](#metaplasmos.conversion.nodes.Text) | [RawInline](#metaplasmos.conversion.nodes.RawInline) | [Code](#metaplasmos.conversion.nodes.Code) | [Math](#metaplasmos.conversion.nodes.Math) | [LineBreak](#metaplasmos.conversion.nodes.LineBreak) | [Strong](#metaplasmos.conversion.nodes.Strong) | [Emphasis](#metaplasmos.conversion.nodes.Emphasis) | [MarkedSpan](#metaplasmos.conversion.nodes.MarkedSpan) | [Link](#metaplasmos.conversion.nodes.Link) | [Citation](#metaplasmos.conversion.nodes.Citation) | [CrossReference](#metaplasmos.conversion.nodes.CrossReference) | [Footnote](#metaplasmos.conversion.nodes.Footnote) | [WikiLink](#metaplasmos.conversion.nodes.WikiLink) | [Image](#metaplasmos.conversion.nodes.Image) | [Quoted](#metaplasmos.conversion.nodes.Quoted) | [LeadIn](#metaplasmos.conversion.nodes.LeadIn)] | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="metaplasmos.conversion.nodes.Callout.children"></a>

#### children *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Node](#metaplasmos.conversion.nodes.Node)]*

<a id="metaplasmos.conversion.nodes.Callout.accept"></a>

#### accept(visitor)

Dispatch the node to the visit method of its class.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#metaplasmos.conversion.nodes.NodeVisitor) *[**T* *]*) – Visitor that implements one method per node class.
* **Returns:**
  Value returned by the visit method, such as LaTeX for a LaTeX writer.
* **Return type:**
  T

<a id="metaplasmos.conversion.nodes.Image"></a>

### *class* metaplasmos.conversion.nodes.Image(source_path, width_px)

Bases: [`Node`](#metaplasmos.conversion.nodes.Node)

Image written as an HTML tag, as a block or inside a paragraph.

<a id="metaplasmos.conversion.nodes.Image.source_path"></a>

#### source_path *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="metaplasmos.conversion.nodes.Image.width_px"></a>

#### width_px *: [int](https://docs.python.org/3/builtins/functions.html#int)*

<a id="metaplasmos.conversion.nodes.Image.accept"></a>

#### accept(visitor)

Dispatch the node to the visit method of its class.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#metaplasmos.conversion.nodes.NodeVisitor) *[**T* *]*) – Visitor that implements one method per node class.
* **Returns:**
  Value returned by the visit method, such as LaTeX for a LaTeX writer.
* **Return type:**
  T

<a id="metaplasmos.conversion.nodes.TableCell"></a>

### *class* metaplasmos.conversion.nodes.TableCell(children=<factory>, col_span=1, row_span=1)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Cell of a table, with the numbers of columns and of rows that it spans.

<a id="metaplasmos.conversion.nodes.TableCell.children"></a>

#### children *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Text](#metaplasmos.conversion.nodes.Text) | [RawInline](#metaplasmos.conversion.nodes.RawInline) | [Code](#metaplasmos.conversion.nodes.Code) | [Math](#metaplasmos.conversion.nodes.Math) | [LineBreak](#metaplasmos.conversion.nodes.LineBreak) | [Strong](#metaplasmos.conversion.nodes.Strong) | [Emphasis](#metaplasmos.conversion.nodes.Emphasis) | [MarkedSpan](#metaplasmos.conversion.nodes.MarkedSpan) | [Link](#metaplasmos.conversion.nodes.Link) | [Citation](#metaplasmos.conversion.nodes.Citation) | [CrossReference](#metaplasmos.conversion.nodes.CrossReference) | [Footnote](#metaplasmos.conversion.nodes.Footnote) | [WikiLink](#metaplasmos.conversion.nodes.WikiLink) | [Image](#metaplasmos.conversion.nodes.Image) | [Quoted](#metaplasmos.conversion.nodes.Quoted) | [LeadIn](#metaplasmos.conversion.nodes.LeadIn)]*

<a id="metaplasmos.conversion.nodes.TableCell.col_span"></a>

#### col_span *: [int](https://docs.python.org/3/builtins/functions.html#int)* *= 1*

<a id="metaplasmos.conversion.nodes.TableCell.row_span"></a>

#### row_span *: [int](https://docs.python.org/3/builtins/functions.html#int)* *= 1*

<a id="metaplasmos.conversion.nodes.Table"></a>

### *class* metaplasmos.conversion.nodes.Table(alignments, header, rows)

Bases: [`Node`](#metaplasmos.conversion.nodes.Node)

Table with a header row and body rows.

<a id="metaplasmos.conversion.nodes.Table.alignments"></a>

#### alignments *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

<a id="metaplasmos.conversion.nodes.Table.header"></a>

#### header *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[TableCell](#metaplasmos.conversion.nodes.TableCell)]*

<a id="metaplasmos.conversion.nodes.Table.rows"></a>

#### rows *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[list](https://docs.python.org/3/builtins/stdtypes.html#list)[[TableCell](#metaplasmos.conversion.nodes.TableCell)]]*

<a id="metaplasmos.conversion.nodes.Table.accept"></a>

#### accept(visitor)

Dispatch the node to the visit method of its class.

* **Parameters:**
  **visitor** ([*NodeVisitor*](#metaplasmos.conversion.nodes.NodeVisitor) *[**T* *]*) – Visitor that implements one method per node class.
* **Returns:**
  Value returned by the visit method, such as LaTeX for a LaTeX writer.
* **Return type:**
  T

<a id="metaplasmos.conversion.nodes.Inline"></a>

### metaplasmos.conversion.nodes.Inline

Node admitted in the content of a block.

alias of [`Text`](#metaplasmos.conversion.nodes.Text) | [`RawInline`](#metaplasmos.conversion.nodes.RawInline) | [`Code`](#metaplasmos.conversion.nodes.Code) | [`Math`](#metaplasmos.conversion.nodes.Math) | [`LineBreak`](#metaplasmos.conversion.nodes.LineBreak) | [`Strong`](#metaplasmos.conversion.nodes.Strong) | [`Emphasis`](#metaplasmos.conversion.nodes.Emphasis) | [`MarkedSpan`](#metaplasmos.conversion.nodes.MarkedSpan) | [`Link`](#metaplasmos.conversion.nodes.Link) | [`Citation`](#metaplasmos.conversion.nodes.Citation) | [`CrossReference`](#metaplasmos.conversion.nodes.CrossReference) | [`Footnote`](#metaplasmos.conversion.nodes.Footnote) | [`WikiLink`](#metaplasmos.conversion.nodes.WikiLink) | [`Image`](#metaplasmos.conversion.nodes.Image) | [`Quoted`](#metaplasmos.conversion.nodes.Quoted) | [`LeadIn`](#metaplasmos.conversion.nodes.LeadIn)

<a id="metaplasmos.conversion.nodes.NodeVisitor"></a>

### *class* metaplasmos.conversion.nodes.NodeVisitor

Bases: [`ABC`](https://docs.python.org/3/library/abc.html#abc.ABC), [`Generic`](https://docs.python.org/3/library/typing.html#typing.Generic)[`T`]

Visitor with one method per node class, each returning a value of type `T`.

<a id="metaplasmos.conversion.nodes.NodeVisitor.visit_document"></a>

#### *abstractmethod* visit_document(node)

Visit a document.

<a id="metaplasmos.conversion.nodes.NodeVisitor.visit_section"></a>

#### *abstractmethod* visit_section(node)

Visit a heading.

<a id="metaplasmos.conversion.nodes.NodeVisitor.visit_paragraph"></a>

#### *abstractmethod* visit_paragraph(node)

Visit a paragraph.

<a id="metaplasmos.conversion.nodes.NodeVisitor.visit_list"></a>

#### *abstractmethod* visit_list(node)

Visit a list.

<a id="metaplasmos.conversion.nodes.NodeVisitor.visit_list_item"></a>

#### *abstractmethod* visit_list_item(node)

Visit a list item.

<a id="metaplasmos.conversion.nodes.NodeVisitor.visit_code_block"></a>

#### *abstractmethod* visit_code_block(node)

Visit a code block.

<a id="metaplasmos.conversion.nodes.NodeVisitor.visit_block_quote"></a>

#### *abstractmethod* visit_block_quote(node)

Visit a quotation.

<a id="metaplasmos.conversion.nodes.NodeVisitor.visit_raw_block"></a>

#### *abstractmethod* visit_raw_block(node)

Visit a raw block.

<a id="metaplasmos.conversion.nodes.NodeVisitor.visit_horizontal_rule"></a>

#### *abstractmethod* visit_horizontal_rule(node)

Visit a horizontal rule.

<a id="metaplasmos.conversion.nodes.NodeVisitor.visit_math_block"></a>

#### *abstractmethod* visit_math_block(node)

Visit a display equation.

<a id="metaplasmos.conversion.nodes.NodeVisitor.visit_callout"></a>

#### *abstractmethod* visit_callout(node)

Visit a callout.

<a id="metaplasmos.conversion.nodes.NodeVisitor.visit_image"></a>

#### *abstractmethod* visit_image(node)

Visit an image.

<a id="metaplasmos.conversion.nodes.NodeVisitor.visit_table"></a>

#### *abstractmethod* visit_table(node)

Visit a table.

<a id="metaplasmos.conversion.nodes.NodeVisitor.visit_text"></a>

#### *abstractmethod* visit_text(node)

Visit literal text.

<a id="metaplasmos.conversion.nodes.NodeVisitor.visit_raw_inline"></a>

#### *abstractmethod* visit_raw_inline(node)

Visit raw content of an output format.

<a id="metaplasmos.conversion.nodes.NodeVisitor.visit_code"></a>

#### *abstractmethod* visit_code(node)

Visit inline code.

<a id="metaplasmos.conversion.nodes.NodeVisitor.visit_math"></a>

#### *abstractmethod* visit_math(node)

Visit an inline equation.

<a id="metaplasmos.conversion.nodes.NodeVisitor.visit_line_break"></a>

#### *abstractmethod* visit_line_break(node)

Visit a line break.

<a id="metaplasmos.conversion.nodes.NodeVisitor.visit_strong"></a>

#### *abstractmethod* visit_strong(node)

Visit strong emphasis.

<a id="metaplasmos.conversion.nodes.NodeVisitor.visit_emphasis"></a>

#### *abstractmethod* visit_emphasis(node)

Visit emphasis.

<a id="metaplasmos.conversion.nodes.NodeVisitor.visit_marked_span"></a>

#### *abstractmethod* visit_marked_span(node)

Visit a marked span.

<a id="metaplasmos.conversion.nodes.NodeVisitor.visit_link"></a>

#### *abstractmethod* visit_link(node)

Visit a link.

<a id="metaplasmos.conversion.nodes.NodeVisitor.visit_citation"></a>

#### *abstractmethod* visit_citation(node)

Visit a citation group.

<a id="metaplasmos.conversion.nodes.NodeVisitor.visit_cross_reference"></a>

#### *abstractmethod* visit_cross_reference(node)

Visit a cross-reference.

<a id="metaplasmos.conversion.nodes.NodeVisitor.visit_footnote"></a>

#### *abstractmethod* visit_footnote(node)

Visit a footnote.

<a id="metaplasmos.conversion.nodes.NodeVisitor.visit_wiki_link"></a>

#### *abstractmethod* visit_wiki_link(node)

Visit a wiki link.

<a id="metaplasmos.conversion.nodes.NodeVisitor.visit_quoted"></a>

#### *abstractmethod* visit_quoted(node)

Visit a quotation inside a paragraph.

<a id="metaplasmos.conversion.nodes.NodeVisitor.visit_lead_in"></a>

#### *abstractmethod* visit_lead_in(node)

Visit the lead-in of a paragraph.

<a id="module-metaplasmos.conversion.parser"></a>

<a id="parser"></a>

## Parser

Reading of Markdown blocks into the document model.

[`MarkdownParser`](#metaplasmos.conversion.parser.MarkdownParser) reads the blocks of a source over views of its lines, which keep their
source offsets inside every container. Merismos segments the whole source first, under the
contract `merismos:span-kinds@1`, and its regions decide the block kinds that it defines: the
front matter, the headings, the fenced and indented code, the display formulas and the
quotations, callouts included. The parser reads the other blocks itself: the lists, the tables,
the horizontal rules, the image lines and the paragraphs. The inline reader then reads the text of
each block from the regions of Merismos that lie in its lines.

<a id="metaplasmos.conversion.parser.BLOCK_KINDS"></a>

### metaplasmos.conversion.parser.BLOCK_KINDS *= frozenset({'fenced-code', 'heading', 'indented-code', 'quotation'})*

Kinds of the Merismos regions that open a block wherever they start a line.

<a id="metaplasmos.conversion.parser.MarkdownParser"></a>

### *class* metaplasmos.conversion.parser.MarkdownParser

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Read Markdown blocks into the document model; an `InlineParser` reads their text.

<a id="metaplasmos.conversion.parser.MarkdownParser.parse"></a>

#### parse(source, settings=None)

Read a Markdown source into a document titled by its first heading.

The reading runs [`read_body()`](#metaplasmos.conversion.parser.MarkdownParser.read_body), then [`take_first_heading()`](#metaplasmos.conversion.parser.MarkdownParser.take_first_heading).

* **Parameters:**
  * **source** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Markdown source.
  * **settings** ([*ReadConfig*](#metaplasmos.conversion.read_config.ReadConfig) *,* *optional*) – Settings of the reader; the default reads with the default settings.
* **Returns:**
  Document that holds the blocks of the source, titled by its first heading.
* **Return type:**
  [Document](#metaplasmos.conversion.nodes.Document)

<a id="metaplasmos.conversion.parser.MarkdownParser.read_body"></a>

#### read_body(source, settings=None)

Read a Markdown source into a document without a title.

A step between this reading and [`take_first_heading()`](#metaplasmos.conversion.parser.MarkdownParser.take_first_heading), such as the selection of a
part, sees every heading of the source.

* **Parameters:**
  * **source** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Markdown source.
  * **settings** ([*ReadConfig*](#metaplasmos.conversion.read_config.ReadConfig) *,* *optional*) – Settings of the reader; the default reads with the default settings.
* **Returns:**
  Document that holds every block of the source and its front matter.
* **Return type:**
  [Document](#metaplasmos.conversion.nodes.Document)

<a id="metaplasmos.conversion.parser.MarkdownParser.take_first_heading"></a>

#### *static* take_first_heading(document, settings=None)

Title a document by its first heading, and drop that heading if the settings ask.

* **Parameters:**
  * **document** ([*Document*](#metaplasmos.conversion.nodes.Document)) – Document that [`read_body()`](#metaplasmos.conversion.parser.MarkdownParser.read_body) returns, possibly reduced to a part.
  * **settings** ([*ReadConfig*](#metaplasmos.conversion.read_config.ReadConfig) *,* *optional*) – Settings of the reader, whose `headings.drop_first_heading` removes the first
    heading from the body.
* **Returns:**
  Document titled by its first heading; a dropped heading stays in
  `dropped_heading` for a writer of the source format.
* **Return type:**
  [Document](#metaplasmos.conversion.nodes.Document)

<a id="metaplasmos.conversion.parser.LABEL_MARKS"></a>

### metaplasmos.conversion.parser.LABEL_MARKS *= '.:;?!'*

Marks that can end a label; a mark absent from the terminators ends no lead-in.

<a id="module-metaplasmos.conversion.read_config"></a>

<a id="read-config"></a>

## Read Config

Settings of the readers: the block `read` of a specification.

Each group of [`ReadConfig`](#metaplasmos.conversion.read_config.ReadConfig) changes how a reader builds the document model from the
source, whatever the writer that receives the model. The group `records` serves the reader of
YAML records, which renders a record into Markdown for the Markdown reader; every other group
serves the Markdown reader. The settings that fix the output of the LaTeX writer live in
[`metaplasmos.conversion.latex_config`](#module-metaplasmos.conversion.latex_config).

<a id="metaplasmos.conversion.read_config.ParsingConfig"></a>

### *class* metaplasmos.conversion.read_config.ParsingConfig(strip_yaml_front_matter=False)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Treatment of the source before the blocks are read.

<a id="metaplasmos.conversion.read_config.ParsingConfig.strip_yaml_front_matter"></a>

#### strip_yaml_front_matter *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= False*

<a id="metaplasmos.conversion.read_config.ReadHeadingConfig"></a>

### *class* metaplasmos.conversion.read_config.ReadHeadingConfig(anchor_level=1, drop_first_heading=False)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Projection of the headings of one source into the model of one part.

* **Parameters:**
  * **anchor_level** ([*int*](https://docs.python.org/3/builtins/functions.html#int)) – Level of the source heading that becomes level 1 of the model; a heading above it
    also becomes level 1.
  * **drop_first_heading** ([*bool*](https://docs.python.org/3/builtins/functions.html#bool)) – Whether the first heading leaves the body. The first heading stays the title of the
    document in both cases.

<a id="metaplasmos.conversion.read_config.ReadHeadingConfig.anchor_level"></a>

#### anchor_level *: [int](https://docs.python.org/3/builtins/functions.html#int)* *= 1*

<a id="metaplasmos.conversion.read_config.ReadHeadingConfig.drop_first_heading"></a>

#### drop_first_heading *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= False*

<a id="metaplasmos.conversion.read_config.ReadHeadingConfig.relative_level"></a>

#### relative_level(source_level)

Return the level of a heading relative to the anchor, from 1.

<a id="metaplasmos.conversion.read_config.ReadInlineConfig"></a>

### *class* metaplasmos.conversion.read_config.ReadInlineConfig(marked_spans=<factory>, straight_quotes=False)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Markers of the marked spans, and the reading of straight double quotes.

* **Parameters:**
  * **marked_spans** (*Mapping* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* [*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *]*) – Marker of each marked span, by the name under which a writer renders the span.
  * **straight_quotes** ([*bool*](https://docs.python.org/3/builtins/functions.html#bool)) – Whether a text between two straight double quotes, `"text"`, is a quotation.

<a id="metaplasmos.conversion.read_config.ReadInlineConfig.marked_spans"></a>

#### marked_spans *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

<a id="metaplasmos.conversion.read_config.ReadInlineConfig.straight_quotes"></a>

#### straight_quotes *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= False*

<a id="metaplasmos.conversion.read_config.ReadParagraphConfig"></a>

### *class* metaplasmos.conversion.read_config.ReadParagraphConfig(lead_ins=False, lead_in_terminators=('.',), lead_in_qualifiers=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Reading of the lead-in that opens a paragraph.

* **Parameters:**
  * **lead_ins** ([*bool*](https://docs.python.org/3/builtins/functions.html#bool)) – Whether strong emphasis that opens a paragraph is the lead-in of the paragraph, such as
    `**Method.** We measure`.
  * **lead_in_terminators** ([*tuple*](https://docs.python.org/3/builtins/stdtypes.html#tuple) *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,*  *...* *]*) – Marks that end the label of a lead-in, inside or after the emphasis, or after its
    qualifier. Strong emphasis that ends with another mark of `.:;?!` is not a lead-in, and
    strong emphasis without a mark is a lead-in only when the line ends after it or a
    qualifier follows it.
  * **lead_in_qualifiers** ([*tuple*](https://docs.python.org/3/builtins/stdtypes.html#tuple) *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,*  *...* *]*) – Regular expressions of a qualifier written in parentheses after a lead-in, such as
    `draft` in `**Method** (draft).`; each pattern matches the whole text between the
    parentheses, and its first group, if any, is the qualifier.
* **Raises:**
  [**ValueError**](https://docs.python.org/3/builtins/exceptions.html#ValueError) – If a terminator is empty or holds only spaces.

<a id="metaplasmos.conversion.read_config.ReadParagraphConfig.lead_ins"></a>

#### lead_ins *: [bool](https://docs.python.org/3/builtins/functions.html#bool)* *= False*

<a id="metaplasmos.conversion.read_config.ReadParagraphConfig.lead_in_terminators"></a>

#### lead_in_terminators *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ('.',)*

<a id="metaplasmos.conversion.read_config.ReadParagraphConfig.lead_in_qualifiers"></a>

#### lead_in_qualifiers *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

<a id="metaplasmos.conversion.read_config.ReadCitationConfig"></a>

### *class* metaplasmos.conversion.read_config.ReadCitationConfig(bare_key_pattern=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Reading of citation keys written in brackets without `@`, such as `[doe2020]`.

<a id="metaplasmos.conversion.read_config.ReadCitationConfig.bare_key_pattern"></a>

#### bare_key_pattern *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

<a id="metaplasmos.conversion.read_config.ReadCrossReferenceConfig"></a>

### *class* metaplasmos.conversion.read_config.ReadCrossReferenceConfig(prefixes=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Prefixes of the labels that a cross-reference `@prefix:name` may target.

<a id="metaplasmos.conversion.read_config.ReadCrossReferenceConfig.prefixes"></a>

#### prefixes *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

<a id="metaplasmos.conversion.read_config.ReadCodeBlockConfig"></a>

### *class* metaplasmos.conversion.read_config.ReadCodeBlockConfig(raw_tex_languages=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Languages whose fenced code blocks hold raw TeX instead of code.

<a id="metaplasmos.conversion.read_config.ReadCodeBlockConfig.raw_tex_languages"></a>

#### raw_tex_languages *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

<a id="metaplasmos.conversion.read_config.ReadCodeBlockConfig.is_raw_tex"></a>

#### is_raw_tex(language)

Return whether the code block of a language holds raw TeX, ignoring case.

<a id="metaplasmos.conversion.read_config.ReadLabelConfig"></a>

### *class* metaplasmos.conversion.read_config.ReadLabelConfig(label_separator='-')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Separator of the identifiers derived from heading texts and internal link targets.

<a id="metaplasmos.conversion.read_config.ReadLabelConfig.label_separator"></a>

#### label_separator *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '-'*

<a id="metaplasmos.conversion.read_config.ReadWikiLinkConfig"></a>

### *class* metaplasmos.conversion.read_config.ReadWikiLinkConfig(label_separator='-')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Separator of the identifiers derived from the targets of wiki links.

<a id="metaplasmos.conversion.read_config.ReadWikiLinkConfig.label_separator"></a>

#### label_separator *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)* *= '-'*

<a id="metaplasmos.conversion.read_config.TemplateSource"></a>

### *class* metaplasmos.conversion.read_config.TemplateSource(path, package=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Location of the template of one type of record.

* **Parameters:**
  * **path** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Path of the template: relative to the folder of the specification, or, with
    `package`, relative to the root of that installed package.
  * **package** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Name of the installed package that holds the template, such as the producer of the
    record; `None` for a file of the consumer.

<a id="metaplasmos.conversion.read_config.TemplateSource.path"></a>

#### path *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="metaplasmos.conversion.read_config.TemplateSource.package"></a>

#### package *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

<a id="metaplasmos.conversion.read_config.TemplateSource.from_value"></a>

#### *classmethod* from_value(value, context)

Read a path, or a mapping `{package: <name>, path: <file>}`.

* **Raises:**
  * [**ValueError**](https://docs.python.org/3/builtins/exceptions.html#ValueError) – If the mapping holds another key, or lacks one of its two keys.
  * [**TypeError**](https://docs.python.org/3/builtins/exceptions.html#TypeError) – If the value is neither a string nor a mapping of strings.

<a id="metaplasmos.conversion.read_config.TemplateSource.to_value"></a>

#### to_value()

Write the location as [`from_value()`](#metaplasmos.conversion.read_config.TemplateSource.from_value) reads it.

<a id="metaplasmos.conversion.read_config.Scalar"></a>

### metaplasmos.conversion.read_config.Scalar *= str | int | float | bool*

a YAML string, number or boolean.

* **Type:**
  Value of a template parameter

<a id="metaplasmos.conversion.read_config.WORDING_ENTRY_KEYS"></a>

### metaplasmos.conversion.read_config.WORDING_ENTRY_KEYS *= frozenset({'interface', 'values', 'values_file'})*

Keys of the entry of one contract in `read.records.wording`.

<a id="metaplasmos.conversion.read_config.WordingEntry"></a>

### *class* metaplasmos.conversion.read_config.WordingEntry(values=<factory>, values_file=None, interface=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Values of the wording slots of the template of one contract.

* **Parameters:**
  * **values** (*Mapping* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* *Mapping* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* *Any* *]* *]*) – Value of each slot, by language tag then slot name: a string for a text slot, a mapping
    of identifiers to words for a table slot. The reader checks each value against the
    slots that the template declares.
  * **values_file** ([*TemplateSource*](#metaplasmos.conversion.read_config.TemplateSource) *|* *None*) – File of values, as a path relative to the folder of the specification or a file of a
    package; the values of the entry override its values, slot by slot.
  * **interface** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Slot interface that the values fill, such as `example-glossary@1`; the reader rejects
    the values when the template declares another interface.

<a id="metaplasmos.conversion.read_config.WordingEntry.values"></a>

#### values *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]]*

<a id="metaplasmos.conversion.read_config.WordingEntry.values_file"></a>

#### values_file *: [TemplateSource](#metaplasmos.conversion.read_config.TemplateSource) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

<a id="metaplasmos.conversion.read_config.WordingEntry.interface"></a>

#### interface *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

<a id="metaplasmos.conversion.read_config.as_wording_values"></a>

### metaplasmos.conversion.read_config.as_wording_values(value, context)

Read values by language tag and slot name, where `null` clears a value.

A null language, slot or table entry is left out, so that the value below it applies: the
value of the file of values, then the default of the template.

### Examples

```pycon
>>> as_wording_values({"fr": {"see": "Voir", "kinds": {"noun": "nom", "verb": None}}}, "v")
{'fr': {'see': 'Voir', 'kinds': {'noun': 'nom'}}}
```

<a id="metaplasmos.conversion.read_config.ReadRecordsConfig"></a>

### *class* metaplasmos.conversion.read_config.ReadRecordsConfig(templates=<factory>, parameters=<factory>, wording=<factory>)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Templates of the reader of YAML records, and the values of their parameters and wording.

* **Parameters:**
  * **templates** (*Mapping* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* [*TemplateSource*](#metaplasmos.conversion.read_config.TemplateSource) *]*) – Template of each type of record, by the contract that a record names in `_schema`,
    such as `example:recipe@1`.
  * **parameters** (*Mapping* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* *Mapping* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* [*Scalar*](#metaplasmos.conversion.read_config.Scalar) *]* *]*) – Values of the parameters that the template of each contract declares, by parameter
    name; the reader checks them against the declaration of the template.
  * **wording** (*Mapping* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* [*WordingEntry*](#metaplasmos.conversion.read_config.WordingEntry) *]*) – Values of the wording slots that the template of each contract declares.

<a id="metaplasmos.conversion.read_config.ReadRecordsConfig.templates"></a>

#### templates *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [TemplateSource](#metaplasmos.conversion.read_config.TemplateSource)]*

<a id="metaplasmos.conversion.read_config.ReadRecordsConfig.parameters"></a>

#### parameters *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [int](https://docs.python.org/3/builtins/functions.html#int) | [float](https://docs.python.org/3/builtins/functions.html#float) | [bool](https://docs.python.org/3/builtins/functions.html#bool)]]*

<a id="metaplasmos.conversion.read_config.ReadRecordsConfig.wording"></a>

#### wording *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [WordingEntry](#metaplasmos.conversion.read_config.WordingEntry)]*

<a id="metaplasmos.conversion.read_config.ReadConfig"></a>

### *class* metaplasmos.conversion.read_config.ReadConfig(parsing=<factory>, headings=<factory>, paragraphs=<factory>, inline=<factory>, citations=<factory>, cross_references=<factory>, code_blocks=<factory>, labels=<factory>, wiki_links=<factory>, records=<factory>)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Settings of the readers.

<a id="metaplasmos.conversion.read_config.ReadConfig.parsing"></a>

#### parsing *: [ParsingConfig](#metaplasmos.conversion.read_config.ParsingConfig)*

<a id="metaplasmos.conversion.read_config.ReadConfig.headings"></a>

#### headings *: [ReadHeadingConfig](#metaplasmos.conversion.read_config.ReadHeadingConfig)*

<a id="metaplasmos.conversion.read_config.ReadConfig.paragraphs"></a>

#### paragraphs *: [ReadParagraphConfig](#metaplasmos.conversion.read_config.ReadParagraphConfig)*

<a id="metaplasmos.conversion.read_config.ReadConfig.inline"></a>

#### inline *: [ReadInlineConfig](#metaplasmos.conversion.read_config.ReadInlineConfig)*

<a id="metaplasmos.conversion.read_config.ReadConfig.citations"></a>

#### citations *: [ReadCitationConfig](#metaplasmos.conversion.read_config.ReadCitationConfig)*

<a id="metaplasmos.conversion.read_config.ReadConfig.cross_references"></a>

#### cross_references *: [ReadCrossReferenceConfig](#metaplasmos.conversion.read_config.ReadCrossReferenceConfig)*

<a id="metaplasmos.conversion.read_config.ReadConfig.code_blocks"></a>

#### code_blocks *: [ReadCodeBlockConfig](#metaplasmos.conversion.read_config.ReadCodeBlockConfig)*

<a id="metaplasmos.conversion.read_config.ReadConfig.labels"></a>

#### labels *: [ReadLabelConfig](#metaplasmos.conversion.read_config.ReadLabelConfig)*

<a id="metaplasmos.conversion.read_config.ReadConfig.wiki_links"></a>

#### wiki_links *: [ReadWikiLinkConfig](#metaplasmos.conversion.read_config.ReadWikiLinkConfig)*

<a id="metaplasmos.conversion.read_config.ReadConfig.records"></a>

#### records *: [ReadRecordsConfig](#metaplasmos.conversion.read_config.ReadRecordsConfig)*

<a id="metaplasmos.conversion.read_config.ReadConfig.from_dict"></a>

#### *classmethod* from_dict(data, context='read')

Read the block `read`, where an absent key keeps its default.

* **Raises:**
  * [**ValueError**](https://docs.python.org/3/builtins/exceptions.html#ValueError) – If the block holds an unknown key, if two marked spans share a marker, or if
        `records.parameters` or `records.wording` sets values for a contract without
        a template.
  * [**TypeError**](https://docs.python.org/3/builtins/exceptions.html#TypeError) – If a value has the wrong type.

<a id="metaplasmos.conversion.read_config.ReadConfig.to_dict"></a>

#### to_dict()

Write the settings as the plain values of the block `read`.

<a id="module-metaplasmos.conversion.record_templates"></a>

<a id="record-templates"></a>

## Record Templates

Declarations of a record template: its contract, parameters, wording slots and files.

A record template opens with the comment of its template contract, such as
`{# metaplasmos:record-template@3 #}`. Under `@2` and `@3`, a comment `parameters` may
follow it, and under `@3` a comment `wording`, in either order. The comment `wording`
declares the *wording slots* of the template: each fixed text that the template prints, with its
default and, for a text with fields, its placeholders.

Under `@3`, one pass over the files that the template imports, includes or extends reads the
contract and the slots of each. Each file declares the slots that it reads, the slots of all the
files combine into one set, and only the main template carries the `interface` and the
`language` of that set. [`read_template_declarations()`](#metaplasmos.conversion.record_templates.read_template_declarations) returns the declarations without
rendering a record, so that a producer can compare its guide with them.

<a id="metaplasmos.conversion.record_templates.TEMPLATE_CONTRACT_V1"></a>

### metaplasmos.conversion.record_templates.TEMPLATE_CONTRACT_V1 *= 'metaplasmos:record-template@1'*

Contract of the variable `record` and the four filters.

<a id="metaplasmos.conversion.record_templates.TEMPLATE_CONTRACT_V2"></a>

### metaplasmos.conversion.record_templates.TEMPLATE_CONTRACT_V2 *= 'metaplasmos:record-template@2'*

Contract `@1` and the variable `parameters`.

<a id="metaplasmos.conversion.record_templates.TEMPLATE_CONTRACT"></a>

### metaplasmos.conversion.record_templates.TEMPLATE_CONTRACT *= 'metaplasmos:record-template@3'*

the contract `@2`, the global `wording` and the global `parameters`.

* **Type:**
  Latest contract

<a id="metaplasmos.conversion.record_templates.TEMPLATE_CONTRACTS"></a>

### metaplasmos.conversion.record_templates.TEMPLATE_CONTRACTS *= ('metaplasmos:record-template@1', 'metaplasmos:record-template@2', 'metaplasmos:record-template@3')*

Contracts that the reader implements, in their order; a template declares one of them.

<a id="metaplasmos.conversion.record_templates.CONTRACT_NAMES"></a>

### metaplasmos.conversion.record_templates.CONTRACT_NAMES *= {'parameters': 'metaplasmos:record-template@2', 'wording': 'metaplasmos:record-template@3'}*

Variable of a template, mapped to the first contract that defines it.

<a id="metaplasmos.conversion.record_templates.CONTRACT_FILTERS"></a>

### metaplasmos.conversion.record_templates.CONTRACT_FILTERS *= {'bullet_list': 'metaplasmos:record-template@1', 'collapse_ranges': 'metaplasmos:record-template@3', 'escape_markdown': 'metaplasmos:record-template@1', 'heading': 'metaplasmos:record-template@1', 'join_list': 'metaplasmos:record-template@3', 'lead_in': 'metaplasmos:record-template@3', 'shift_headings': 'metaplasmos:record-template@1'}*

Filter of a template contract, mapped to the first contract that defines it; the reader
registers each filter under its contract and the later ones.

<a id="metaplasmos.conversion.record_templates.PARAMETER_KEYS"></a>

### metaplasmos.conversion.record_templates.PARAMETER_KEYS *= frozenset({'choices', 'default'})*

Keys of the declaration of one template parameter.

<a id="metaplasmos.conversion.record_templates.SLOT_KEYS"></a>

### metaplasmos.conversion.record_templates.SLOT_KEYS *= frozenset({'default', 'placeholders'})*

Keys of the declaration of one wording slot.

<a id="metaplasmos.conversion.record_templates.TemplateParameter"></a>

### *class* metaplasmos.conversion.record_templates.TemplateParameter(name, default=None, choices=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Declaration of one parameter of a template, read from its comment `parameters`.

* **Parameters:**
  * **name** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Name that the template reads as `parameters.<name>`.
  * **default** ([*Scalar*](#metaplasmos.conversion.read_config.Scalar) *|* *None*) – Value when the spec sets none; `None` for a required parameter.
  * **choices** ([*tuple*](https://docs.python.org/3/builtins/stdtypes.html#tuple) *[*[*Scalar*](#metaplasmos.conversion.read_config.Scalar) *,*  *...* *]*) – Values that the parameter admits; empty for any value of the kind of the default.

<a id="metaplasmos.conversion.record_templates.TemplateParameter.name"></a>

#### name *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="metaplasmos.conversion.record_templates.TemplateParameter.default"></a>

#### default *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [int](https://docs.python.org/3/builtins/functions.html#int) | [float](https://docs.python.org/3/builtins/functions.html#float) | [bool](https://docs.python.org/3/builtins/functions.html#bool) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

<a id="metaplasmos.conversion.record_templates.TemplateParameter.choices"></a>

#### choices *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str) | [int](https://docs.python.org/3/builtins/functions.html#int) | [float](https://docs.python.org/3/builtins/functions.html#float) | [bool](https://docs.python.org/3/builtins/functions.html#bool), ...]* *= ()*

<a id="metaplasmos.conversion.record_templates.TemplateParameter.required"></a>

#### *property* required *: [bool](https://docs.python.org/3/builtins/functions.html#bool)*

Whether the spec must set the value, since the template declares no default.

<a id="metaplasmos.conversion.record_templates.TemplateParameter.to_dict"></a>

#### to_dict()

Write the declaration as the comment `parameters` holds it.

<a id="metaplasmos.conversion.record_templates.WordingSlot"></a>

### *class* metaplasmos.conversion.record_templates.WordingSlot(name, default, placeholders=(), file=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Declaration of one wording slot: a position of fixed text in a template.

* **Parameters:**
  * **name** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Name that the template reads as `wording.<name>`.
  * **default** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *Mapping* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* [*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *]*) – Text of the slot, or, for a table slot, the word of each identifier.
  * **placeholders** ([*tuple*](https://docs.python.org/3/builtins/stdtypes.html#tuple) *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,*  *...* *]*) – Fields of a text slot, in the `str.format` syntax; empty for a table slot.
  * **file** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Template file that declares the slot, or `None` for a slot that every interface
    `@3` includes.

<a id="metaplasmos.conversion.record_templates.WordingSlot.name"></a>

#### name *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="metaplasmos.conversion.record_templates.WordingSlot.default"></a>

#### default *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

<a id="metaplasmos.conversion.record_templates.WordingSlot.placeholders"></a>

#### placeholders *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

<a id="metaplasmos.conversion.record_templates.WordingSlot.file"></a>

#### file *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

<a id="metaplasmos.conversion.record_templates.WordingSlot.kind"></a>

#### *property* kind *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

`text` for a slot whose default is a string, `table` for a mapping.

<a id="metaplasmos.conversion.record_templates.WordingSlot.to_dict"></a>

#### to_dict()

Write the declaration, with the file that declares it.

<a id="metaplasmos.conversion.record_templates.IMPLICIT_SLOTS"></a>

### metaplasmos.conversion.record_templates.IMPLICIT_SLOTS *= {'list_separator': WordingSlot(name='list_separator', default=', ', placeholders=(), file=None), 'range_separator': WordingSlot(name='range_separator', default='–', placeholders=(), file=None)}*

Slots that every interface `@3` includes, with their defaults; a template declares neither.

<a id="metaplasmos.conversion.record_templates.WordingDeclaration"></a>

### *class* metaplasmos.conversion.record_templates.WordingDeclaration(interface, language, slots=<factory>)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Wording slots of a template and of the files that it loads.

* **Parameters:**
  * **interface** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Identifier of the slot interface, such as `example-glossary@1`; `None` when the
    template holds no comment `wording`.
  * **language** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Language tag of the defaults; `None` when the template holds no comment `wording`.
  * **slots** (*Mapping* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* [*WordingSlot*](#metaplasmos.conversion.record_templates.WordingSlot) *]*) – Every slot of the interface, the implicit slots included.

<a id="metaplasmos.conversion.record_templates.WordingDeclaration.interface"></a>

#### interface *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="metaplasmos.conversion.record_templates.WordingDeclaration.language"></a>

#### language *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="metaplasmos.conversion.record_templates.WordingDeclaration.slots"></a>

#### slots *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [WordingSlot](#metaplasmos.conversion.record_templates.WordingSlot)]*

<a id="metaplasmos.conversion.record_templates.WordingDeclaration.to_dict"></a>

#### to_dict()

Write the interface, the language and each slot.

<a id="metaplasmos.conversion.record_templates.TemplateDeclarations"></a>

### *class* metaplasmos.conversion.record_templates.TemplateDeclarations(contract, parameters=<factory>, wording=None, files=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Declarations of a record template and of the files that it loads.

* **Parameters:**
  * **contract** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Template contract that the main template declares.
  * **parameters** (*Mapping* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* [*TemplateParameter*](#metaplasmos.conversion.record_templates.TemplateParameter) *]*) – Parameters that the main template declares; empty under `@1`.
  * **wording** ([*WordingDeclaration*](#metaplasmos.conversion.record_templates.WordingDeclaration) *|* *None*) – Wording slots under `@3`; `None` under `@1` and `@2`.
  * **files** ([*tuple*](https://docs.python.org/3/builtins/stdtypes.html#tuple) *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,*  *...* *]*) – Main template, then each file that it imports, includes or extends, under `@3`, as
    names in the folder of the main template.

<a id="metaplasmos.conversion.record_templates.TemplateDeclarations.contract"></a>

#### contract *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="metaplasmos.conversion.record_templates.TemplateDeclarations.parameters"></a>

#### parameters *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [TemplateParameter](#metaplasmos.conversion.record_templates.TemplateParameter)]*

<a id="metaplasmos.conversion.record_templates.TemplateDeclarations.wording"></a>

#### wording *: [WordingDeclaration](#metaplasmos.conversion.record_templates.WordingDeclaration) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

<a id="metaplasmos.conversion.record_templates.TemplateDeclarations.files"></a>

#### files *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

<a id="metaplasmos.conversion.record_templates.TemplateDeclarations.to_dict"></a>

#### to_dict()

Write the declarations as plain values, such as for a YAML or a JSON output.

<a id="metaplasmos.conversion.record_templates.locate"></a>

### metaplasmos.conversion.record_templates.locate(source, base_dir, owner)

Return the file of a template or a file of values, from a path or from a package.

* **Parameters:**
  * **source** ([*TemplateSource*](#metaplasmos.conversion.read_config.TemplateSource)) – Path of the file, relative to `base_dir` or to the root of its package.
  * **base_dir** (*Path* *|* *None*) – Folder against which a relative path resolves; `None` keeps the path as written.
  * **owner** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Kind of the file, such as `template`, named in the errors.
* **Raises:**
  * [**TemplateNotFoundError**](#metaplasmos.conversion.exceptions.TemplateNotFoundError) – If the file does not exist.
  * [**PackageNotFoundError**](#metaplasmos.conversion.exceptions.PackageNotFoundError) – If the package is not installed, or is not a folder on disk.

<a id="metaplasmos.conversion.record_templates.read_template_declarations"></a>

### metaplasmos.conversion.record_templates.read_template_declarations(path, package=None, base_dir=None)

Return the declarations of a record template and of the files that it loads.

* **Parameters:**
  * **path** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *Path*) – File of the template, or, with `package`, its path inside that package.
  * **package** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Installed package that holds the template, such as the producer of a record.
  * **base_dir** (*Path* *|* *None*) – Folder against which a relative `path` resolves; `None` keeps the path as written.
* **Returns:**
  Contract, parameters and wording slots, with the names of the files read.
* **Return type:**
  [TemplateDeclarations](#metaplasmos.conversion.record_templates.TemplateDeclarations)
* **Raises:**
  * [**TemplateNotFoundError**](#metaplasmos.conversion.exceptions.TemplateNotFoundError) – If the template or a file that it loads is missing.
  * [**PackageNotFoundError**](#metaplasmos.conversion.exceptions.PackageNotFoundError) – If `package` is not installed.
  * [**RecordError**](#metaplasmos.conversion.exceptions.RecordError) – If a declaration is invalid.

### Examples

```pycon
>>> import tempfile
>>> folder = Path(tempfile.mkdtemp())
>>> _ = (folder / "note.md.j2").write_text(
...     "{# metaplasmos:record-template@3 #}\n"
...     "{# wording:\n  interface: example-note@1\n  language: en\n"
...     "  slots: {see: {default: 'See {entries}.', placeholders: [entries]}} #}\n"
...     "{{ wording.see(entries=record.refs | join(', ')) }}\n"
... )
>>> declarations = read_template_declarations(folder / "note.md.j2")
>>> declarations.wording.slots["see"].placeholders, declarations.files
(('entries',), ('note.md.j2',))
```

<a id="metaplasmos.conversion.record_templates.read_declarations"></a>

### metaplasmos.conversion.record_templates.read_declarations(environment, name)

Return the declarations of the template `name` of an environment and of its files.

* **Raises:**
  [**RecordError**](#metaplasmos.conversion.exceptions.RecordError) – If a declaration is invalid, if a file reads a name of a later contract, or, under
      `@3`, if a loaded file breaks a rule of its declarations.

<a id="metaplasmos.conversion.record_templates.check_contract"></a>

### metaplasmos.conversion.record_templates.check_contract(text, name)

Return the template contract that the first comment of a template declares.

* **Raises:**
  [**RecordError**](#metaplasmos.conversion.exceptions.RecordError) – If the template opens without the comment, or declares a contract that the reader does
      not implement.

<a id="metaplasmos.conversion.record_templates.declared_parameters"></a>

### metaplasmos.conversion.record_templates.declared_parameters(text, name)

Read the comment `parameters` that follows the contract comment of a template.

A template without that comment declares no parameter.

### Examples

```pycon
>>> text = "{# metaplasmos:record-template@2 #}\n{# parameters:\n  form: {default: short} #}"
>>> declared_parameters(text, "note.md.j2")
{'form': TemplateParameter(name='form', default='short', choices=())}
```

<a id="metaplasmos.conversion.record_templates.parse_parameters"></a>

### metaplasmos.conversion.record_templates.parse_parameters(body, name)

Read the YAML body of a comment `parameters`.

<a id="metaplasmos.conversion.record_templates.format_fields"></a>

### metaplasmos.conversion.record_templates.format_fields(text, context)

Return the fields of a text in the `str.format` syntax, each a plain name.

* **Raises:**
  [**RecordError**](#metaplasmos.conversion.exceptions.RecordError) – If the text is not a valid format string, or if a field is empty or positional, or
      holds an attribute, an index, a conversion or a format specification.

### Examples

```pycon
>>> format_fields("See {entries} and {{braces}}.", "slot see")
('entries',)
```

<a id="module-metaplasmos.conversion.records"></a>

<a id="records"></a>

## Records

Reader of YAML records: a record and its template become Markdown for the Markdown reader.

A producer owns its records and their schema; a consumer names, in `read.records.templates`,
the template of each type of record, by the contract that the record names in `_schema`. The
template renders the record into Markdown with Jinja, and the Markdown reader reads the result.
The reader holds no knowledge of any schema of a record.

The template contract `metaplasmos:record-template@1` gives a template one variable,
`record`, the parsed YAML mapping, whose fields a template reads as `record.<name>`, and four
filters:

- `escape_markdown` makes a value read as literal text, whatever characters it holds;
- `heading(level)` writes a value as a heading at a level of the model;
- `shift_headings(n)` lowers by `n` levels every heading of a Markdown value;
- `bullet_list` writes each item of a sequence as a list item.

Each template opens with the comment `{# metaplasmos:record-template@1 #}`.

The contract `metaplasmos:record-template@2` adds the variable `parameters`. A template
declares its parameters in a second comment, `{# parameters: ... #}`, whose YAML maps each
name to `{default: <value>, choices: [<value>, ...]}`; a parameter without `default` is
required. The spec sets the values in `read.records.parameters.<contract>.<name>`, and the
reader binds each declared parameter to its value or its default before the template renders.

The contract `metaplasmos:record-template@3` adds the global `wording`, whose slots a
comment `{# wording: ... #}` declares, and makes `parameters` a global, so that a macro
imported without context reads both. [`metaplasmos.conversion.record_templates`](#module-metaplasmos.conversion.record_templates) reads the
declarations, and [`metaplasmos.conversion.wording`](#module-metaplasmos.conversion.wording) checks and prints the values. The
contract also adds three filters, whose punctuation is wording:

- `join_list` joins texts with the slot `list_separator`;
- `collapse_ranges` prints each range of consecutive items as its ends, around the slot
  `range_separator`;
- `lead_in(terminator, qualifier=none)` declares the label of a lead-in, which
  [`restore_literals()`](#metaplasmos.conversion.records.restore_literals) builds into the model.

The dialect of the Markdown reader keeps some escapes as raw TeX, such as `\[` and `\\`,
so no Markdown escape makes every character literal. `escape_markdown` therefore writes one
private-use character of plane 16 in place of each value, and [`restore_literals()`](#metaplasmos.conversion.records.restore_literals) replaces
each such character by a literal text node once the Markdown reader has built the model.

<a id="metaplasmos.conversion.records.RECORD_SUFFIXES"></a>

### metaplasmos.conversion.records.RECORD_SUFFIXES *= frozenset({'.yaml', '.yml'})*

File suffixes of the sources that the reader of records reads instead of the Markdown reader.

<a id="metaplasmos.conversion.records.MAX_HEADING_LEVEL"></a>

### metaplasmos.conversion.records.MAX_HEADING_LEVEL *= 6*

Deepest heading that Markdown writes with `#` signs.

<a id="metaplasmos.conversion.records.RenderedRecord"></a>

### *class* metaplasmos.conversion.records.RenderedRecord(markdown, literals=(), template=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Markdown rendered from a record, with the values that stand behind its markers.

* **Parameters:**
  * **markdown** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Markdown for the Markdown reader.
  * **literals** ([*tuple*](https://docs.python.org/3/builtins/stdtypes.html#tuple) *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,*  *...* *]*) – Value of each marker that `escape_markdown` wrote, in the order of the markers.
  * **template** (*Path* *|* *None*) – File of the template, from a path or from a package, or `None` for a source that is
    no record; an output must not overwrite it.

<a id="metaplasmos.conversion.records.RenderedRecord.markdown"></a>

#### markdown *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="metaplasmos.conversion.records.RenderedRecord.literals"></a>

#### literals *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]* *= ()*

<a id="metaplasmos.conversion.records.RenderedRecord.template"></a>

#### template *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

<a id="metaplasmos.conversion.records.is_record"></a>

### metaplasmos.conversion.records.is_record(path)

Return whether the reader of records reads the file, by its suffix.

### Examples

```pycon
>>> is_record(Path("round.yml")), is_record(Path("notes.md"))
(True, False)
```

<a id="metaplasmos.conversion.records.RecordsReader"></a>

### *class* metaplasmos.conversion.records.RecordsReader(settings, base_dir=None, language=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Render YAML records into Markdown through the templates of `read.records`.

* **Parameters:**
  * **settings** ([*ReadConfig*](#metaplasmos.conversion.read_config.ReadConfig)) – Settings of the readers; the filters read its headings, and its group `records`
    names the templates.
  * **base_dir** (*Path* *|* *None*) – Folder against which a relative path of a template or of a file of values resolves,
    such as the folder of the specification; `None` keeps the path as written.
  * **language** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Language tag that selects the values of the wording slots; `None` prints the defaults.

<a id="metaplasmos.conversion.records.RecordsReader.render"></a>

#### render(path)

Render the record of a file into Markdown with the template of its contract.

* **Raises:**
  [**RecordError**](#metaplasmos.conversion.exceptions.RecordError) – If the file holds no mapping with a string `_schema`, if no template is named for
      its contract, if the template does not declare a template contract, if the values
      of `read.records.parameters` or `read.records.wording` do not match the
      declarations of the template, or if the rendering fails. A missing file raises
      [`TemplateNotFoundError`](#metaplasmos.conversion.exceptions.TemplateNotFoundError), and a missing
      package [`PackageNotFoundError`](#metaplasmos.conversion.exceptions.PackageNotFoundError).

<a id="metaplasmos.conversion.records.restore_literals"></a>

### metaplasmos.conversion.records.restore_literals(document, literals, settings)

Replace each marker of `escape_markdown` by its value, read as literal text.

A text node that holds markers becomes the text before each marker, a literal text node
with the value, and the text after it. A marker in any other text of the model becomes its
value. A heading, a link to a heading and a wikilink whose text held a marker take the
identifier that the Markdown reader derives from the restored text.

* **Parameters:**
  * **document** ([*Document*](#metaplasmos.conversion.nodes.Document)) – Model that the Markdown reader built from a rendered record.
  * **literals** (*Sequence* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *]*) – Value of each marker, as [`RenderedRecord`](#metaplasmos.conversion.records.RenderedRecord) holds them.
  * **settings** ([*ReadConfig*](#metaplasmos.conversion.read_config.ReadConfig)) – Settings of the readers, whose separators the derived identifiers use.
* **Returns:**
  * *Document* – Model without markers.
  * A paragraph that opens with a label of the filter `lead_in` first becomes a paragraph that
  * opens with a `LeadIn`, with the terminator and the qualifier that the filter stored.
* **Raises:**
  [**RecordError**](#metaplasmos.conversion.exceptions.RecordError) – If a lead-in of `lead_in` does not open a paragraph, if its label does not close every
      emphasis and link that it opens, if its label is empty or ends with whitespace, with its
      terminator or with a mark of [`LABEL_MARKS`](#metaplasmos.conversion.parser.LABEL_MARKS), or if a
      character of plane 16 remains in the restored model, so that no reserved character
      reaches an output.
* **Return type:**
  [*Document*](#metaplasmos.conversion.nodes.Document)

<a id="module-metaplasmos.conversion.registry"></a>

<a id="registry"></a>

## Registry

Registry for conversion transforms.

The module-level `_TRANSFORMS` dict acts as the default global registry.
Use [`clear_transforms()`](#metaplasmos.conversion.registry.clear_transforms) (or [`snapshot_transforms()`](#metaplasmos.conversion.registry.snapshot_transforms) /
[`restore_transforms()`](#metaplasmos.conversion.registry.restore_transforms)) for test isolation and lifecycle control.

<a id="metaplasmos.conversion.registry.TransformRegistry"></a>

### *class* metaplasmos.conversion.registry.TransformRegistry(transforms=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Explicit registry for named AST transforms.

<a id="metaplasmos.conversion.registry.TransformRegistry.register"></a>

#### register(name, transform, \*, overwrite=False)

Store a transform under a name.

* **Raises:**
  [**KeyError**](https://docs.python.org/3/builtins/exceptions.html#KeyError) – If the name is registered and overwrite is false.

<a id="metaplasmos.conversion.registry.TransformRegistry.get"></a>

#### get(name)

Return the transform registered under a name.

* **Raises:**
  [**KeyError**](https://docs.python.org/3/builtins/exceptions.html#KeyError) – If the name is not registered.

<a id="metaplasmos.conversion.registry.TransformRegistry.list"></a>

#### list()

Return the registered names in alphabetical order.

<a id="metaplasmos.conversion.registry.TransformRegistry.resolve"></a>

#### resolve(names)

Return the transforms of several names, in the order of the names.

<a id="metaplasmos.conversion.registry.TransformRegistry.clear"></a>

#### clear()

Remove every registered transform.

<a id="metaplasmos.conversion.registry.TransformRegistry.snapshot"></a>

#### snapshot()

Return a shallow copy of the registered transforms.

<a id="metaplasmos.conversion.registry.TransformRegistry.restore"></a>

#### restore(snapshot)

Replace the registered transforms with those of a snapshot.

<a id="metaplasmos.conversion.registry.register_transform"></a>

### metaplasmos.conversion.registry.register_transform(name, transform, \*, overwrite=False)

Register a transform by name.

<a id="metaplasmos.conversion.registry.get_transform"></a>

### metaplasmos.conversion.registry.get_transform(name)

Retrieve a transform by name.

<a id="metaplasmos.conversion.registry.list_transforms"></a>

### metaplasmos.conversion.registry.list_transforms()

List registered transform names.

<a id="metaplasmos.conversion.registry.resolve_transforms"></a>

### metaplasmos.conversion.registry.resolve_transforms(names)

Resolve names into transform callables.

<a id="metaplasmos.conversion.registry.clear_transforms"></a>

### metaplasmos.conversion.registry.clear_transforms()

Remove all registered transforms.

Useful in test teardown to prevent cross-test pollution.

<a id="metaplasmos.conversion.registry.snapshot_transforms"></a>

### metaplasmos.conversion.registry.snapshot_transforms()

Return a shallow copy of the current registry.

Pair with [`restore_transforms()`](#metaplasmos.conversion.registry.restore_transforms) for save/restore semantics in tests.

<a id="metaplasmos.conversion.registry.restore_transforms"></a>

### metaplasmos.conversion.registry.restore_transforms(snapshot)

Replace the global registry with a previous snapshot.

<a id="metaplasmos.conversion.registry.get_default_registry"></a>

### metaplasmos.conversion.registry.get_default_registry()

Return the process-local default transform registry.

<a id="module-metaplasmos.conversion.transforms"></a>

<a id="transforms"></a>

## Transforms

Transformation pipeline for AST manipulation, and the selection of a part of a document.

<a id="metaplasmos.conversion.transforms.Transform"></a>

### *class* metaplasmos.conversion.transforms.Transform(\*args, \*\*kwargs)

Bases: [`Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol)

Callable transform that returns a new Document.

<a id="metaplasmos.conversion.transforms.apply_transforms"></a>

### metaplasmos.conversion.transforms.apply_transforms(document, transforms)

Apply transforms sequentially to the document.

<a id="metaplasmos.conversion.transforms.HeadingSelection"></a>

### *class* metaplasmos.conversion.transforms.HeadingSelection(path, level=1)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Heading of a source that a part keeps, together with its subtree.

* **Parameters:**
  * **path** ([*tuple*](https://docs.python.org/3/builtins/stdtypes.html#tuple) *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,*  *...* *]*) – Texts of the headings from the outermost one to the selected one, as Obsidian joins
    them with `#` in a link to a nested heading. Each text after the first names a
    heading below the previous one, at any depth.
  * **level** ([*int*](https://docs.python.org/3/builtins/functions.html#int) *|* *None*) – Level that the selected heading takes, from 1 for the top section; `None` keeps the
    level of the heading in the source.

<a id="metaplasmos.conversion.transforms.HeadingSelection.path"></a>

#### path *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]*

<a id="metaplasmos.conversion.transforms.HeadingSelection.level"></a>

#### level *: [int](https://docs.python.org/3/builtins/functions.html#int) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= 1*

<a id="metaplasmos.conversion.transforms.HeadingSelection.label"></a>

#### *property* label *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

Heading path as a spec writes it.

<a id="metaplasmos.conversion.transforms.select_heading"></a>

### metaplasmos.conversion.transforms.select_heading(document, selection)

Keep one heading of a document and its subtree, and shift their levels.

The subtree of a heading runs to the next heading whose level number is less than or equal
to its own. Every heading of the subtree shifts by the number of levels that brings the
selected heading to `selection.level`.

* **Parameters:**
  * **document** ([*Document*](#metaplasmos.conversion.nodes.Document)) – Document read without its title, before its first heading is taken.
  * **selection** ([*HeadingSelection*](#metaplasmos.conversion.transforms.HeadingSelection)) – Heading path and level of the part.
* **Returns:**
  Document that holds the selected heading and its subtree.
* **Return type:**
  [Document](#metaplasmos.conversion.nodes.Document)
* **Raises:**
  [**SelectionError**](#metaplasmos.conversion.exceptions.SelectionError) – If no heading or more than one heading matches the path.

### Examples

```pycon
>>> from metaplasmos.conversion.parser import MarkdownParser
>>> body = MarkdownParser().read_body("# A\n\n## B\n\nText.\n\n## C\n")
>>> part = select_heading(body, HeadingSelection(("A", "B")))
>>> [(node.level, node.text) for node in part.children if isinstance(node, Section)]
[(1, 'B')]
```

<a id="module-metaplasmos.conversion.wording"></a>

<a id="wording"></a>

## Wording

Values of the wording slots of a record template: their files, their checks and their reads.

The template declares its slots, as [`metaplasmos.conversion.record_templates`](#module-metaplasmos.conversion.record_templates) reads them;
the specification supplies values per language in `read.records.wording`, and the key
`language` selects one language. The reader checks every value against the declared slots
before the template renders, then gives the template the global `wording`:

- a text slot without placeholders prints as `{{ wording.name }}`;
- a text slot with placeholders is called with one keyword argument per placeholder;
- a table slot is indexed by an identifier, and returns `none` for an identifier it lacks.

The fixed text of a value prints as literal text, whereas the text passed to a placeholder reads
as Markdown.

<a id="metaplasmos.conversion.wording.WORDING_VALUES_SCHEMA"></a>

### metaplasmos.conversion.wording.WORDING_VALUES_SCHEMA *= 'metaplasmos:wording-values@1'*

Format of a file of values, declared by its first key `_schema`.

<a id="metaplasmos.conversion.wording.VALUES_FILE_KEYS"></a>

### metaplasmos.conversion.wording.VALUES_FILE_KEYS *= frozenset({'_schema', 'interface', 'values'})*

Keys of a file of values.

<a id="metaplasmos.conversion.wording.ValueSet"></a>

### *class* metaplasmos.conversion.wording.ValueSet(values, interfaces=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Values of the slots of one contract, with the place that each comes from.

* **Parameters:**
  * **values** (*Mapping* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* *Mapping* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* *Any* *]* *]*) – Value of each slot, by language tag then slot name: the values of the file, overridden
    slot by slot, and entry by entry in a table, by the values of the specification.
  * **interfaces** ([*tuple*](https://docs.python.org/3/builtins/stdtypes.html#tuple) *[*[*tuple*](https://docs.python.org/3/builtins/stdtypes.html#tuple) *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* [*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *]* *,*  *...* *]*) – Interface named by each source of values, with the key or the file that names it.

<a id="metaplasmos.conversion.wording.ValueSet.values"></a>

#### values *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]]*

<a id="metaplasmos.conversion.wording.ValueSet.interfaces"></a>

#### interfaces *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)], ...]* *= ()*

<a id="metaplasmos.conversion.wording.load_values"></a>

### metaplasmos.conversion.wording.load_values(entry, contract, base_dir)

Return the values of a contract: its file of values, under the values of the entry.

* **Raises:**
  * [**TemplateNotFoundError**](#metaplasmos.conversion.exceptions.TemplateNotFoundError) – If the file of values is missing.
  * [**PackageNotFoundError**](#metaplasmos.conversion.exceptions.PackageNotFoundError) – If the package of the file of values is not installed.
  * [**RecordError**](#metaplasmos.conversion.exceptions.RecordError) – If the file is not a file of values.

<a id="metaplasmos.conversion.wording.check_values"></a>

### metaplasmos.conversion.wording.check_values(declaration, value_set, contract, template)

Check every value of every language against the declared slots, before any write.

* **Raises:**
  [**RecordError**](#metaplasmos.conversion.exceptions.RecordError) – If the values name an interface other than that of the template, name an undeclared
      slot, hold a value of another kind than its default, a table key or entry that is not
      a string, or a text whose fields differ from the declared placeholders.

<a id="metaplasmos.conversion.wording.resolve"></a>

### metaplasmos.conversion.wording.resolve(declaration, values, language, contract, template)

Return the printed value of each slot under a language, and warn of each default used.

The tags of the language, then each tag without its last subtag, are read in turn. A tag
that matches the language of the defaults ends the search without a warning. Without a
language, every slot takes its default and the reader does not warn.

<a id="metaplasmos.conversion.wording.Wording"></a>

### *class* metaplasmos.conversion.wording.Wording(slots, values, template, literal)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Global `wording` of a template `@3`: the printed value of each declared slot.

* **Parameters:**
  * **slots** (*Mapping* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* [*WordingSlot*](#metaplasmos.conversion.record_templates.WordingSlot) *]*) – Declared slots, the implicit slots included.
  * **values** (*Mapping* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* [*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *Mapping* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *,* [*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *]* *]*) – Printed value of each slot, as [`resolve()`](#metaplasmos.conversion.wording.resolve) returns them.
  * **template** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Main template, named in the errors.
  * **literal** (*Callable* *[* *[*[*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *]* *,* [*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *]*) – Function that writes a text so that it reads as literal text, such as the marker of
    `escape_markdown`.

<a id="metaplasmos.conversion.wording.Wording.read"></a>

#### read(name)

Return the value of a slot for the template: a text, a call or a table.

* **Raises:**
  [**RecordError**](#metaplasmos.conversion.exceptions.RecordError) – If the template declares no slot of that name.

<a id="metaplasmos.conversion.wording.TextSlot"></a>

### *class* metaplasmos.conversion.wording.TextSlot(slot, value, template, literal)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Text slot with placeholders, which a template calls with one argument per placeholder.

<a id="metaplasmos.conversion.wording.TableSlot"></a>

### *class* metaplasmos.conversion.wording.TableSlot(name, table, literal)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Table slot, which a template indexes by an identifier declared by a record.

<a id="metaplasmos.conversion.wording.TableSlot.lookup"></a>

#### lookup(identifier)

Return the word of an identifier, or `None` for an identifier absent from it.
