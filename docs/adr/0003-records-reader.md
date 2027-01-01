# ADR 0003: Reader of YAML records

**Status**: Accepted, 2026-12-29; amended 2026-12-30 (the work of each reader in answer 1); amended 2026-12-31 (template parameters in answers 6 and 8); amended 2027-01-01 (fixed text of templates in question 6 and answers 6 and 9); amended 2027-01-01 (declared lead-ins in the justification, answer 9, the limits and steps W3 and W6; reader of declarations in step W2); amended 2027-01-01 (the merge of `values_file` and the key `_schema` of a file of values in answer 6; extended files and the parameters of imported files in answer 9; the command of declarations and the imported files in step W2; step W4; the rules fixed by W2, the warning and the filters after a value in answer 9); amended 2027-01-01 (the qualifier, the rules of step W3 and the filters after a value in answer 9; the dependency of step W3; the fifth limit; steps W3 and W5); amended 2027-01-01 (the gate and the revision of step W5; the dependency of step W5)

---

## Problem Statement

Several tools keep their records in YAML and publish some of these records as documents, such as a note in Markdown or a report in LaTeX. In this record, a *producer* is a tool that owns records and their schema, and a *consumer* is a project that runs the converter and writes its specification file. The [shared document model](0001-shared-document-model.md) accepts Markdown or the model from a producer. Therefore, each producer of records writes its own code that turns fields into headings, lists and paragraphs. Some documents also need *derived values*: values that a producer computes from several records or from a rule of its own, and that no record stores. For instance, a count of the open items across several records exists only in the code of the producer.

A template also prints *fixed text*, supplied by no field of the record. Fixed text includes lead words ("See also"), labels ("Part of speech:"), connecting words ("in"), list separators and range dashes. Under the contracts `@1` and `@2`, a consumer can change that text only through a copy of the whole template. The copy also copies the algorithms of the template, and it diverges from its source when the producer revises the template. Moreover, a document in another language needs other words for the same positions.

**Questions to be addressed**:

1. Which unit turns a YAML record into the document model?
2. Which values does a producer compute before the converter reads its record?
3. In which form does a consumer state how a record becomes text?
4. Where do the defaults of a producer live?
5. Which contract binds a template, and how does a specification name the template of a record?
6. How does a consumer change the fixed text of a template, and select its language, without a copy of the template?

---

## Decision Drivers

- **Agnosticism**: no code of the converter depends on the schema of a record, as the [shared document model](0001-shared-document-model.md) requires.
- **Single derivation**: each derived value has one implementation, in the code of the producer that owns the source records.
- **Configurability**: each consumer chooses how each type of record becomes text.
- **Reuse**: one mechanism serves every producer of records, and that mechanism reuses existing components where they exist.
- **Producer independence**: a producer depends on no part of the converter.
- **Output coverage**: every writer of the model receives the result, so a record reaches LaTeX and Markdown alike.
- **Dependency cost**: each new dependency installs and pins with the Python environment of the package.
- **Literal values**: a value of fixed text prints as written, and a misspelled name or a malformed value stops the run before any write.
- **Versioning**: each change of the slots of a template raises the version of a named identifier.
- **One language value**: one value selects the language of every unit that prints fixed text.

---

## Considered Options

The options for the converting unit answer questions 1 and 2. The options for the conversion rules and for the defaults answer questions 3 and 4. The options for the fixed text answer question 6.

For the converting unit:

1. **Producer writes Markdown**: each producer turns its own records into Markdown, and the Markdown reader reads that Markdown.
2. **Reader of raw records**: a reader of the converter reads each record as stored, and the conversion rules of the consumer compute every derived value.
3. **Resolved record, then reader**: a producer whose documents need derived values first writes a *resolved record*: a YAML record of its own contract, holding every derived value already computed. A reader of the converter reads that resolved record, or a record without derived values, through the conversion rules of the consumer.

For the conversion rules:

1. **Declarative mapping**: a mapping file assigns a node of the model to each field path, with format strings for text that combines several fields.
2. **Templates to Markdown**: a Jinja template renders the record into Markdown, and the Markdown reader reads that Markdown.

