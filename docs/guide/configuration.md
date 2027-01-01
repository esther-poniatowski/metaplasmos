# Configuration

## Overview

The settings are given in two blocks of a YAML file:

- the block `read` sets how the Markdown source is read into the document model, whatever the output format;
- the block `write` holds the settings of each writer: `write.latex` for the LaTeX produced by the LaTeX writer, and `write.markdown` for the Obsidian Markdown produced by the Markdown writer.

The two blocks appear in four places with one schema:

- at the top level of a spec, for every part of every document;
- in a document entry of a spec, where they override the top-level blocks key by key;
- in a part entry of a document, where they override the blocks of the document key by key;
- in the settings file read by the command `metaplasmos convert-file --config`.

The key `language` is set at the level of the two blocks, in the same four places. Its value is a language tag of BCP 47 (Best Current Practice 47, the standard for language tags), such as `fr` or `fr-CA`. This tag selects the language of the fixed text of record templates, as described in [Wording slots](#wording-slots). The `language` of a lower level replaces that of a higher level, and `language: null` clears it.

Every group and every key is optional, and an omitted key keeps its default. The defaults are defined in the dataclasses `ReadConfig` (`src/metaplasmos/conversion/read_config.py`), `LaTeXConfig` (`src/metaplasmos/conversion/latex_config.py`) and `MarkdownConfig` (`src/metaplasmos/conversion/markdown_config.py`). When a block, a group or a key is unknown, the conversion stops with an error that names it.

<!-- example: overview -->
```yaml spec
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
<!-- /example -->

When a group concerns both reading and writing, such as `headings`, the group has the same name in both blocks, and each block holds its own keys.

> [!IMPORTANT]
> **Migration from the block conversion**
> A spec of the former format stops with an error. Such a spec holds the block `conversion`, a top-level key of the main file such as `template`, or one of the keys `anchor_level`, `options` and `rules`. Such a spec can be rewritten into the blocks `read` and `write`, with the same output, by the script `scripts/migrate_spec.py`.

---

## Reader Settings: `read`

### `read.parsing`

Controls the treatment of the source before its blocks are read.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `strip_yaml_front_matter` | `bool` | `false` | Set the YAML front matter apart from the body, in the field `front_matter` of the document. With `false`, its lines are read as Markdown. |

As in Obsidian, the front matter opens only on the first line of the source, a line holding `---` alone. The front matter closes at the next such line.

### `read.headings`

Controls the projection of the source headings into the document model.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `anchor_level` | `int` | `1` | Markdown heading level read as the top section. |
| `drop_first_heading` | `bool` | `false` | Whether the first heading leaves the body. |

A heading at `anchor_level` receives level 1 in the model, and each deeper level increments the level. A heading above the anchor also receives level 1. The command of each level, such as `write.latex.headings.commands[1]`, is then selected by the LaTeX writer.

The first heading titles the document whether it stays in the body or not, so it is written to a title file in both cases. For a part with `select`, the first heading is the selected heading.

<!-- example: read-headings -->
```yaml settings
read:
  headings:
    anchor_level: 2
    drop_first_heading: true
```
<!-- /example -->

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
- a label without a terminator, followed by a text in parentheses matched by no pattern of `lead_in_qualifiers`.

A label without a mark is a lead-in when the line ends after it, as in `**Warning**` alone on its line, or when a qualifier follows it. A lead-in is written by the LaTeX writer with the templates of `write.latex.paragraphs`, and by the Markdown writer with its terminator as read.

<!-- example: read-paragraphs -->
```yaml settings
read:
  paragraphs:
    lead_ins: true
    lead_in_terminators: [".", ":"]
    lead_in_qualifiers: ["(draft|final)(?: version)?"]
```
<!-- /example -->

### `read.inline`

Declares the marked spans, text between two occurrences of a marker such as `==text==`, and the reading of straight double quotes.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `marked_spans` | `map[str, str]` | `{highlight: "=="}` | Name of each marked span mapped to its marker. Markers must be distinct. |
| `straight_quotes` | `bool` | `false` | Read a text between straight double quotes, `"text"`, as a quotation, written with `write.latex.inline.quotation_template`. |

The name of each span is recorded by the reader. The span is then rendered by each writer according to its name, as in `write.latex.inline.marked_spans`. Longer markers are read before shorter ones. With an empty map, no marked span is read.

<!-- example: read-inline -->
```yaml settings
read:
  inline:
    marked_spans:
      highlight: "=="
      underline: "++"
```
<!-- /example -->

### `read.citations`

Controls the citation keys written in brackets without `@`, such as `[doe2020, roe2021]`.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `bare_key_pattern` | `str \| null` | `null` | Regular expression of one key. When brackets hold keys that match it, separated by commas, and are not followed by `(`, these keys are read as a citation group. |

Citations of the form `[@key]` are read in every case, and both forms are written by the LaTeX writer with the settings of `write.latex.citations`.

### `read.cross_references`

Declares the prefixes of direct target tokens, such as `@fig:results`.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `prefixes` | `list[str]` | `[]` | Accepted target prefixes, without the leading `@` or trailing `:`. |

A token whose prefix is declared becomes a cross-reference to its full target, including the prefix. This cross-reference is rendered by the LaTeX writer with the template `write.latex.cross_references.template`.

<!-- example: read-cross-references -->
```yaml settings
read:
  cross_references:
    prefixes: [eq, fig, sec, tab]
```
<!-- /example -->

### `read.code_blocks`

Declares the fence languages whose blocks hold raw TeX instead of code.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `raw_tex_languages` | `list[str]` | `[]` | Fence languages, compared without case, whose contents are emitted as is by the LaTeX writer. |

A raw TeX block also closes the environment of the heading before it.

<!-- example: read-code-blocks -->
```yaml settings
read:
  code_blocks:
    raw_tex_languages: [latex]
```
<!-- /example -->

### `read.labels`

Controls the identifiers derived by the reader from heading texts and from the targets of internal links.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `label_separator` | `str` | `"-"` | Character that replaces each run of non-alphanumeric characters in an identifier. |

An identifier is the text in lower case, with the separator in place of each run of other characters. The heading `## Some Section` and the link `[see](#Some%20Section)` both receive the identifier `some-section`.

### `read.wiki_links`

Controls the identifiers derived by the reader from the targets of wiki links.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `label_separator` | `str` | `"-"` | Separator of the identifier of a wiki link target. |

<!-- example: read-wiki-links -->
```markdown input
See [[My Note]] or [[My Note|alias]].
```

```tex output
See \ref{my-note} or \ref{my-note}.
```
<!-- /example -->

### `read.records`

Names the record template of each record contract. Each YAML record has a contract, such as `example:term@1`, named in the field `_schema` of the record. Each part whose `file` ends in `.yml` or `.yaml` is read as a record, and so is each input of the command `convert-file` with such a suffix. The record is rendered into Markdown by its record template, and that Markdown is read with the other settings of `read`. Records are turned into Markdown by a template, and by no code of Metaplasmos, for the reasons given in [ADR 0003](../adr/0003-records-reader.md).

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `templates` | mapping | `{}` | Record template of each record contract. |
| `parameters` | mapping | `{}` | Values of the template parameters, by record contract and parameter name. |
| `wording` | mapping | `{}` | Values of the wording slots, by record contract: values by language and slot name, a file of values and an interface. |

In each entry of `templates`, the file of a record template is named in one of two forms:

- a path, which resolves against the folder of the spec, or against the folder of the `--config` file of `convert-file`;
- the form `{package: <name>, path: <file>}`, whose `path` resolves against the folder of an installed package, such as a package that provides default templates for its records.

The package must be a folder on disk, not a compressed archive. An inherited entry of `templates` is replaced as a whole when the `read` block of a document or a part names the same contract, and the other inherited entries are kept. Therefore, a mapping entry of a lower block must name both `package` and `path`.

<!-- example: record-templates -->
```yaml spec
read:
  records:
    templates:
      example:term@1: templates/term.md.j2
      example:procedure@1: {package: example_templates, path: templates/procedure.md.j2}
documents:
  - parts:
      - file: glossary/fixed-point.yml
```
<!-- /example -->

A record must be a YAML mapping. A record is rejected when it has no string `_schema`, or when its contract has no entry in `templates`. To convert a record, the command `convert-file` therefore needs a `--config` file that names the record template.

A record template is a Jinja template under the template contract `metaplasmos:record-template@1`, `metaplasmos:record-template@2` or `metaplasmos:record-template@3`. Its first comment must hold the name of that contract alone. A template without that comment, or with another contract in it, is rejected. The parameters of [Template parameters](#template-parameters) are added by the contract `@2`, and the wording slots of [Wording slots](#wording-slots) are added to these parameters by the contract `@3`. The variable `record` and the four filters are shared by the three contracts. The variable `record` holds the YAML mapping. Each field is read as `record.<name>`, even when its name is also that of a method of a mapping, such as `items`. Markdown is written by four filters:

| Filter | Input | Result |
| ------ | ----- | ------ |
| `escape_markdown` | a string or a number | The value, read as literal text: no character of the value acts as Markdown, TeX or a marked span. |
| `heading(level)` | a string or a number on one line | The value as a heading of level `level` of the model, from 1, with the number of `#` mapped to that level by [`read.headings.anchor_level`](#readheadings). |
| `shift_headings(n)` | Markdown text | The text with each heading lowered by `n` levels, outside fenced code. |
| `bullet_list` | a list, a tuple or the output of a filter such as `map`, of strings or numbers | Each item as a list item, with its continuation lines indented. |

<!-- example: record-template -->
```jinja template templates/term.md.j2
{# metaplasmos:record-template@1 #}
{{ record.term | escape_markdown | heading(1) }}

{{ record.definition | escape_markdown }}

{{ record.examples | map("escape_markdown") | list | bullet_list }}
```
<!-- /example -->

The value passed to the filter `escape_markdown` is replaced by a reserved character until the template output has been read by the Markdown reader. Each filter after `escape_markdown` acts on that character, so among the four filters, only `heading`, `bullet_list` and `escape_markdown` itself may follow it, and a second `escape_markdown` keeps the same literal text. A record or a template is rejected when it holds a character of plane 16, U+100000 to U+10FFFF, which the reader reserves.

A field without `escape_markdown` is read as Markdown, so a field that holds Markdown keeps its headings, emphasis and links. A template that reads a missing field is rejected, also inside `{% if %}`. To read an optional field, a template can test it first with `{% if record.note is defined %}`. A heading deeper than six `#` is rejected by the filters `heading` and `shift_headings`. The template runs in the sandbox of Jinja, and no HTML escaping applies.

#### Template parameters

A template parameter carries a choice that varies by document, not by record, such as the form of a list. Under the contract `metaplasmos:record-template@2`, the parameters of a template must be declared in a second comment, right after the contract comment. Under `@3`, the [comment `wording`](#wording-slots) may precede it. The comment `parameters` must open with `parameters:`, and maps each name to a declaration with two optional keys:

- `default`, a string, a number or a boolean: the value received by the template when none is set in the spec. Each parameter declared without a `default` must be set in the spec;
- `choices`, a list of such values: the only values admitted for the parameter.

Each value is set in the spec, in `read.records.parameters.<contract>.<name>`, where `<contract>` is the record contract, as in `templates`. In the template, the value is read as `parameters.<name>`. Without the comment `parameters`, the set of parameters is empty.

<!-- example: template-parameters -->
```jinja template templates/term.md.j2
{# metaplasmos:record-template@2 #}
{# parameters:
  form: {default: list, choices: [list, sentence]}
  separator: {default: ", "}
#}
{% if parameters.form == "list" %}({{ record.examples | join(parameters.separator) }})
{%- else %}For example {{ record.examples | join(parameters.separator) }}.{% endif %}
```

```yaml spec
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

The values merge name by name from the spec to the document to the part. Hence, the values for the part of this spec are `form: sentence` and `separator: "; "`. A lower level can clear the inherited values of a contract with `example:term@1: null`. The template reads a value as Markdown, as it reads a field without `escape_markdown`. With the values of this spec, the record `glossary/fixed-point.yml` below prints in the form `sentence`, with the separator `; `:

```yaml file glossary/fixed-point.yml
_schema: example:term@1
term: Fixed point
definition: A point that a map sends to itself.
examples: [zero under squaring, one under squaring]
```

```tex output tex/glossary/fixed-point.tex
For example zero under squaring; one under squaring.
```
<!-- /example -->

The run stops before any file is written when:

- a parameter set in the spec is not declared by the template; a template `@1` declares no parameter;
- a required parameter is left unset in the spec;
- a value is `null`, a list or a mapping, has another kind than the default, or lies outside `choices`;
- a value holds a character of the reserved range;
- values are set in `parameters` for a contract without an entry in `templates`;
- the declaration holds a key other than `default` and `choices`, or a default outside its `choices`.

When a parameter absent from the declaration is read during the rendering, an error that names the parameter is raised, also under `default` or `is defined`. No error is raised for a declared parameter that is never read by the template.

#### Wording slots

A wording slot holds a fixed text of a record template, such as a heading or the sentence around a list. That text can be printed in the language of each document. A template under `metaplasmos:record-template@3` must declare each slot read in it, except the two implicit slots described below, in a comment that opens with `wording:`. This comment must follow the contract comment, before or after the comment `parameters`. Three keys are available:

- `interface`, required: the name and the version of the set of slots, such as `example-glossary@1`;
- `language`, required: the language tag of the defaults, such as `en`;
- `slots`: the declaration of each slot, by slot name. A slot name must be a letter followed by letters, digits or `_`.

The declaration of a slot holds a required `default` and, for a text slot only, optional `placeholders`. The `default` fixes the kind of the slot:

- a string declares a text slot. Its `placeholders` list the fields of the text, each written `{name}`, as in the `str.format` syntax of Python. The fields of the default must be the placeholders. Each field must be a plain name, without an attribute, an index, a conversion or a format specification, and a literal brace must be written `{{` or `}}`;
- a mapping of strings declares a table slot. A table slot maps each identifier of a record, such as the kind of an entry, to its word. A word of a table prints as written, braces included.

Every interface under `@3` also holds two implicit slots, `list_separator` and `range_separator`. Their defaults are `", "` and `"–"`. The [filters of the wording](#filters-of-the-wording) print these slots. A template reads both slots without declaring them. The run stops when a template declares either of them.

A slot is read in one of three forms:

| Slot | Read | Result |
| ---- | ---- | ------ |
| text without placeholders | `{{ wording.heading }}` | The text. |
| text with placeholders | `{{ wording.see(entries=...) }}` | The text, with the argument of the same name in place of each field. |
| table | `{{ wording.kinds[entry.kind] }}` | The word of the identifier, or `none` for an identifier absent from the table or not a string. |

`{{ none }}` prints `None`, so each read of a table should have its own fallback, such as `or entry.kind`:

<!-- example: wording-slots -->
```jinja template templates/glossary.md.j2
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

{{ wording.see(entries=record.refs | join_list) }}
```
<!-- /example -->

The text of a slot prints as literal text, as a value passed through `escape_markdown` does. As after `escape_markdown`, only `heading`, `escape_markdown` and `lead_in` may follow a wording value. A list of such values may pass through `bullet_list` or `join_list`. Another filter, such as `upper`, acts on the reserved character of the value and leaves the text unchanged. The argument of a placeholder reads as Markdown, as a field without `escape_markdown` does. Therefore, to print literally inside a slot, a record field must pass through `escape_markdown` first. The run stops, before any file is written, at a read that:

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

<!-- example: wording-values -->
```yaml spec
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
<!-- /example -->

The values of one language are selected by the key `language`. For each slot, the tags are read in turn: the tag of `language`, then that tag without its last subtag, and so on. The search stops at the `language` of the defaults. Under `fr-CA`, the tags are `fr-CA` and `fr`. Tags compare without regard to case. The value of `fr-CA` overrides a text value of `fr`, and overrides a table of `fr` entry by entry. A text slot without a value under any of these tags prints its default, and so does each table entry without a word. These slots and entries are listed in a `UserWarning` at each render of a record, and Python prints an identical warning once by default. No warning is issued when the tags read include the `language` of the defaults, such as `en` under `en-GB`, since the defaults are the values of that language. Without `language`, every slot prints its default, and no warning is issued. The implicit slots print their defaults without a warning. Only the form of a tag is checked, so a tag of that form outside the registry of BCP 47, such as `french`, prints the defaults with a warning.

##### Filters of the wording

Under `@3`, three filters print punctuation taken from the wording:

| Filter | Input | Result |
| ------ | ----- | ------ |
| `join_list` | a list, a tuple or the output of a filter such as `map`, of strings or numbers | The items, joined by `list_separator`. |
| `collapse_ranges(group, ordinal, name, minimum=3)` | a list of integers or of mappings | A list of texts, in which each range of consecutive items prints as the names of its first and last items around `range_separator`. |
| `lead_in(terminator, qualifier=none)` | a string or a number on one line | The value as the label of a lead-in that ends with `terminator`, followed by `qualifier` between parentheses. |

A range holds at least `minimum` consecutive items of one group: the ordinal of each item exceeds the ordinal of the previous item by one. Each range extends while the ordinal increases by one from item to item, and the items outside a range print one by one. An integer item, such as a page number, serves as its own ordinal and name. The arguments `ordinal` and `name` each name a key of every mapping item. When given, `group` names a third key. Without `group`, all items form one group. The filter keeps the order of the items and removes no item. Therefore, a repeated ordinal ends a range. A separator prints as literal text, whereas an item or a name reads as Markdown. Therefore, a template prints the names literally when it passes the output of `collapse_ranges` through `map("escape_markdown")`. With `pages: [1, 2, 3, 4, 7]`, the last line of the template below prints `See 1–4, 7.` in Markdown. In LaTeX, the en dash becomes `-` under the default `character_normalization` of [`write.latex.inline`](#writelatexinline):

<!-- example: collapse-ranges -->
```jinja template templates/pages.md.j2
{# metaplasmos:record-template@3 #}
{# wording:
  interface: example-pages@1
  language: en
  slots:
    see: {default: "See {entries}.", placeholders: [entries]}
#}
{{ wording.see(entries=record.pages | collapse_ranges | join_list) }}
```

```yaml file pages.yml
_schema: example:pages@1
pages: [1, 2, 3, 4, 7]
```

```yaml spec
read:
  records:
    templates:
      example:pages@1: templates/pages.md.j2
documents:
  - format: [latex, markdown]
    parts:
      - file: pages.yml
```

```markdown output tex/pages.md
See 1–4, 7.
```

```tex output tex/pages.tex
See 1-4, 7.
```
<!-- /example -->

The filter `lead_in` depends on no key of `read.paragraphs`. Both writers print its lead-in as they print a lead-in read from Markdown. Thus, the LaTeX writer applies to this lead-in the templates of [`write.latex.paragraphs`](#writelatexparagraphs). The terminator and the qualifier may each be a wording value. An empty terminator prints `default_terminator`, as a label without a mark does. Metaplasmos removes the spaces and tabs that separate the lead-in from the next text. With the value `colon: " :"` under `fr`, the last line of the template below prints `\textbf{Méthode :}` before the summary, under the default `lead_in_template`:

<!-- example: lead-in -->
```jinja template templates/method.md.j2
{# metaplasmos:record-template@3 #}
{# wording:
  interface: example-method@1
  language: en
  slots:
    colon: {default: ":"}
#}
{{ record.title | lead_in(wording.colon) }} {{ record.summary }}
```

```yaml settings
language: fr
read:
  records:
    templates:
      example:method@1: templates/method.md.j2
    wording:
      example:method@1:
        values:
          fr:
            colon: " :"
```

```yaml input method.yml
_schema: example:method@1
title: Méthode
summary: Les mesures sont répétées.
```

```tex output
\textbf{Méthode :} Les mesures sont répétées.
```
<!-- /example -->

The lead-in must open a paragraph: at the top level, in a list item, in a quotation or in a callout. The label must not end with whitespace, with its terminator or with another mark of `.:;?!`. Therefore, the run stops on the label `Scope:` under the terminator `.`. Such a lead-in would print `Scope:.`. Instead, the terminator carries the final mark: the label `Scope` takes `lead_in(':')`.

##### Files of values

A file of values holds the values of one interface, so that a package can ship the values of its templates in several languages. Its first key must be `_schema: metaplasmos:wording-values@1`. The key `interface` is required, and the key `values` has the form of the settings:

<!-- example: files-of-values (uses wording-slots) -->
```yaml file values/glossary.yml
_schema: metaplasmos:wording-values@1
interface: example-glossary@1
values:
  fr:
    heading: Glossaire
    see: "Voir {entries}."
    kinds: {noun: nom, verb: verbe}
```

The settings below read this file and select the language `fr`. With them, the template of [Wording slots](#wording-slots) prints the record `glossary.yml` in French:

```yaml settings
language: fr
read:
  records:
    templates:
      example:glossary@1: templates/glossary.md.j2
    wording:
      example:glossary@1:
        values_file: values/glossary.yml
```

```yaml input glossary.yml
_schema: example:glossary@1
entries:
  - {term: point fixe, kind: noun}
  - {term: itérer, kind: verb}
refs: [Point fixe, Itération]
```

```markdown output
# Glossaire

- point fixe: nom
- itérer: verbe

Voir Point fixe, Itération.
```
<!-- /example -->

The `values` of the settings merge slot by slot, and the entries of a table entry by entry, from the spec to the document to the part. The inherited file is replaced as a whole by the `values_file` of a lower level, as is an entry of `templates`. After the merge, the `values` override the values of the file kept by the merge, named by the lowest level that names one. Therefore, a value set by the spec overrides the file of a document. That value can be cleared in the document with `null`, such as `fr: {heading: null}`, so that the value from the file of the document is printed. Likewise, one language can be cleared, such as `fr: null`, or one table entry, such as `kinds: {verb: null}`. The whole entry of a contract can be cleared at a lower level with `example:glossary@1: null`.

##### Errors of the wording

The keys `language` and `read.records.wording` are checked when the settings load. The template of a contract, its loaded files and the values of the contract are checked whenever a record of that contract renders, in every language of `values`, selected or not. When a check fails, the run stops before any file is written. The exit status is 2 when:

- `language`, or a language key of `values`, lacks the form of a language tag, such as `fr-CA`;
- values are set in `wording` for a contract without an entry in `templates`;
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
- values are set in `wording` for a template `@1` or `@2`;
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
- a template loads a file by a computed name, such as `{% include record.file %}`;
- a template `@1` or `@2` applies `join_list`, `collapse_ranges` or `lead_in`;
- the input of `join_list`, `collapse_ranges` or `bullet_list` is a string, a mapping or a set;
- an item of `join_list`, or a name read by `collapse_ranges`, is a boolean, `none` or a composite value;
- the items of `collapse_ranges` mix integers and mappings, or an integer item receives `group`, `ordinal` or `name`;
- a mapping item of `collapse_ranges` lacks a key named by the arguments, an ordinal is not an integer, or `minimum` is not an integer from 2;
- the label of `lead_in` is not a string or a number, is empty or spans two lines;
- the label of `lead_in` ends with whitespace, with its terminator or with another mark of `.:;?!`;
- the terminator of `lead_in` is not a string on one line, or its qualifier is not a nonempty string on one line;
- a lead-in of `lead_in` does not open a paragraph, its label leaves an emphasis or a link open, or the template cuts the output of the filter.

A record or its record template can be overwritten by an output only under the option `--force`. For the command `convert-file`, this check applies when a file is named by the option `--output`.

---

## LaTeX Writer Settings: `write.latex`

A template of `write.latex` is a Python format string, with three exceptions: `horizontal_rule.template` is printed as is, a template of `inline.marked_spans` without a field names a command, and `assembly.template` is a path. In a template, `{name}` stands for a field of its writer, and `{{` and `}}` print a brace. A template may omit a field. The settings fail to load when a template holds a field outside the fields of its writer, or when it is not a valid format string. The key and the field are named in the error, such as `write.latex.footnotes.footnote_template: unknown field {txt}`.

### `write.latex.headings`

Controls the sectioning commands of the heading levels and the environments that replace headings.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `commands` | `map[int, str]` | `{1: section, 2: subsection, 3: subsubsection, 4: paragraph}` | Mapping from heading level, relative to `read.headings.anchor_level`, to LaTeX command name. |
| `fallback_command` | `str` | `"paragraph"` | LaTeX command for heading levels beyond the `commands` map. |
| `environments` | `map[str, str \| map]` | `{}` | Heading text mapped to a LaTeX environment: its name, or a mapping with `environment` and `title_template`. |

<!-- example: write-latex-headings -->
```yaml settings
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
<!-- /example -->

A mapped heading opens its environment without emitting a section command. The environment closes before the next heading, before a raw TeX block, or at the end of the document.

A heading environment takes one of two forms:

| Form | Opening command |
| --- | --- |
| a name, such as `Abstract: abstract` | `\begin{abstract}`, without an argument |
| a mapping with `environment` and `title_template` | the environment followed by the template, in which `{title}` stands for the converted heading text |

With the mapping form, one environment can serve several headings and print the text of each. In the example below, the heading `Overview` opens `\begin{summarybox}[Overview]`. Without `title_template`, the environment is opened without an argument, as with the name form.

<!-- example: heading-environments -->
```yaml settings
write:
  latex:
    headings:
      environments:
        Abstract: abstract
        Overview:
          environment: summarybox
          title_template: "[{title}]"
```

```markdown input
# Overview

The summary.
```

```tex output
\begin{summarybox}[Overview]

The summary.

\end{summarybox}
```
<!-- /example -->

### `write.latex.inline`

Controls inline formatting: bold, italic, code, line breaks, math, marked spans, and character handling.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `bold_command` | `str` | `"textbf"` | LaTeX command for bold text. |
| `italic_command` | `str` | `"textit"` | LaTeX command for italic text. |
| `code_command` | `str` | `"texttt"` | LaTeX command for inline code. |
| `line_break_command` | `str` | `"newline"` | LaTeX command for hard line breaks. |
| `inline_math_template` | `str` | `"${content}$"` | Template wrapping inline math. `{content}` and `{text}` stand for the formula; a template without a field precedes it. |
| `marked_spans` | `map[str, str]` | `{highlight: "\\textbf{{{text}}}"}` | Name of each marked span, as declared in `read.inline.marked_spans`, mapped to its LaTeX template. `{text}` and `{content}` stand for the marked content. A template without a field names a command, and the content is its argument. |
| `texttt_escape_map` | `map[str, str]` | *(see below)* | Character escape sequences inside `\texttt{}`. |
| `text_escape_map` | `map[str, str]` | *(see below)* | Character escape sequences of literal text. An empty map leaves literal text unescaped. |
| `character_normalization` | `list[list[str, str]]` | *(see below)* | Pairs `[source_char, replacement]` applied to literal text and to raw TeX. |
| `quotation_template` | `str` | ``"``{text}''"`` | Template of a quotation read by `read.inline.straight_quotes`. `{text}` stands for its content. |

When no template is set for the name of a marked span, the content of the span is written alone.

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

Literal text, such as prose, headings, link texts, table cells and footnotes, is escaped by the LaTeX writer. Raw TeX is left unchanged. Raw TeX is a command such as `\url{...}` together with its bracket and brace arguments, or one of the escapes `\(`, `\)`, `\[`, `\]`, `\,`, `\;`, `\:` and `\\`. Any other backslash before a punctuation character, such as `\%`, makes the character literal, and a special character of LaTeX is then always escaped. A character reference, such as `&#91;` or `&amp;`, is also read as literal text, as in Obsidian. For a character whose escape stays raw TeX, a reference is the only literal form: `&#92;` gives `\textbackslash{}`. The other special characters of LaTeX stay unescaped by default, because they can belong to raw commands in prose written for LaTeX.

Typographic Unicode characters (right single quotation mark, en-dash, ligatures) are normalized into LaTeX-safe equivalents by the default entries of `character_normalization`.

<!-- example: write-latex-inline -->
```yaml settings
write:
  latex:
    inline:
      bold_command: textbf
      marked_spans:
        highlight: "\\hl{{{text}}}"
      inline_math_template: "${content}$"
```
<!-- /example -->

### `write.latex.paragraphs`

Controls the lead-ins read by `read.paragraphs.lead_ins`. `{label}` stands for the label, without its terminator, `{qualifier}` for its qualifier, and `{terminator}` for the terminator as written, or `default_terminator` when the source writes none.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `lead_in_template` | `str` | `"\\textbf{{{label}{terminator}}} "` | Template of a lead-in without a qualifier, with the fields `{label}` and `{terminator}`. |
| `qualified_lead_in_template` | `str` | `"\\textbf{{{label}{terminator}}} ({qualifier}) "` | Template of a lead-in with a qualifier, with the fields `{label}`, `{qualifier}` and `{terminator}`. |
| `default_terminator` | `str` | `"."` | Terminator of a lead-in written without one, in LaTeX. |
| `terminator_templates` | `dict[str, str]` | `{}` | Template of the lead-ins without a qualifier, for each terminator as written, or `default_terminator` when the source writes none. A terminator absent from the map takes `lead_in_template`. |
| `qualified_terminator_templates` | `dict[str, str]` | `{}` | Template of the lead-ins with a qualifier, for each terminator as written, or `default_terminator` when the source writes none. A terminator absent from the map takes `qualified_lead_in_template`. |

With the defaults, the strong label is printed with its terminator. Therefore, a lead-in whose terminator is written inside the emphasis is printed as it is without `lead_ins`. A terminator written after the emphasis moves inside it, and a label without a terminator receives `default_terminator`. When a template omits `{terminator}`, the template itself supplies the only mark of the lead-in, as the macro `\lead` below does. Both writers print the terminator and the qualifier as literal text.

When `read.paragraphs.lead_ins` is on, a warning is raised for two settings, which print without an error but not as intended:

- one template of a pair set while the other keeps its default, or one terminator in only one of the two maps, when `read.paragraphs.lead_in_qualifiers` holds a pattern;
- a key of either map that is neither in `read.paragraphs.lead_in_terminators` nor `default_terminator`, while `read.records.templates` names no template, since the filter `lead_in` of a record template may pass any terminator.

<!-- example: write-latex-paragraphs -->
```yaml settings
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
<!-- /example -->

### `write.latex.links`

Controls how Markdown links map to LaTeX commands.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `external_link_template` | `str` | `"\\href{url}{text}"` | Template for `[text](url)` links. |
| `url_only_template` | `str` | `"\\url{url}"` | Template for bare-URL links `[url](url)`. |
| `autolink_template` | `str` | `"\\url{url}"` | Template for autolinks `<url>`. |
| `internal_ref_template` | `str` | `"\\ref{{{label}}}"` | Template for `[text](#heading)` links, whose label is built as described under `write.latex.labels`. |

The placeholders are `{url}` and `{text}` in `external_link_template`, `{url}` in `url_only_template` and `autolink_template`, and `{label}` in `internal_ref_template`.

<!-- example: write-latex-links -->
```yaml settings
write:
  latex:
    links:
      external_link_template: "\\href{url}{text}"
      internal_ref_template: "\\ref{{{label}}}"
```
<!-- /example -->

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
| `multi_cite_separator` | `str` | `" "` | Separator between the commands of one citation group, when a key of the group has a locator. |

<!-- example: write-latex-citations -->
```yaml settings
write:
  latex:
    citations:
      cite_template: "\\cite{{{keys}}}"
      cite_with_locator_template: "\\cite[{locator}]{{{keys}}}"
```
<!-- /example -->

### `write.latex.footnotes`

Controls footnote rendering.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `footnote_template` | `str` | `"\\footnote{{{text}}}"` | Template for `[^id]` footnotes. `{text}` expands to the footnote body. |

Footnote definitions follow standard Markdown syntax:

<!-- example: write-latex-footnotes -->
```markdown input
Text with footnote.[^1]
[^1]: Footnote body text.
```

```tex output
Text with footnote.\footnote{Footnote body text.}
```
<!-- /example -->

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

<!-- example: write-latex-images -->
```yaml settings
write:
  latex:
    images:
      path_prefix: ./figures
      path_suffix: .pdf
      validate_paths: true
      base_dir: .
```
<!-- /example -->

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

A block in a language of `read.code_blocks.raw_tex_languages` is raw TeX, which is wrapped in no environment.

<!-- example: write-latex-code-blocks -->
```yaml settings
write:
  latex:
    code_blocks:
      environment: lstlisting
      options_template: "language={language}"
```
<!-- /example -->

### `write.latex.horizontal_rule`

Controls thematic-break rendering.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `template` | `str` | `"\\hrule"` | LaTeX command emitted for `---` rules. |

<!-- example: write-latex-horizontal-rule -->
```yaml settings
write:
  latex:
    horizontal_rule:
      template: "\\hrule"
```
<!-- /example -->

### `write.latex.callouts`

Controls conversion of Markdown blockquote callouts (`> [!type]`) to LaTeX environments.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `environment_map` | `map[str, str]` | `{}` | Explicit mapping from callout type to LaTeX environment name, looked up with the normalized type, then with the type as written. |
| `default_environment_template` | `str` | `"{type}box"` | Fallback template for unmapped types. `{type}` expands to the normalized callout type. |
| `title_template` | `str \| null` | `"[{title}]"` | Template for the optional argument passed to the environment. Set to `null` to suppress titles. |
| `type_normalization` | `str` | `"lower"` | Case normalization for callout types: `"lower"`, `"upper"`, or `"none"`. |

<!-- example: write-latex-callouts -->
```yaml settings
write:
  latex:
    callouts:
      environment_map:
        note: notebox
        warning: warningbox
      default_environment_template: "{type}box"
      title_template: "[{title}]"
```
<!-- /example -->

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

Column and row spans use inline markers, as in [Tables with Colspan/Rowspan](usage-examples.md#17-tables-with-colspanrowspan).

### `write.latex.math`

Controls math block rendering.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `block_style` | `str` | `"dollars"` | Display-math delimiter style: `"dollars"` (`$$...$$`) or `"brackets"` (`\[...\]`). |
| `label_template` | `str` | `"\\label{{{label}}}"` | LaTeX template used when a closing display delimiter carries `{#label}`. |

[Math Blocks](usage-examples.md#13-math-blocks) shows the style `brackets` with its result.

### `write.latex.labels`

Controls the labels written after headings and the labels of internal links.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `auto_label_headings` | `bool` | `false` | Emit a `\label{}` after each heading. |
| `label_template` | `str` | `"\\label{{{label}}}"` | LaTeX template for labels. |
| `label_prefix` | `str` | `""` | Text prepended as is to each identifier, separator included, such as `sec-`. |

An identifier is derived from each heading by the reader. To form the label, the writer prepends `label_prefix` to this identifier. With the settings below, `## Some Section` receives `\label{sec-some-section}`, and `[see](#Some%20Section)` becomes `\ref{sec-some-section}`.

<!-- example: write-latex-labels -->
```yaml settings
write:
  latex:
    labels:
      auto_label_headings: true
      label_prefix: sec-
```

```markdown input
## Some Section

[see](#Some%20Section)
```

```tex output
\subsection{Some Section}
\label{sec-some-section}

\ref{sec-some-section}
```
<!-- /example -->

### `write.latex.wiki_links`

Controls the templates of wiki links, which receive the identifier of the target.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `link_template` | `str` | `"\\ref{{{label}}}"` | LaTeX template for `[[Target]]` links. |
| `alias_template` | `str` | `"\\ref{{{label}}}"` | LaTeX template for `[[Target\|alias]]` links. |

### `write.latex.substitutions`

Lists regular-expression substitutions applied, in order, to the converted LaTeX of each part. Each substitution is applied to the output of the previous one, so a later pattern can rely on an earlier rewrite. The substitutions are intended for a convention of the source that is expressed by no other rule.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `pattern` | `str` | Required | Python regular expression, compiled when the configuration is read. Inline flags such as `(?m)` set its mode. |
| `replacement` | `str` | Required | Replacement string, in which `\1` or `\g<name>` refers to a group of the pattern. |

<!-- example: write-latex-substitutions -->
```yaml settings
write:
  latex:
    substitutions:
      - pattern: '(?m)^\\textbf\{(.+?)\.\}\s*'
        replacement: '\\lead{\1} '
```
<!-- /example -->

When the key `substitutions` is declared in a document or a part, the inherited list is replaced as a whole, unlike a map, which is merged key by key. When a pattern is invalid, the conversion stops before any file is written.

---

### `write.<writer>.title_file`

Controls the title file of a part for one writer, in `write.latex.title_file` or `write.markdown.title_file`. A title file holds the first heading of the part, written by the writer of the group. The title file of a writer is written for a part under three conditions: the part names a `title_output`, the writer belongs to the `format` of its document, and a `template` is set in the group of the writer. The group may be set in a spec, a document or a part. The group of a part overrides that of its document key by key, and the group of a document overrides that of the spec. The conversion stops with an error when the group is set in a settings file of the command `convert-file`.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `template` | `str` | none | Template of the title file, in which `{title}` stands for the first heading written by the writer. Other braces must be doubled, as required by Python string formatting. |

<!-- example: title-file -->
```yaml spec
write:
  latex:
    title_file:
      template: "\\title{{{title}}}\n"
  markdown:
    title_file:
      template: "title: {title}\n"
```
<!-- /example -->

---

### `write.latex.assembly`

Controls the main LaTeX file of each document. In this file, the part files are inserted into a template by `\input` statements. The group may be set in a spec or a document, and the group of a document overrides that of the spec key by key. The conversion stops with an error when the group is set in a part or in a settings file of the command `convert-file`.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `template` | `str` | none | Path, relative to the spec folder, of a LaTeX template that contains the `{{content}}` placeholder. |
| `bibliography` | `str \| list` | none | Bibliography snippet inserted as `{{bibliography}}`. A list of strings is joined by newlines. |
| `template_vars` | `map` | `{}` | Extra key-value pairs available as `{{key}}` placeholders. |
| `document_font` | `str` | `"\\renewcommand{\\familydefault}{\\sfdefault}"` | LaTeX command setting the default document font, inserted as `{{document_font}}`. |
| `callout_title_font` | `str` | `"\\sffamily\\bfseries"` | LaTeX font command for callout title text, inserted as `{{callout_title_font}}`. |
| `callout_body_font` | `str` | `"\\sffamily"` | LaTeX font command for callout body text, inserted as `{{callout_body_font}}`. |

The path of the main file, `main` by default, is given by the key `main_output` of the document. The suffix `.tex` is appended to that path by the LaTeX writer. The keys `title`, `author` and `date` of a document describe the document, not its LaTeX form, so they stay outside `write`. Their values are available in the template as `{{title}}`, `{{author}}` and `{{date}}`.

<!-- example: latex-assembly -->
```yaml spec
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

For this spec, the template `templates/main.tex` may be:

```tex file templates/main.tex
\documentclass{article}
\title{{title}}
{{document_font}}
\begin{document}
\maketitle
{{content}}
{{bibliography}}
\end{document}
```
<!-- /example -->

A default callouts style file and icons are shipped with Metaplasmos under `metaplasmos/latex/`. The `metaplasmos-callouts.sty` file and the `icons/` folder must be available to LaTeX at compile time (e.g., alongside `main.tex` or on the LaTeX search path).

---

### `write.markdown.assembly`

Controls the main Markdown note of each document. In this note, the part notes are embedded into a template, with one Markdown link `![](PATH)` per part and a blank line between two embeds. The group may be set in a spec or a document, and the group of a document overrides that of the spec key by key. The conversion stops with an error when the group is set in a part or in a settings file of the command `convert-file`.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `template` | `str` | none | Path, relative to the spec folder, of a Markdown template that contains the `{{content}}` placeholder. |
| `template_vars` | `map` | `{}` | Extra key-value pairs available as `{{key}}` placeholders. |

The path of the main note is given by the key `main_output` of its document, and the suffix `.md` is appended to that path by the Markdown writer. PATH is the path of the part relative to the main note, in which a space is written as `%20`. When PATH holds `#`, `^`, `[`, `]` or `|`, the run stops, since such a note cannot be reached by a link of Obsidian. The placeholders `{{title}}`, `{{author}}` and `{{date}}` are replaced by the plain text of the keys of the document, or by an empty text when a key is absent.

<!-- example: markdown-assembly -->
```yaml spec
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

For this spec, the template `templates/main.md` may be:

```markdown file templates/main.md
# {{title}}

Status: {{status}}

{{content}}
```
<!-- /example -->

---

## Markdown Writer Settings: `write.markdown`

The Markdown writer produces Obsidian Markdown, the dialect of the reader. A document read, written and read again therefore yields the same regions. Each link keeps its syntax: a Markdown link stays a Markdown link, and a wikilink stays a wikilink. In a spec build, Markdown is written for each document whose `format` names `markdown`. The writer is also used by the command `convert-file --to markdown` and by the Python API.

A character of literal text is escaped only where it could open or close a construct. A character of an inline construct, such as `*`, `#` or a character of a marker of `inline.marked_spans`, takes an escape at any place. A list marker, the number of an ordered item and a setext underline take an escape at the start of a line. The literal `\`, `[` and `]` take the references `&#92;`, `&#91;` and `&#93;`, since their escapes stay raw TeX. Punctuation of prose, such as `.`, `,`, `:` or `(`, stays as is, except a `(` that opens the literal text, written `&#40;`.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `headings.anchor_level` | `int` | `1` | Number of `#` written for level 1 of the model; set it to `read.headings.anchor_level` to write the source levels back. |
| `inline.marked_spans` | `map[str, str]` | `{highlight: "=="}` | Marker written around each marked span, by the name given to it in `read.inline.marked_spans`. |
| `code_blocks.raw_tex_language` | `str` | `"latex"` | Fence language of a raw TeX block, one of `read.code_blocks.raw_tex_languages`. |

<!-- example: write-markdown -->
```yaml settings
write:
  markdown:
    headings:
      anchor_level: 2
```
<!-- /example -->
