# Configuration

## Overview

Metaplasmos reads its settings from two blocks of a YAML file:

- `read` changes how the Markdown source is read into the document model, whatever the output format;
- `write` holds the settings of each writer: `write.latex` for the LaTeX that the LaTeX writer produces, and `write.markdown` for the Obsidian Markdown that the Markdown writer produces.

The two blocks appear in four places with one schema:

- at the top level of a spec, for every part of every document;
- in a document entry of a spec, where they override the top-level blocks key by key;
- in a part entry of a document, where they override the blocks of the document key by key;
- in the settings file that `metaplasmos convert-file --config` reads.

The key `language` is set at the level of the two blocks, in the same four places. Its value is a language tag of BCP 47 (Best Current Practice 47, the standard for language tags), such as `fr` or `fr-CA`. This tag selects the language of the fixed text of record templates, as described in [Wording slots](#wording-slots). The `language` of a lower level replaces that of a higher level, and `language: null` clears it.

Every group and every key is optional, and an omitted key keeps its default. The dataclasses `ReadConfig` (`src/metaplasmos/conversion/read_config.py`), `LaTeXConfig` (`src/metaplasmos/conversion/latex_config.py`) and `MarkdownConfig` (`src/metaplasmos/conversion/markdown_config.py`) define the defaults. An unknown block, group or key stops the conversion with an error that names it.

```yaml
read:
  headings:
    anchor_level: 2
  parsing:
    strip_yaml_front_matter: true
write:
  latex:
    math:
      block_style: brackets
documents:
  - parts:
      - file: intro.md
        read:
          headings:
            drop_first_heading: true
```

When a group concerns both reading and writing, such as `headings`, the group has the same name in both blocks, with different keys in each.

> [!IMPORTANT]
> **Migration from the block conversion**
> A spec of the former format stops with an error. Such a spec holds the block `conversion`, a top-level key of the main file such as `template`, or one of the keys `anchor_level`, `options` and `rules`. The script `scripts/migrate_spec.py` rewrites such a spec into the blocks `read` and `write`, with the same output.

---

## Reader Settings: `read`

### `read.parsing`

Controls the treatment of the source before its blocks are read.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `strip_yaml_front_matter` | `bool` | `false` | Set the YAML front matter apart from the body, in the field `front_matter` of the document. With `false`, its lines read as Markdown. |

As Obsidian reads it, the front matter opens only on the first line of the source, a line holding `---` alone. The front matter closes at the next such line.

### `read.headings`

Controls the projection of the source headings into the document model.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `anchor_level` | `int` | `1` | Markdown heading level read as the top section. |
| `drop_first_heading` | `bool` | `false` | Whether the first heading leaves the body. |

A heading at `anchor_level` receives level 1 in the model, and each deeper level increments the level. A heading above the anchor also receives level 1. The writer then selects the command of each level, such as `write.latex.headings.commands[1]`.

The first heading titles the document whether it stays in the body or not, so a title file receives it in both cases. For a part with `select`, the first heading is the selected heading.

```yaml
read:
  headings:
    anchor_level: 2
    drop_first_heading: true
```

### `read.paragraphs`

Controls the lead-in of a paragraph: strong emphasis that opens the paragraph, such as `**Method.** We measure.`.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `lead_ins` | `bool` | `false` | Read strong emphasis that opens a paragraph as its lead-in. |
| `lead_in_terminators` | `list[str]` | `["."]` | Marks that end the label of a lead-in, inside the emphasis, after it, or after its qualifier. The lead-in keeps its terminator as written. |
| `lead_in_qualifiers` | `list[str]` | `[]` | Regular expressions of a qualifier written in parentheses after a lead-in, such as `draft` in `**Method** (draft).`. Each pattern matches the whole text between the parentheses, and its first group, if any, is the qualifier. |

Three forms of strong emphasis stay strong emphasis, as written:

- a label that ends with a mark of `.:;?!` absent from `lead_in_terminators`, such as `**Scope:**` or `**Scope**:` under the default;
- a label without a mark followed by text on the same line, such as `**Do not** heat the sample.`;
- a label followed by a text in parentheses that no pattern of `lead_in_qualifiers` matches, without a terminator.

A label without a mark is a lead-in when the line ends after it, as in `**Warning**` alone on its line, or when a qualifier follows it. The LaTeX writer writes a lead-in with the templates of `write.latex.paragraphs`, and the Markdown writer writes its terminator as read.

```yaml
read:
  paragraphs:
    lead_ins: true
    lead_in_terminators: [".", ":"]
    lead_in_qualifiers: ["(draft|final)(?: version)?"]
```

### `read.inline`

Declares the marked spans, text between two occurrences of a marker such as `==text==`, and the reading of straight double quotes.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `marked_spans` | `map[str, str]` | `{highlight: "=="}` | Name of each marked span mapped to its marker. Markers must be distinct. |
| `straight_quotes` | `bool` | `false` | Read a text between straight double quotes, `"text"`, as a quotation, which `write.latex.inline.quotation_template` writes. |

The reader records the name of each span. Each writer renders the span by its name, as `write.latex.inline.marked_spans` does. Longer markers are read before shorter ones. An empty map reads no marked span.

```yaml
read:
  inline:
    marked_spans:
      highlight: "=="
      underline: "++"
```

### `read.citations`

Controls the citation keys written in brackets without `@`, such as `[doe2020, roe2021]`.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `bare_key_pattern` | `str \| null` | `null` | Regular expression of one key. When brackets hold keys that match it, separated by commas and not followed by `(`, the reader reads them as a citation group. |

The reader reads the citations of `[@key]` in every case, and the LaTeX writer writes both forms with `write.latex.citations`.

### `read.cross_references`

Declares the prefixes of direct target tokens, such as `@fig:results`.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `prefixes` | `list[str]` | `[]` | Accepted target prefixes, without the leading `@` or trailing `:`. |

A token whose prefix is declared becomes a cross-reference to its full target, including the prefix. The writer renders it with `write.latex.cross_references.template`.

```yaml
read:
  cross_references:
    prefixes: [eq, fig, sec, tab]
```

### `read.code_blocks`

Declares the fence languages whose blocks hold raw TeX instead of code.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `raw_tex_languages` | `list[str]` | `[]` | Fence languages, compared without case, whose contents the LaTeX writer emits as is. |

A raw TeX block also closes the environment of the heading before it.

```yaml
read:
  code_blocks:
    raw_tex_languages: [latex]
```

### `read.labels`

Controls the identifiers that the reader derives from heading texts and from the targets of internal links.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `label_separator` | `str` | `"-"` | Character that replaces each run of non-alphanumeric characters in an identifier. |

An identifier is the text in lower case, with the separator in place of each run of other characters. The heading `## Some Section` and the link `[see](#Some Section)` both receive the identifier `some-section`.

### `read.wiki_links`

Controls the identifiers that the reader derives from the targets of wiki links.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `label_separator` | `str` | `"-"` | Separator of the identifier of a wiki link target. |

```markdown
See [[My Note]] or [[My Note|alias]].
```

### `read.records`

Names the record template of each record contract. A YAML record names its contract in its field `_schema`, such as `example:term@1`. The reader of records reads each part whose `file` ends in `.yml` or `.yaml`, and each input of `convert-file` with such a suffix. The record template renders the record into Markdown, and the Markdown reader reads that Markdown with the other settings of `read`. [ADR 0003](../adr/0003-records-reader.md) explains why a template, and no code of Metaplasmos, turns a record into Markdown.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `templates` | mapping | `{}` | Record template of each record contract. |
| `parameters` | mapping | `{}` | Values of the template parameters, by record contract and parameter name. |
| `wording` | mapping | `{}` | Values of the wording slots, by record contract: values by language and slot name, a file of values and an interface. |

Each entry of `templates` names the file of a record template in one of two forms:

- a path, which resolves against the folder of the spec, or against the folder of the `--config` file of `convert-file`;
- the form `{package: <name>, path: <file>}`, whose `path` resolves against the folder of an installed package, such as a package that provides default templates for its records.

The package must be a folder on disk, not a compressed archive. The `read` block of a document or a part replaces each entry of `templates` that it names, as a whole, and keeps the other entries. Therefore, a mapping entry of a lower block names both `package` and `path`.

```yaml
read:
  records:
    templates:
      example:term@1: templates/term.md.j2
      example:procedure@1: {package: example_templates, path: templates/procedure.md.j2}
documents:
  - parts:
      - file: glossary/fixed-point.yml
```

A record is a YAML mapping. Metaplasmos rejects a record without a string `_schema`, and a record whose contract has no entry in `templates`. `convert-file` therefore needs a `--config` file that names the record template.

A record template is a Jinja template under the template contract `metaplasmos:record-template@1`, `metaplasmos:record-template@2` or `metaplasmos:record-template@3`. Its first comment holds the name of that contract alone. Metaplasmos rejects a template without that comment, or with another contract in it. The contract `@2` adds the parameters of [Template parameters](#template-parameters), and the contract `@3` adds the wording slots of [Wording slots](#wording-slots) to the parameters. The three contracts share the variable `record` and the four filters. The variable `record` holds the YAML mapping. A template reads each field as `record.<name>`, also a field that names a method of a mapping, such as `items`. Four filters write Markdown:

| Filter | Input | Result |
| ------ | ----- | ------ |
| `escape_markdown` | a string or a number | The value, read as literal text: no character of the value acts as Markdown, TeX or a marked span. |
| `heading(level)` | a string or a number on one line | The value as a heading of level `level` of the model, from 1, with the number of `#` that [`read.headings.anchor_level`](#readheadings) maps to that level. |
| `shift_headings(n)` | Markdown text | The text with each heading lowered by `n` levels, outside fenced code. |
| `bullet_list` | a list of strings or numbers | Each item as a list item, with its continuation lines indented. |

```jinja
{# metaplasmos:record-template@1 #}
{{ record.term | escape_markdown | heading(1) }}

{{ record.definition | escape_markdown }}

{{ record.examples | map("escape_markdown") | list | bullet_list }}
```

`escape_markdown` replaces the value by a reserved character until the Markdown reader has read the template output. Each filter after `escape_markdown` acts on that character, so only `heading` and `bullet_list` may follow it. Metaplasmos rejects a record or a template that holds a character of the reserved range, U+100000 to U+10FFFD.

The Markdown reader reads a field without `escape_markdown` as Markdown, so a field that holds Markdown keeps its headings, emphasis and links. Metaplasmos rejects a template that reads a missing field, also inside `{% if %}`. A template tests an optional field with `{% if record.note is defined %}`. `heading` and `shift_headings` reject a heading deeper than six `#`. The template runs in the sandbox of Jinja, and no HTML escaping applies.

#### Template parameters

A template parameter carries a choice that varies by document, not by record, such as the form of a list. A template under `metaplasmos:record-template@2` declares its parameters in a second comment, right after the contract comment. Under `@3`, the [comment `wording`](#wording-slots) may precede it. The comment `parameters` opens with `parameters:` and maps each name to a declaration with two optional keys:

- `default`, a string, a number or a boolean: the value that the template receives when the spec sets none. The spec must set each parameter that declares no `default`;
- `choices`, a list of such values: the only values that the parameter admits.

The spec sets each value in `read.records.parameters.<contract>.<name>`, where `<contract>` is the record contract, as in `templates`. The template reads the value as `parameters.<name>`. A template that omits the second comment declares an empty set of parameters.

```jinja
{# metaplasmos:record-template@2 #}
{# parameters:
  form: {default: list, choices: [list, sentence]}
  separator: {default: ", "}
#}
{% if parameters.form == "list" %}({{ record.examples | join(parameters.separator) }})
{%- else %}For example {{ record.examples | join(parameters.separator) }}.{% endif %}
```

```yaml
read:
  records:
    templates:
      example:term@1: templates/term.md.j2
    parameters:
      example:term@1: {separator: "; "}
documents:
  - read:
      records:
        parameters:
          example:term@1: {form: sentence}
    parts:
      - file: glossary/fixed-point.yml
```

The values merge name by name from the spec to the document to the part. Hence, the part of this spec reads `form: sentence` and `separator: "; "`. A lower level clears the inherited values of a contract with `example:term@1: null`. The Markdown reader reads a value as Markdown, as it reads a field without `escape_markdown`.

Metaplasmos stops the run before it writes any file when:

- the spec sets a parameter that the template does not declare; a template `@1` declares no parameter;
- the spec leaves a required parameter unset;
- a value is a list or a mapping, has another kind than the default, or lies outside `choices`;
- a value holds a character of the reserved range;
- `parameters` sets values for a contract without an entry in `templates`, in the `read` block of the spec or of the document;
- the declaration holds a key other than `default` and `choices`, or a default outside its `choices`.

A read of a parameter that the declaration does not list raises an error that names the parameter, also under `default` or `is defined`, once the template runs that read. A declared parameter that the template never reads raises no error.

#### Wording slots

A wording slot holds a fixed text of a record template, such as a heading or the sentence around a list. That text can print in the language of each document. A template under `metaplasmos:record-template@3` must declare each slot read in it, except the two implicit slots described below, in a comment that opens with `wording:`. This comment follows the contract comment, before or after the comment `parameters`, and holds three keys:

- `interface`, required: the name and the version of the set of slots, such as `example-glossary@1`;
- `language`, required: the language tag of the defaults, such as `en`;
- `slots`: the declaration of each slot, by slot name. A slot name is a letter followed by letters, digits or `_`.

The declaration of a slot holds a required `default` and, for a text slot only, optional `placeholders`. The `default` fixes the kind of the slot:

- a string declares a text slot. Its `placeholders` list the fields of the text, each written `{name}`, as in the `str.format` syntax of Python. The fields of the default must be the placeholders. Each field is a plain name, without an attribute, an index, a conversion or a format specification, and a literal brace is written `{{` or `}}`;
- a mapping of strings declares a table slot. A table slot maps each identifier of a record, such as the kind of an entry, to its word. A word of a table prints as written, braces included.

Every interface under `@3` also holds two implicit slots: `list_separator`, whose default is `", "`, and `range_separator`, whose default is `"–"`. A template can read both without a declaration, and must not declare either.

A slot is read in one of three forms:

| Slot | Read | Result |
| ---- | ---- | ------ |
| text without placeholders | `{{ wording.heading }}` | The text. |
| text with placeholders | `{{ wording.see(entries=...) }}` | The text, with the argument of the same name in place of each field. |
| table | `{{ wording.kinds[entry.kind] }}` | The word of the identifier, or `none` for an identifier absent from the table or not a string. |

`{{ none }}` prints `None`, so a template should give a table read its own fallback, such as `or entry.kind`:

```jinja
{# metaplasmos:record-template@3 #}
{# wording:
  interface: example-glossary@1
  language: en
  slots:
    heading: {default: Glossary}
    see: {default: "See {entries}.", placeholders: [entries]}
    kinds: {default: {noun: noun, verb: verb}}
#}
{{ wording.heading | heading(1) }}
{% for entry in record.entries %}
- {{ entry.term | escape_markdown }}: {{ wording.kinds[entry.kind] or entry.kind | escape_markdown }}
{%- endfor %}

{{ wording.see(entries=record.refs | join(wording.list_separator)) }}
```

The text of a slot prints as literal text, as a value passed through `escape_markdown` does. As after `escape_markdown`, only `heading` may follow a wording value, and `bullet_list` may follow a list of such values. Another filter, such as `upper`, acts on the reserved character of the value and leaves the text unchanged. The argument of a placeholder reads as Markdown, as a field without `escape_markdown` does. Therefore, to print literally inside a slot, a record field must pass through `escape_markdown` first. The run stops, before any file is written, at a read that:

- prints a text slot with placeholders without calling it;
- prints a table slot, or `wording` itself;
- calls a text slot without one of its placeholders or with an undeclared argument;
- passes to a placeholder an argument other than a string or a number, such as `none` or a boolean;
- reads an undeclared slot by a computed name, such as `wording[record.slot]`.

Under `@3`, the slots of a template also include the slots of each file imported, included or extended by the template or by a loaded file. These files are read before the render, and a missing file stops the run, also under `ignore missing` or in a list of alternatives. Each loaded file must open with its own contract comment, and a file that reads `wording` must declare `@3`. The slots of a loaded file are declared in a comment `wording` that holds `slots` alone, since only the main template may carry `interface` and `language`. Only the main template may declare parameters. A file may read only the slots declared in its own comment `wording` and the implicit slots. When two files declare one slot, they must give it the same default and the same placeholders. A macro of an imported file can read `parameters` and `wording` without `with context`. The files loaded by a template `@1` or `@2` are not checked. The contract, the parameters and the slots of a template and of its files are returned by the function `read_template_declarations` and printed by the command [`metaplasmos template-declarations`](cli-reference.md#metaplasmos-template-declarations-template).

The values of the slots are set in `read.records.wording.<contract>`, by three optional keys:

- `values` maps each language tag to the values of the slots. A text value must hold every placeholder of its slot, in any order. A table value may give the words of some identifiers only, and may add identifiers absent from the default;
- `values_file` names a [file of values](#files-of-values), in one of the two forms of an entry of `templates`;
- `interface` names the interface filled by the values.

```yaml
language: fr
read:
  records:
    templates:
      example:glossary@1: templates/glossary.md.j2
    wording:
      example:glossary@1:
        values:
          fr:
            heading: Glossaire
            see: "Voir {entries}."
            kinds: {noun: nom, verb: verbe}
documents:
  - parts:
      - file: glossary.yml
```

The key `language` selects the values of one language. For each slot, the tags are read in turn: the tag of `language`, then that tag without its last subtag, and so on. The search stops at the `language` of the defaults. Under `fr-CA`, the tags are `fr-CA` and `fr`. Tags compare without regard to case. The value of `fr-CA` overrides a text value of `fr`, and overrides a table of `fr` entry by entry. A text slot without a value under any of these tags prints its default, and so does each table entry without a word. These slots and entries are listed in a `UserWarning` at each render of a record, and Python prints an identical warning once by default. No warning is issued when the tags read include the `language` of the defaults, such as `en` under `en-GB`, since the defaults are the values of that language. Without `language`, every slot prints its default, and no warning is issued. The implicit slots print their defaults without a warning. Only the form of a tag is checked, so a tag of that form outside the registry of BCP 47, such as `french`, prints the defaults with a warning.

##### Files of values

A file of values holds the values of one interface, so that a package can ship the values of its templates in several languages. Its first key must be `_schema: metaplasmos:wording-values@1`. The key `interface` is required, and the key `values` has the form of the settings:

```yaml
_schema: metaplasmos:wording-values@1
interface: example-glossary@1
values:
  fr:
    heading: Glossaire
    see: "Voir {entries}."
    kinds: {noun: nom, verb: verbe}
```

The `values` of the settings merge slot by slot, and the entries of a table entry by entry, from the spec to the document to the part. A lower `values_file` replaces the inherited file whole, as an entry of `templates` is replaced. After the merge, the `values` override the values of the file kept by the merge, named by the lowest level that names one. Therefore, a value set by the spec overrides the file of a document. The document can clear that value with `null`, such as `fr: {heading: null}`, so that the value of its file prints. Likewise, `null` can clear one language, such as `fr: null`, or one table entry, such as `kinds: {verb: null}`. A lower level can clear the whole entry of a contract with `example:glossary@1: null`.

##### Errors of the wording

The keys `language` and `read.records.wording` are checked when the settings load. The template of a contract, its loaded files and the values of the contract are checked whenever a record of that contract renders, in every language of `values`, selected or not. Each check stops the run before any file is written. The exit status is 2 when:

- `language`, or a language key of `values`, lacks the form of a language tag, such as `fr-CA`;
- `wording` sets values for a contract without an entry in `templates`;
- the entry of a contract holds a key other than `values`, `values_file` and `interface`, or a `values_file` in neither form of an entry of `templates`;
- a file loaded by a template is missing;
- a file of values is missing;
- a file of values breaks its format, such as a first key other than `_schema`, another format, invalid YAML, a missing `interface`, an unknown key or malformed `values`.

The exit status is 3 when a file of values belongs to a package that is not installed, or is not a folder on disk. The exit status is 1 when:

- a value names a slot absent from the declarations of the template;
- a value has another kind than the default of its slot;
- the fields of a text value differ from the placeholders of its slot;
- a field of a text value holds an attribute, an index, a conversion or a format specification;
- a word or an identifier of a table value is not a string;
- a value holds a character of the reserved range;
- the `interface` of the settings or of the file of values differs from the `interface` of the template;
- `wording` sets values for a template `@1` or `@2`;
- a template `@1` or `@2` holds a comment `wording`;
- a template `@1` or `@2` reads `wording` without assigning it itself;
- a comment `wording` holds invalid YAML or an unknown key;
- the comment `wording` of the main template lacks `interface` or `language`;
- the `interface` of that comment lacks its version, or its `language` lacks the form of a language tag;
- a slot name is not a letter followed by letters, digits or `_`;
- a slot declaration lacks a `default`;
- a slot declaration holds a key other than `default` and `placeholders`;
- the fields of a default differ from its `placeholders`;
- a table slot declares `placeholders`;
- a template declares an implicit slot;
- a file reads a slot absent from its own comment `wording`;
- two files declare one slot with different defaults or placeholders;
- a loaded file opens without a contract comment;
- a loaded file holds a comment `parameters`, or a comment `wording` with `interface` or `language`;
- a loaded file declares slots while the main template holds no comment `wording`;
- a template loads a file by a computed name, such as `{% include record.file %}`.

An output overwrites a record or its record template only under `--force`. `convert-file` applies this check when `--output` names a file.

---

## LaTeX Writer Settings: `write.latex`

A template of `write.latex` is a Python format string. In a template, `{name}` stands for a field of its writer, and `{{` and `}}` print a brace. A template may omit a field. The settings fail to load when a template holds a field outside the fields of its writer, or when it is not a valid format string. The error names the key and the field, such as `write.latex.footnotes.footnote_template: unknown field {txt}`.

### `write.latex.headings`

Controls the sectioning commands of the heading levels and the environments that replace headings.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `commands` | `map[int, str]` | `{1: section, 2: subsection, 3: subsubsection, 4: paragraph}` | Mapping from heading level, relative to `read.headings.anchor_level`, to LaTeX command name. |
| `fallback_command` | `str` | `"paragraph"` | LaTeX command for heading levels beyond the `commands` map. |
| `environments` | `map[str, str \| map]` | `{}` | Heading text mapped to a LaTeX environment: its name, or a mapping with `environment` and `title_template`. |

```yaml
write:
  latex:
    headings:
      commands:
        1: chapter
        2: section
        3: subsection
      fallback_command: subsubsection
      environments:
        Abstract: abstract
```

A mapped heading opens its environment without emitting a section command. The environment closes before the next heading, before a raw TeX block, or at the end of the document.

A heading environment takes one of two forms:

| Form | Opening command |
| --- | --- |
| a name, such as `Abstract: abstract` | `\begin{abstract}`, without an argument |
| a mapping with `environment` and `title_template` | the environment followed by the template, in which `{title}` stands for the converted heading text |

The mapping form lets one environment print the text of each heading that opens it. In the example below, the heading `Overview` opens `\begin{summarybox}[Overview]`. Without `title_template`, the mapping form opens the environment without an argument, as the name form does.

```yaml
write:
  latex:
    headings:
      environments:
        Abstract: abstract
        Overview:
          environment: summarybox
          title_template: "[{title}]"
```

### `write.latex.inline`

Controls inline formatting: bold, italic, code, line breaks, math, marked spans, and character handling.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `bold_command` | `str` | `"textbf"` | LaTeX command for bold text. |
| `italic_command` | `str` | `"textit"` | LaTeX command for italic text. |
| `code_command` | `str` | `"texttt"` | LaTeX command for inline code. |
| `line_break_command` | `str` | `"newline"` | LaTeX command for hard line breaks. |
| `inline_math_template` | `str` | `"${content}$"` | Template wrapping inline math. `{content}` and `{text}` stand for the formula; a template without a field precedes it. |
| `marked_spans` | `map[str, str]` | `{highlight: "\\textbf{{{text}}}"}` | Name of each marked span, as `read.inline.marked_spans` declares it, mapped to its LaTeX template. `{text}` and `{content}` stand for the marked content. A template without a field names a command, and the content is its argument. |
| `texttt_escape_map` | `map[str, str]` | *(see below)* | Character escape sequences inside `\texttt{}`. |
| `text_escape_map` | `map[str, str]` | *(see below)* | Character escape sequences of literal text. An empty map leaves literal text unescaped. |
| `character_normalization` | `list[list[str, str]]` | *(see below)* | Pairs `[source_char, replacement]` applied to literal text and to raw TeX. |
| `quotation_template` | `str` | ``"``{text}''"`` | Template of a quotation read by `read.inline.straight_quotes`. `{text}` stands for its content. |

When the writer settings give no template to the name of a marked span, the writer writes the content of the span alone.

Default `texttt_escape_map` entries:

| Character | Replacement |
| --------- | ----------- |
| `\` | `\textbackslash{}` |
| `{` | `\{` |
| `}` | `\}` |
| `#` | `\#` |
| `$` | `\$` |
| `%` | `\%` |
| `&` | `\&` |
| `_` | `\_` |
| `~` | `\textasciitilde{}` |
| `^` | `\textasciicircum{}` |

Default `text_escape_map` entries:

| Character | Replacement |
| --------- | ----------- |
| `#` | `\#` |
| `%` | `\%` |
| `&` | `\&` |

The generator escapes literal text: prose, headings, link texts, table cells and footnotes. The generator leaves raw TeX unchanged. Raw TeX is a command such as `\url{...}` together with its bracket and brace arguments, or one of the escapes `\(`, `\)`, `\[`, `\]`, `\,`, `\;`, `\:` and `\\`. Any other backslash before a punctuation character, such as `\%`, makes the character literal, and the generator escapes every special character of LaTeX in it. A character reference, such as `&#91;` or `&amp;`, also reads as literal text, as in Obsidian. For a character whose escape stays raw TeX, a reference is the only literal form: `&#92;` gives `\textbackslash{}`. The other special characters of LaTeX stay unescaped by default, because prose written for LaTeX uses them in raw commands.

Default `character_normalization` entries normalize typographic Unicode characters (right single quotation mark, en-dash, ligatures) into LaTeX-safe equivalents.

```yaml
write:
  latex:
    inline:
      bold_command: textbf
      marked_spans:
        highlight: "\\hl{{{text}}}"
      inline_math_template: "${content}$"
```

### `write.latex.paragraphs`

Controls the lead-ins read by `read.paragraphs.lead_ins`. `{label}` stands for the label, without its terminator, `{qualifier}` for its qualifier, and `{terminator}` for the terminator as written, or `default_terminator` when the source writes none.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `lead_in_template` | `str` | `"\\textbf{{{label}{terminator}}} "` | Template of a lead-in without a qualifier, with the fields `{label}` and `{terminator}`. |
| `qualified_lead_in_template` | `str` | `"\\textbf{{{label}{terminator}}} ({qualifier}) "` | Template of a lead-in with a qualifier, with the fields `{label}`, `{qualifier}` and `{terminator}`. |
| `default_terminator` | `str` | `"."` | Terminator of a lead-in written without one, in LaTeX. |
| `terminator_templates` | `dict[str, str]` | `{}` | Template of the lead-ins without a qualifier, for each terminator as written, or `default_terminator` when the source writes none. A terminator absent from the map takes `lead_in_template`. |
| `qualified_terminator_templates` | `dict[str, str]` | `{}` | Template of the lead-ins with a qualifier, for each terminator as written, or `default_terminator` when the source writes none. A terminator absent from the map takes `qualified_lead_in_template`. |

The defaults print the strong label with its terminator, so that reading the lead-ins changes no output by itself. A template that omits `{terminator}` prints the mark of its own text instead, as the macro `\lead` below does.

When `read.paragraphs.lead_ins` is on, two settings raise a warning, since they print without an error but not as intended:

- one template of a pair set while the other keeps its default, or one terminator in only one of the two maps, when `read.paragraphs.lead_in_qualifiers` holds a pattern;
- a key of either map that is neither in `read.paragraphs.lead_in_terminators` nor `default_terminator`.

```yaml
write:
  latex:
    paragraphs:
      lead_in_template: "\\lead{{{label}}} "
      qualified_lead_in_template: "\\lead[{qualifier}]{{{label}}} "
      terminator_templates:
        ":": "\\field{{{label}}} "
      qualified_terminator_templates:
        ":": "\\field[{qualifier}]{{{label}}} "
```

### `write.latex.links`

Controls how Markdown links map to LaTeX commands.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `external_link_template` | `str` | `"\\href{url}{text}"` | Template for `[text](url)` links. |
| `url_only_template` | `str` | `"\\url{url}"` | Template for bare-URL links `[url](url)`. |
| `autolink_template` | `str` | `"\\url{url}"` | Template for autolinks `<url>`. |
| `internal_ref_template` | `str` | `"\\ref{{{label}}}"` | Template for `[text](#heading)` links, whose label is built as `write.latex.labels` states. |

All templates use `{url}`, `{text}`, or `{label}` as placeholders.

```yaml
write:
  latex:
    links:
      external_link_template: "\\href{url}{text}"
      internal_ref_template: "\\ref{{{label}}}"
```

### `write.latex.cross_references`

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `template` | `str` | `"\\ref{{{label}}}"` | LaTeX template for one target, whose full label, including its prefix, fills `{label}`. |

### `write.latex.citations`

Controls BibTeX citation rendering.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `cite_template` | `str` | `"\\cite{{{keys}}}"` | Template for `[@key]` citations. `{keys}` expands to comma-separated cite keys. |
| `cite_with_locator_template` | `str` | `"\\cite[{locator}]{{{keys}}}"` | Template for `[@key, p. 12]` citations. `{locator}` expands to the page/locator string. |
| `separator` | `str` | `","` | Delimiter joining multiple keys inside one `\cite`. |
| `multi_cite_separator` | `str` | `" "` | Separator between independently grouped citations. |

```yaml
write:
  latex:
    citations:
      cite_template: "\\cite{{{keys}}}"
      cite_with_locator_template: "\\cite[{locator}]{{{keys}}}"
```

### `write.latex.footnotes`

Controls footnote rendering.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `footnote_template` | `str` | `"\\footnote{{{text}}}"` | Template for `[^id]` footnotes. `{text}` expands to the footnote body. |

Footnote definitions follow standard Markdown syntax:

```markdown
Text with footnote.[^1]
[^1]: Footnote body text.
```

### `write.latex.images`

Controls image conversion to LaTeX figure environments.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `path_prefix` | `str` | `"../figures-pdfs"` | Directory prefix prepended to image filenames. |
| `path_suffix` | `str` | `".pdf"` | Extension appended to image filenames. |
| `width_unit` | `str` | `"\\htmlpx"` | LaTeX unit for width values. |
| `include_command` | `str` | `"\\includegraphics"` | LaTeX command for including images. |
| `block_template` | `str` | *(center environment)* | Full LaTeX block template. Placeholders: `{include_command}`, `{width}`, `{unit}`, `{path_prefix}`, `{source}`, `{path_suffix}`. |
| `base_dir` | `str \| null` | `null` | Base directory for resolving the included files when `validate_paths` is enabled. |
| `validate_paths` | `bool` | `false` | Emit a warning when an included file, `path_prefix/source` followed by `path_suffix`, does not exist on disk. |

```yaml
write:
  latex:
    images:
      path_prefix: ./figures
      path_suffix: .pdf
      validate_paths: true
      base_dir: .
```

### `write.latex.lists`

Controls list environment names.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `unordered_environment` | `str` | `"itemize"` | LaTeX environment for unordered lists. |
| `ordered_environment` | `str` | `"enumerate"` | LaTeX environment for ordered lists. |

### `write.latex.code_blocks`

Controls fenced code block rendering.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `environment` | `str` | `"lstlisting"` | LaTeX environment wrapping code blocks. |
| `options_template` | `str \| null` | `null` | Optional template for environment options. `{language}` is replaced with the fence language tag. |

A block in a language of `read.code_blocks.raw_tex_languages` is raw TeX, which no environment wraps.

```yaml
write:
  latex:
    code_blocks:
      environment: lstlisting
      options_template: "language={language}"
```

### `write.latex.horizontal_rule`

Controls thematic-break rendering.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `template` | `str` | `"\\hrule"` | LaTeX command emitted for `---` rules. |

```yaml
write:
  latex:
    horizontal_rule:
      template: "\\hrule"
```

### `write.latex.callouts`

Controls conversion of Markdown blockquote callouts (`> [!type]`) to LaTeX environments.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `environment_map` | `map[str, str]` | `{}` | Explicit mapping from callout type to LaTeX environment name, looked up with the normalized type, then with the type as written. |
| `default_environment_template` | `str` | `"{type}box"` | Fallback template for unmapped types. `{type}` expands to the normalized callout type. |
| `title_template` | `str \| null` | `"[{title}]"` | Template for the optional argument passed to the environment. Set to `null` to suppress titles. |
| `type_normalization` | `str` | `"lower"` | Case normalization for callout types: `"lower"`, `"upper"`, or `"none"`. |

```yaml
write:
  latex:
    callouts:
      environment_map:
        note: notebox
        warning: warningbox
      default_environment_template: "{type}box"
      title_template: "[{title}]"
```

### `write.latex.quotations`

Controls the quotations that are not callouts, such as `> A quoted line.`.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `environment` | `str` | `"quote"` | LaTeX environment enclosing the blocks of a quotation. |

### `write.latex.tables`

Controls table rendering.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `environment` | `str` | `"tabular"` | LaTeX environment for tables. |
| `include_hlines` | `bool` | `true` | Insert `\hline` between rows. |
| `multicolumn_align` | `str` | `"c"` | Alignment for `\multicolumn{}` cells. |
| `multirow_command` | `str` | `"multirow"` | LaTeX command for row-spanning cells. |

Column and row spans use inline markers:

```markdown
| A | B | C |
|---|---|---|
| Span{col=2} | X |
```

### `write.latex.math`

Controls math block rendering.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `block_style` | `str` | `"dollars"` | Display-math delimiter style: `"dollars"` (`$$...$$`) or `"brackets"` (`\[...\]`). |
| `label_template` | `str` | `"\\label{{{label}}}"` | LaTeX template used when a closing display delimiter carries `{#label}`. |

```yaml
write:
  latex:
    math:
      block_style: brackets
```

### `write.latex.labels`

Controls the labels written after headings and the labels of internal links.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `auto_label_headings` | `bool` | `false` | Emit a `\label{}` after each heading. |
| `label_template` | `str` | `"\\label{{{label}}}"` | LaTeX template for labels. |
| `label_prefix` | `str` | `""` | Text prepended as is to each identifier, separator included, such as `sec-`. |

The reader derives an identifier from each heading, and the writer prepends `label_prefix` to the identifier to form the label. With the settings below, `## Some Section` receives `\label{sec-some-section}`, and `[see](#Some Section)` becomes `\ref{sec-some-section}`.

```yaml
write:
  latex:
    labels:
      auto_label_headings: true
      label_prefix: sec-
```

### `write.latex.wiki_links`

Controls the templates of wiki links, which receive the identifier of the target.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `link_template` | `str` | `"\\ref{{{label}}}"` | LaTeX template for `[[Target]]` links. |
| `alias_template` | `str` | `"\\ref{{{label}}}"` | LaTeX template for `[[Target\|alias]]` links. |

### `write.latex.substitutions`

Lists regular-expression substitutions applied, in order, to the converted LaTeX of each document. Each substitution reads the output of the previous one, so a later pattern can rely on an earlier rewrite. The substitutions cover a convention of the source that no other rule expresses, such as a run-in label or a citation syntax.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `pattern` | `str` | Required | Python regular expression, compiled when the configuration is read. Inline flags such as `(?m)` set its mode. |
| `replacement` | `str` | Required | Replacement string, in which `\1` or `\g<name>` refers to a group of the pattern. |

```yaml
write:
  latex:
    substitutions:
      - pattern: '(?m)^\\textbf\{(.+?)\.\}\s*'
        replacement: '\\lead{\1} '
```

A document or a part that declares `substitutions` replaces the list that it inherits, since the merge combines maps key by key and replaces lists. An invalid pattern stops the conversion before any file is written.

---

### `write.<writer>.title_file`

Controls the title file of a part for one writer, in `write.latex.title_file` or `write.markdown.title_file`. A title file holds the first heading of the part, written by the writer of the group. A part writes the title file of a writer under two conditions: the part names a `title_output`, and the writer belongs to the `format` of its document. A spec, a document or a part may set the group. The group of a part overrides that of its document key by key, and the group of a document overrides that of the spec. A settings file of `convert-file` that sets the group stops the conversion with an error.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `template` | `str` | none | Template of the title file, in which `{title}` stands for the first heading written by the writer. Other braces are doubled, as Python string formatting requires. |

```yaml
write:
  latex:
    title_file:
      template: "\\title{{{title}}}\n"
  markdown:
    title_file:
      template: "title: {title}\n"
```

---

### `write.latex.assembly`

Controls the main LaTeX file of each document. The main file inputs the part files into a template. A spec or a document may set the group, and the group of a document overrides that of the spec key by key. When a part or a settings file of `convert-file` sets the group, the conversion stops with an error.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `template` | `str` | none | Path, relative to the spec folder, of a LaTeX template that contains the `{{content}}` placeholder. |
| `bibliography` | `str \| list` | none | Bibliography snippet inserted as `{{bibliography}}`. A list of strings is joined by newlines. |
| `template_vars` | `map` | `{}` | Extra key-value pairs available as `{{key}}` placeholders. |
| `document_font` | `str` | `"\\renewcommand{\\familydefault}{\\sfdefault}"` | LaTeX command setting the default document font, inserted as `{{document_font}}`. |
| `callout_title_font` | `str` | `"\\sffamily\\bfseries"` | LaTeX font command for callout title text, inserted as `{{callout_title_font}}`. |
| `callout_body_font` | `str` | `"\\sffamily"` | LaTeX font command for callout body text, inserted as `{{callout_body_font}}`. |

The key `main_output` of a document gives the path of the main file, `main` by default. The LaTeX writer appends `.tex` to that path. The keys `title`, `author` and `date` of a document describe the document, not its LaTeX form, so they stay outside `write`. The template receives them as `{{title}}`, `{{author}}` and `{{date}}`.

```yaml
write:
  latex:
    assembly:
      template: ./templates/main.tex
      bibliography: "\\bibliography{refs}"
      document_font: "\\renewcommand{\\familydefault}{\\sfdefault}"
documents:
  - title: Lecture Notes
    main_output: main
    parts:
      - file: notes/intro.md
```

Metaplasmos ships a default callouts style file and icons under `metaplasmos/latex/`. The `metaplasmos-callouts.sty` file and the `icons/` folder must be available to LaTeX at compile time (e.g., alongside `main.tex` or on the LaTeX search path).

---

### `write.markdown.assembly`

Controls the main Markdown note of each document. The main note embeds the part notes into a template, with one Markdown link `![](PATH)` per part and a blank line between two embeds. A spec or a document may set the group, and the group of a document overrides that of the spec key by key. When a part or a settings file of `convert-file` sets the group, the conversion stops with an error.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `template` | `str` | none | Path, relative to the spec folder, of a Markdown template that contains the `{{content}}` placeholder. |
| `template_vars` | `map` | `{}` | Extra key-value pairs available as `{{key}}` placeholders. |

The main note takes the path `main_output` of its document, and the Markdown writer appends `.md` to that path. PATH is the path of the part relative to the main note, in which Metaplasmos writes a space as `%20`. When PATH holds `#`, `^`, `[`, `]` or `|`, the run stops, since no link of Obsidian reaches such a note. The placeholders `{{title}}`, `{{author}}` and `{{date}}` receive the plain text of the keys of the document, or an empty text when a key is absent.

```yaml
write:
  markdown:
    assembly:
      template: ./templates/main.md
      template_vars:
        status: draft
documents:
  - format: markdown
    title: Lecture Notes
    parts:
      - file: notes/intro.md
```

---

## Markdown Writer Settings: `write.markdown`

The Markdown writer produces Obsidian Markdown, the dialect of the reader. A document read, written and read again therefore yields the same regions. Each link keeps its syntax: a Markdown link stays a Markdown link, and a wikilink stays a wikilink. A spec build writes Markdown for each document whose `format` names `markdown`. The command `convert-file --to markdown` and the Python API also use the writer.

The writer escapes a character of literal text only where it could open or close a construct. A character of an inline construct, such as `*`, `#` or a character of a marker of `inline.marked_spans`, takes an escape at any place. A list marker, the number of an ordered item and a setext underline take an escape at the start of a line. The literal `\`, `[` and `]` take the references `&#92;`, `&#91;` and `&#93;`, since their escapes stay raw TeX. Punctuation of prose, such as `.`, `,`, `:` or `(`, stays as is, except a `(` that opens the literal text, written `&#40;`.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `headings.anchor_level` | `int` | `1` | Number of `#` written for level 1 of the model; set it to `read.headings.anchor_level` to write the source levels back. |
| `inline.marked_spans` | `map[str, str]` | `{highlight: "=="}` | Marker written around each marked span, by the name that `read.inline.marked_spans` gives it. |
| `code_blocks.raw_tex_language` | `str` | `"latex"` | Fence language of a raw TeX block, one of `read.code_blocks.raw_tex_languages`. |

```yaml
write:
  markdown:
    headings:
      anchor_level: 2
```