For the defaults:

1. **Consumer only**: each consumer writes the templates of its types of record.
2. **Producer defaults**: a producer ships default templates for its types of record, and a consumer may replace each of them.

For the fixed text:

1. **Fixed words**: the template keeps its words, and a consumer copies the template to change them.
2. **Template per language or style**: the producer ships one variant of the template for each language and each style.
3. **String parameter per phrase**: each phrase is a parameter of the contract `@2`, read as Markdown.
4. **Pattern per construct**: each construct is a parameter of the contract `@2` whose value holds placeholders, such as `"See also {entries}."`.
5. **Declared slots**: the template declares each position of fixed text as a *wording slot* with a default, and the reader checks each value.
6. **Declared slots with a language**: option 5, with a key that selects the language of the values, and filters whose punctuation is itself a wording slot.
7. **Declared slots with a language and the fixed text of the writers**: option 6, extended with templates for the fixed text of the writers, such as the period of a lead-in.
8. **Message catalogs**: the Jinja extension for gettext, with one catalog per language, keyed by the English text of each message.
9. **Generic words of the converter**: option 6, extended with generic words per language shipped by the converter, such as "see" and "and".
10. **Words resolved by the producer**: the producer writes the words into the resolved record, and a record of the consumer overrides them.
11. **Word files of the producer**: the producer ships one file of words per language, and the reader loads the file, although the template declares no slot.
12. **Macro library of the converter**: the converter ships macros that the templates of producers import.
13. **Structure-only default**: the default template prints no fixed text, or the template of the consumer replaces every default.
14. **Fixed text in the records**: the author of each record writes the fixed text into the fields of the record.

---

## Analysis of Options

### Converting unit

| Driver | Producer writes Markdown | Reader of raw records | Resolved record, then reader |
| --- | --- | --- | --- |
| Agnosticism | HIGH | HIGH (the conversion rules hold the schema) | HIGH |
| Single derivation | HIGH | LOW (the conversion rules compute the derived values again) | HIGH |
| Configurability | LOW (headings and lists fixed in the code of the producer) | HIGH | HIGH |
| Reuse | LOW (one conversion into Markdown per producer) | HIGH | HIGH |

The three units score alike on producer independence, output coverage and dependency cost. Each unit leaves the producer free of the converter and reaches the model. The dependency follows from the form of the conversion rules.

### Conversion rules

| Driver | Declarative mapping | Templates to Markdown |
| --- | --- | --- |
| Single derivation | HIGH (a mapping file holds no logic) | MEDIUM (a template can filter and compute) |
| Configurability | MEDIUM (no conditions or loops in a mapping file) | HIGH |
| Reuse | MEDIUM (a file format of its own) | HIGH (a standard engine and the existing Markdown reader) |

The two forms score alike on dependency cost. A mapping file adds no dependency, and Jinja2 installs and pins with the environment of the package.

### Place of the defaults

| Driver | Consumer only | Producer defaults |
| --- | --- | --- |
| Configurability | HIGH | HIGH (each default replaceable) |
| Reuse | LOW (the consumers of a producer write the same templates again) | HIGH |
| Producer independence | HIGH | MEDIUM (the default templates depend on the template contract of the converter) |
| Agnosticism | HIGH | HIGH (the converter names no producer) |

### Fixed text

| Option | Reuse | Configurability | One language value | Literal values | Versioning | Agnosticism | Output coverage |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1. Fixed words | LOW | LOW | LOW | MEDIUM | LOW | HIGH | MEDIUM |
| 2. Template per language or style | LOW | LOW | LOW | MEDIUM | LOW | HIGH | MEDIUM |
| 3. String parameter per phrase | LOW | LOW | LOW | MEDIUM | LOW | HIGH | MEDIUM |
| 4. Pattern per construct | LOW | LOW | LOW | LOW | LOW | HIGH | MEDIUM |
| 5. Declared slots | MEDIUM | MEDIUM | LOW | HIGH | MEDIUM | HIGH | MEDIUM |
| 6. Declared slots with a language | HIGH | HIGH | MEDIUM | HIGH | MEDIUM | HIGH | MEDIUM |
| 7. Declared slots with a language and the fixed text of the writers | HIGH | HIGH | HIGH | HIGH | MEDIUM | HIGH | HIGH |
| 8. Message catalogs | HIGH | MEDIUM | MEDIUM | LOW | LOW | HIGH | MEDIUM |
| 9. Generic words of the converter | HIGH | HIGH | MEDIUM | HIGH | MEDIUM | MEDIUM | MEDIUM |
| 10. Words resolved by the producer | LOW | LOW | LOW | MEDIUM | HIGH | HIGH | MEDIUM |
| 11. Word files of the producer | MEDIUM | MEDIUM | LOW | MEDIUM | MEDIUM | HIGH | MEDIUM |
| 12. Macro library of the converter | MEDIUM | LOW | LOW | LOW | MEDIUM | MEDIUM | MEDIUM |
| 13. Structure-only default | LOW | LOW | LOW | LOW | HIGH | HIGH | MEDIUM |
| 14. Fixed text in the records | LOW | LOW | LOW | LOW | MEDIUM | HIGH | MEDIUM |

The fourteen options score alike on producer independence, since no option makes a producer depend on the converter outside its templates. Dependency cost is reported without a score: option 8 needs a compiler of catalogs, such as `msgfmt` or Babel, and option 9 makes the converter maintain word data for each language. The other options need only the standard library, PyYAML and Jinja2, all three already required by the package.

---

## Conclusions

### Decision

**Chosen options**: resolved record, then reader; templates to Markdown; producer defaults; for the fixed text, declared slots with a language and the fixed text of the writers.

**Justification**: the resolved record keeps each derived value in the code of its producer, so no code outside the producer computes it. One reader of the converter serves every producer, and templates reuse a standard engine and the Markdown reader. Default templates let a producer state its usual headings and lists once, and each consumer may still replace them. The dependency of these defaults on the template contract is the cost accepted for that reuse.

The fixed text of a template becomes a set of declared wording slots. The name and the default of each slot belong to the producer, and its value belongs to the consumer. Therefore, the consumer can change a word without a copy of the template. Every value is checked against the declared slots before any write, and it prints as literal text. One language key selects the values of a document, and the writers read the same key. The fixed text of the writers, such as the quotes of the Markdown writer, joins the same model in a later step, so that the punctuation of a quotation keeps one owner. The [decision on lead-ins](0005-lead-ins-of-paragraphs.md) gives the terminator of a lead-in one owner.

**Discarded options**:

- **Producer writes Markdown**: implements the conversion into Markdown once per producer, and fixes the headings and lists in code.
- **Reader of raw records**: repeats each derived value in every conversion rule that needs it.
- **Declarative mapping**: admits no conditions or loops, and adds a file format of its own.
- **Consumer only**: makes the consumers of a producer write the same templates again.
- **Fixed words**: a copy of the template also copies its algorithms, and each copy diverges from its source when the producer revises the template.
- **Template per language or style**: the number of variants grows with the product of the languages and the styles.
- **String parameter per phrase**: a value reads as Markdown, so a `*` in a value becomes emphasis. Each value passes through the arguments of the macros, and a document in another language needs one setting for each phrase.
- **Pattern per construct**: `str.format` ignores an unused argument, so a pattern that lacks `{entries}` drops the entries and reports no error. The names of the placeholders carry no version.
- **Declared slots** and **word files of the producer**: no unit selects the language of the values, and the punctuation of lists and ranges has no owner.
- **Declared slots with a language**: the period of a lead-in and the quotes of the Markdown writer stay fixed in the writers, so the punctuation of a lead-in keeps two owners.
- **Message catalogs**: each message is keyed by its English text, so a change of a default leaves every translated message of it without a key. A misspelled key passes without an extraction step, and a message without a translated text falls back to English silently.
- **Generic words of the converter**: the converter would curate a vocabulary across the domains of its producers, against the driver of agnosticism.
- **Words resolved by the producer**: each producer builds a mechanism of its own, although the schema of the record versions every change.
- **Macro library of the converter**: the words stay inside macros, so a consumer still has no route to change them.
- **Structure-only default**: a consumer still writes every word in a template of its own.
- **Fixed text in the records**: the author of each record writes the same words again in every record.

### Final Answers

1. **Unit.** Two readers turn a YAML record into the model. The reader of records, `readers.records`, renders the record into Markdown through its template. The Markdown reader builds the model from that Markdown. Then the reader of records restores each value passed through `escape_markdown` as literal text of the model.
2. **Values computed first.** A producer computes every derived value, and writes it into a resolved record. A record without derived values is read as stored.
3. **Form.** A template renders the record into Markdown with Jinja, and the Markdown reader reads the result. The converter may add filters and variables of its own to the context of a template. These filters and variables form the template contract of the converter.
4. **Defaults.** A producer may ship default templates for its types of record. In its specification file, a consumer names the template of each type of record: a default of the producer, or a template of its own.
5. **Template contract.** The converter publishes the filters and variables of the template contract, and gives the contract a version of its own. The contract names no producer. A producer that ships default templates declares the converter as a dependency of those templates alone, and tests them with the converter. Under these conditions, the producer writes in a published contract of a declared dependency, and its other code depends on no code of the converter.
6. **Specification.** The reader `readers.records` reads each part whose `file` ends in `.yml` or `.yaml`. The group `read.records.templates` maps the contract that a record names in `_schema` to its template. The `read` block of a part overrides an entry of that map, as it overrides every group of `read`. A record without `_schema`, or of a contract absent from the map, stops the conversion with an error. A template is either a path relative to the folder of the specification, or a file of an installed package, written `{package: <name>, path: <file>}`. A lower entry of `templates` replaces the inherited entry whole, so that a path of the consumer never resolves in the package of an inherited entry. The group `read.records.parameters` maps the same contract to the values of the parameters of its template. These values merge name by name from the specification to the document to the part, and an entry `null` clears the values that a contract inherits.

   The group `read.records.wording` maps the same contract to the values of the wording slots of its template, as answer 9 defines them. The entry of a contract holds three optional keys:
   - `values` maps a language tag to the value of each slot in that language;
   - `values_file` names a file of values, either a path relative to the folder of the specification or `{package: <name>, path: <file>}`;
   - `interface` names the slot interface filled by the values, and the reader rejects it when the template declares another interface.

   A file of values must open with the key `_schema: metaplasmos:wording-values@1`, as required by the workspace conventions for a file format defined by a tool. After that key, the file holds the same keys `interface` and `values`, and its `interface` is required. The `values` of the levels merge slot by slot, from the specification to the document to the part, and a lower `values_file` replaces the inherited file whole. After the merge, the `values` override the file kept by the merge, named by the lowest level that names one. Therefore, a value set by the specification overrides the file of a document, and the document can clear that value with `null` to print the value of its file. An entry `null` clears the inherited value at its position: the entry of a contract, the values of one language, the value of one slot or one entry of a table. Values for a contract without a template stop the run, as parameters do.

   The settings key `language` sits beside `read` and `write`, in the specification, in a document, in a part and in the settings file of `convert-file`, and merges like them. Its value is a language tag of BCP 47 (Best Current Practice 47), the standard of the Internet Engineering Task Force for language tags. The reader of records receives the key as an argument, and the writers share it, so that one value selects the language of every unit that prints fixed text. The key sits beside `read` and `write` for two reasons: the settings file of `convert-file` has no root of its own, and one specification may hold documents in two languages.
7. **Content of the contract.** The contract `metaplasmos:record-template@1` holds one variable, `record`, the parsed YAML mapping, and four filters:
   - `escape_markdown` escapes the syntax of the dialect of the reader, the marked spans that `read.inline` sets included;
   - `heading(level)` writes a heading at a level of the model, with the number of `#` that `read.headings.anchor_level` maps to that level;
   - `shift_headings(n)` lowers every heading of a Markdown value by `n` levels, so that the value nests under a heading of the template;
   - `bullet_list` writes each item of a sequence as a list item, and indents its continuation lines.

   Each template opens with the comment `{# metaplasmos:record-template@1 #}`. The reader rejects a template whose declaration is missing or names another version. An undefined field raises an error, the Jinja environment is sandboxed, and no HTML escaping applies. The name takes the form of the contracts of records, although no schema registry lists it.
8. **Template parameters.** The contract `metaplasmos:record-template@2` adds the variable `parameters` to the contract `@1`. A parameter carries a choice that varies by document, not by record, such as the form of a list of references. The template declares each parameter in a second comment, `{# parameters: ... #}`, with an optional `default` and optional `choices`. The specification must set each parameter that declares no `default`. The reader binds each declared parameter to the value of the specification or to its default. Before any write, the reader stops the run on:
   - a value for an undeclared parameter;
   - a required parameter left unset;
   - a value of another kind than the default, or outside `choices`;
   - a value that holds a reserved character.

   A read of an undeclared parameter raises an error that names it, when the template runs that read.

   The template declares its parameters because it ships from a producer to consumers who do not read its code. The declaration lists the names that a consumer may set, and lets the reader reject a misspelled name instead of ignoring it. The contract takes a new version because a variable added to the context changes the contract, as answer 3 states. Therefore, a template that reads `parameters` must fail on a reader of `@1` with a message on its version, not on an undefined variable. The reader implements both versions. It passes `parameters` only to a template `@2`, since a template `@1` takes no value.

   A template variant per form, chosen per document through `templates`, needs no change of the converter. However, a variant serves only the forms that its producer ships, and the number of variants grows with each combination of choices.
9. **Wording.** The contract `metaplasmos:record-template@3` adds wording slots to the contract `@2`. A *wording slot* is a position of fixed text in a template. Its name and its default belong to the template, and its value belongs to the specification. A parameter, by contrast, chooses a structure of the output, not its words. The template declares its slots in a comment `{# wording: ... #}`. That comment follows the contract comment, before or after the comment `parameters`:

   ```jinja
   {# metaplasmos:record-template@3 #}
   {# wording:
     interface: example-glossary@1
     language: en
     slots:
       see_also: {default: "See also {entries}.", placeholders: [entries]}
       part_of_speech: {default: {noun: noun, verb: verb}}
   #}
   ```

   The comment `wording` names two properties of the whole template:
   - `interface` identifies the *slot interface*, the names, defaults and placeholders of the slots, and a template must raise its version at each change of a slot or a default;
   - `language` is the language tag of the defaults, so that a document in that language needs no value.

   The default of a slot fixes its kind. A string makes a *text slot*, whose `placeholders` list the names of the fields in the `str.format` syntax, already used by the keys `write.latex.*_template`. A mapping makes a *table slot*, whose keys are identifiers declared by a record, such as the kinds of its parts. A record declares such identifiers freely, so the specification must be able to supply the printed word of each one.

   A template reads the values through the global `wording`. Under `@3`, `parameters` is also a global, so that a macro imported without context reads both; `record` stays in the context of the render. The template reads a slot in one of three forms:
   - a text slot without placeholders prints as `{{ wording.name }}`;
   - a text slot with placeholders is called with one keyword argument per placeholder, as in `{{ wording.see_also(entries=record.related | join_list) }}`, so that the call checks its arguments against the declared placeholders;
   - a table slot is indexed by an identifier, as in `{{ wording.part_of_speech[record.kind] or record.kind }}`, and returns `none` for an identifier absent from the table, so that the template supplies its own fallback.

   A read by a computed name, `wording[name]`, is checked when the template renders. Three reads stop the run with an error that names the template and the slot:
   - a call with a missing or an extra argument;
   - a text slot with placeholders, printed without a call;
   - a read of an undeclared slot.

   The fixed text of a value prints as literal text. Each placeholder receives the text passed by the template, read as Markdown, so the template must apply `escape_markdown` to a field that must read literally. Only `heading`, `escape_markdown` and `lead_in` may follow a wording value, since another filter acts on the marker of the value instead of its text. Likewise, only `bullet_list` and `join_list` may follow a list of such values. A value passed again through `escape_markdown` keeps its text, since the filter restores each marker inside its input before it writes its own. For the same reason, the Markdown reader does not see the characters of a value. Therefore, punctuation recognized by the reader, such as the straight quotes of a quotation or the terminator of strong emphasis written in the template, must stay in the text of the template. A lead-in declared with `lead_in` receives its terminator as an argument instead.

   The specification selects the language through the key `language` of answer 6. Tags compare without regard to case, and a tag without values falls back to the tag without its last subtag, as `fr-CA` falls back to `fr`. When the selected language or one of its fallback tags matches the language of the defaults, the reader prints the defaults and does not warn. Under another language, a slot without a value prints its default, and the reader issues a `UserWarning` at each render of a record, listing each such slot. Python prints an identical warning once by default. A table slot merges entry by entry, so that a lower level or the selected language replaces one word without a copy of the table. An identifier listed in the default table but absent from the selected language prints its default entry, and the same `UserWarning` lists it. Without a key `language`, the reader prints the defaults and does not warn.

   The reader checks every value set of a contract whenever a record of that contract renders, for every language of the entry, selected or not. Before any write, the run stops on:
   - a value whose fields differ from the declared placeholders, by an undeclared field or a missing field;
   - a field with an attribute, an index, a conversion or a format specification, such as `{entries.__class__}`, `{0}` or `{entries!r}`;
   - an undeclared slot, in the specification or in a file of values;
   - a value of another kind than the default, and a key or an entry of a table that is not a string;
   - a comment `wording` without `interface` or `language`, a `values_file` whose path names a missing file, and values whose interface differs from that of the template;
   - a template that reads a name of a later contract, such as `wording` under `@2`;
   - an imported file of a template `@3` without a contract, or with a contract later than `@3`, and an imported file whose name is computed.

   Step W2 also fixes these rules:
   - the implicit slots print their defaults without a warning;
   - a text slot printed without its call, a table slot printed directly and `wording` printed directly stop the render;
   - a placeholder argument other than a string or a number, a boolean included, stops the render;
   - an empty value prints nothing;
   - `language: null` at a lower level clears the inherited language;
   - a missing loaded file stops the run, also under `ignore missing` or in a list of alternatives;
   - status 2 marks a missing template, loaded file or file of values, and a file of values that breaks its format, since the workspace conventions require status 2 for a wrong `_schema`;
   - status 3 marks a package that is not installed or is not a folder on disk;
   - status 1 marks a failed check of the values or of the declarations against the template;
   - the command `template-declarations` refuses an output that names the template or a file loaded by it, and takes no `--force`.

   The imported, included and extended files of a template are found before the render, and each file must declare every slot read in it, except the implicit slots. The slots declared by these files combine into one set, and two files conflict when they declare one slot with different defaults or placeholders. The main template alone carries `interface` and `language`, since its interface versions the whole set of files. Only the main template may also declare the parameters, so a comment `parameters` in another file stops the run. Templates `@1` and `@2` keep their checks, and their imported files stay unchecked.

   The contract adds two filters, whose punctuation is itself wording:
   - `join_list` joins a sequence of texts with the slot `list_separator`, whose default is `", "`;
   - `collapse_ranges(items, group, ordinal, name, minimum=3)` returns a list of texts. In that list, each range of at least `minimum` consecutive items of one `group`, whose `ordinal` rises by one, prints as its first `name`, the slot `range_separator` and its last `name`.

   The default of `range_separator` is the en dash. Each item of `collapse_ranges` is either a mapping, read through the attribute names given as arguments, or an integer. An integer serves as its own ordinal and name, as for page numbers. The filter keeps the order of the items, and neither sorts nor removes duplicates. Without `group`, the items form one group. The run stops when an ordinal is not an integer, when an attribute is missing, or when `minimum` is below 2. The argument is named `name`, since `label` already names the group `read.labels`. Every interface `@3` includes `list_separator` and `range_separator` implicitly, with these defaults, and a template must not declare them. Their values sit in the entry of the contract, beside the other slots, and a new reserved slot requires a new version of the contract.

   The contract also adds the filter `lead_in(terminator, qualifier=none)`. The filter makes its input the label of a lead-in with the given terminator, and the terminator may be a wording value. A qualifier prints between parentheses after the label, as a qualifier read from a Markdown source does, so that the writers print a record lead-in and a Markdown lead-in in one style. The lead-in opens its paragraph independently of `read.paragraphs`, as stated in the [decision on lead-ins](0005-lead-ins-of-paragraphs.md). The run stops when a label ends with its terminator or with another mark of `.:;?!`, since the mark of the label and the terminator would then print side by side, as in `Scope:.`.

   Step W3 also fixes these rules:
   - `join_list`, `collapse_ranges` and `bullet_list` take a list, a tuple or the output of a filter such as `map`. A string or a mapping stops the run, since the filter would read its characters or its keys. A set stops the run, since its order is arbitrary;
   - each item of `join_list` and each name read by `collapse_ranges` is a string or a number, read as Markdown. A boolean, `none` or a composite value stops the run;
   - an integer item of `collapse_ranges` takes none of the arguments `group`, `ordinal` and `name`, and a mapping item requires `ordinal` and `name`. The run stops on a list of both kinds;
   - each ordinal is an integer, `minimum` is an integer from 2, and a boolean counts as no integer;
   - the label of `lead_in` is Markdown on one line, and an empty label or a label that ends with whitespace stops the run;
   - the terminator is a string on one line. An empty terminator means that the label writes none, so the writer prints `default_terminator`, as for a Markdown label without a mark. The rule of W2 on an empty value governs text that the template prints, whereas the terminator is a field of the node;
   - the qualifier is a nonempty string on one line;
   - a record lead-in opens a paragraph at the top level, in a list item, in a quotation or in a callout, as a Markdown lead-in does. A lead-in at any other place stops the run, and so does a label whose emphasis or link extends past its end;
   - the text after a record lead-in loses its leading spaces, as after a Markdown lead-in;
   - the writers write the terminator and the qualifier as literal text;
   - an error found once the Markdown reader has read the rendered record names the part source and the template;
   - under `@1` and `@2`, the run stops when a template applies one of the three filters, as it stops on a read of `wording`.

   The converter ships no words per language, such as "see" or "and", since the choice of generic words would bind the converter to the domains of its producers. A slot takes no plural or agreement form.

---

## Implications

**Dependency graph.** The graph stays acyclic:

- `readers.records` depends on `model` and on Jinja2, and the converter passes its Markdown to `readers.markdown`;
- `spec` depends on `readers.records` beside the Markdown reader;
- the converter depends on no schema of a record;
- the default templates of a producer depend on a version of the template contract, and their tests depend on the converter; the other code of the producer depends on no code of the converter;
- `spec` passes the key `language` to `readers.records`;
- at step W2, `readers.records` splits into three units: the first reads the headers and the imported files of a template, the second binds the wording values, and the third renders the record. These units depend on Jinja2, PyYAML and the module `warnings` of the standard library.
- at step W3, `readers.records` depends on `utils.sequences`. That unit joins and collapses sequences of texts, and it depends on no other unit.
- at step W5, the tests of the guide read its fenced blocks through Merismos, a dependency of the Markdown reader. The tests run each example through the public functions and the command line, and no module of the package reads the guide.

**Third input of the converter.** The [shared document model](0001-shared-document-model.md) accepts two inputs, Markdown and the model, from a producer that selects, groups and numbers the parts of a document. A YAML record with its template forms a third input. For that input, the producer computes the derived values, and the template arranges the parts of the document. The model needs no package of its own, since every producer hands over Markdown or YAML.

**Limitation.** A template can filter and compute. Therefore, the rule that a producer computes its derived values binds the authors of templates. No check of the converter detects a template that computes a derived value again.

**Limits of the fixed text.** Five limits remain under the contract `@3`:

- until step W6, the Markdown writer keeps its straight quotes fixed, so the punctuation of a quotation has two owners;
- no contract lists the Jinja built-in filters used by templates, such as `upper`, `trim`, `unique` and `indent`;
- a template may still select a word by the value of a field, such as a role, through an `if` of its own instead of a table slot;
- a layout defined by the guide of a producer binds the template of that producer, and the contract leaves that binding to the producer;
- `join_list` prints `list_separator` between every two items. Therefore, a final word, as in "a, b and c", needs a loop of the template, and a reserved slot for that word requires a new version of the contract.

**Migration.** Step S8 adds `readers.records`, and depends on S3 and S4. The gate of S8 requires two public fixtures, a record without derived values and a resolved record, each with its template. Each fixture must convert to LaTeX and to Markdown. A default template must load from a package, and a template of the consumer must replace it. Each fixture is written for the tests, and holds no record of an existing tool or project.

The contract `@3` needs six steps, W1 to W6, of which W4 is merged into W2. Their letter separates them from the steps of the [migration](0001-shared-document-model.md#^migration). In step W1, every exception raised by the render of a template becomes an error that names the record and the template. Each later step has a gate that rejects its known-bad inputs before any write:

- W2 reads the contract `@3` and keeps `@1` and `@2`. W2 also publishes a function that returns the contract, the parameters and the wording slots of a template and of its imported, included and extended files. A producer can compare its guide with the declared slots through that function, and needs no parser of its own. The command `metaplasmos template-declarations` prints the declarations returned by the function. The gate of W2 covers each check of answer 9, with a fixture of a glossary whose French values come from a file of a package.
- W3 adds the filters `join_list`, `collapse_ranges` and `lead_in`. Its gate requires that an ordinal that is not an integer stop the run, that two consecutive items stay uncollapsed under `minimum=3`, and that `range_separator: "-"` print `1-4`. The gate also requires that a label ending with its terminator and a `lead_in` that does not open a paragraph stop the run. A terminator `" :"` given by a wording value must print `\textbf{Méthode :}`, and a qualified record lead-in must print through `qualified_lead_in_template`.
- W4 is merged into W2, whose gate covers the contracts of the loaded files, since the pass that combines the slots of these files also reads their contracts.
- W5 makes the examples of the guide run as tests, and publishes a revision. Steps W2 and W3 document their own parts of the guide. At this step, the guide comprises every file of `docs/guide/` and the file `README.md`. Step W5 fixes these rules:
  - each example gives a role to each of its fenced blocks, such as a template, a Markdown input or an output, and the test suite compares each output exactly;
  - an expected warning or error has a role of its own, and any other warning or error of an example fails its test;
  - a command of Metaplasmos runs in a temporary folder, whereas a command of the environment, such as `conda`, `pip` or `git`, is exempt;
  - every other fenced block belongs to an example or states why it is exempt;
  - the gate requires that a wrong output and a missing expected warning fail. The gate also requires that a block outside any example, a block of an example without a role and an unknown role fail, for a fence of any language or indentation;
  - the revision is the next minor version, released by the workflow of the repository. Before the release, the changelog regains its section of 0.2.0, and the release also stamps the version in `CITATION.cff`.
- W6 gives the Markdown writer a template for its quotes, with the current text as default, so that the current outputs stay unchanged. The lead-ins of the Markdown writer copy their terminator, since the [decision on lead-ins](0005-lead-ins-of-paragraphs.md) replaces the lead-in template of this step.

---

## See Also

### Related Decisions

- [Shared document model](0001-shared-document-model.md): relates by gaining a third input, and by the answer to its open question on a package of the model.
- [Lead-ins of paragraphs](0005-lead-ins-of-paragraphs.md): relates by the filter `lead_in` of the contract `@3`, and by the lead-in template removed from step W6.
