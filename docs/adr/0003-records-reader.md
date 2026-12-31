# ADR 0003: Reader of YAML records

**Status**: Accepted, 2026-12-29; amended 2026-12-30 (the work of each reader in answer 1); amended 2026-12-31 (template parameters in answers 6 and 8)

---

## Problem Statement

Several tools keep their records in YAML and publish some of these records as documents, such as a note in Markdown or a report in LaTeX. In this record, a *producer* is a tool that owns records and their schema, and a *consumer* is a project that runs the converter and writes its specification file. The [shared document model](0001-shared-document-model.md) accepts Markdown or the model from a producer. Therefore, each producer of records writes its own code that turns fields into headings, lists and paragraphs. Some documents also need *derived values*: values that a producer computes from several records or from a rule of its own, and that no record stores. For instance, a count of the open items across several records exists only in the code of the producer.

**Questions to be addressed**:

1. Which unit turns a YAML record into the document model?
2. Which values does a producer compute before the converter reads its record?
3. In which form does a consumer state how a record becomes text?
4. Where do the defaults of a producer live?
5. Which contract binds a template, and how does a specification name the template of a record?

---

## Decision Drivers

- **Agnosticism**: no code of the converter depends on the schema of a record, as the [shared document model](0001-shared-document-model.md) requires.
- **Single derivation**: each derived value has one implementation, in the code of the producer that owns the source records.
- **Configurability**: each consumer chooses how each type of record becomes text.
- **Reuse**: one mechanism serves every producer of records, and that mechanism reuses existing components where they exist.
- **Producer independence**: a producer depends on no part of the converter.
- **Output coverage**: every writer of the model receives the result, so a record reaches LaTeX and Markdown alike.
- **Dependency cost**: each new dependency installs and pins with the Python environment of the package.

---

## Considered Options

The options for the converting unit answer questions 1 and 2. The options for the conversion rules and for the defaults answer questions 3 and 4.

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

---

## Conclusions

### Decision

**Chosen options**: resolved record, then reader; templates to Markdown; producer defaults.

**Justification**: the resolved record keeps each derived value in the code of its producer, so no code outside the producer computes it. One reader of the converter serves every producer, and templates reuse a standard engine and the Markdown reader. Default templates let a producer state its usual headings and lists once, and each consumer may still replace them. The dependency of these defaults on the template contract is the cost accepted for that reuse.

**Discarded options**:

- **Producer writes Markdown**: implements the conversion into Markdown once per producer, and fixes the headings and lists in code.
- **Reader of raw records**: repeats each derived value in every conversion rule that needs it.
- **Declarative mapping**: admits no conditions or loops, and adds a file format of its own.
- **Consumer only**: makes the consumers of a producer write the same templates again.

### Final Answers

1. **Unit.** Two readers turn a YAML record into the model. The reader of records, `readers.records`, renders the record into Markdown through its template. The Markdown reader builds the model from that Markdown. Then the reader of records restores each value passed through `escape_markdown` as literal text of the model.
2. **Values computed first.** A producer computes every derived value, and writes it into a resolved record. A record without derived values is read as stored.
3. **Form.** A template renders the record into Markdown with Jinja, and the Markdown reader reads the result. The converter may add filters and variables of its own to the context of a template. These filters and variables form the template contract of the converter.
4. **Defaults.** A producer may ship default templates for its types of record. In its specification file, a consumer names the template of each type of record: a default of the producer, or a template of its own.
5. **Template contract.** The converter publishes the filters and variables of the template contract, and gives the contract a version of its own. The contract names no producer. A producer that ships default templates declares the converter as a dependency of those templates alone, and tests them with the converter. Under these conditions, the producer writes in a published contract of a declared dependency, and its other code depends on no code of the converter.
6. **Specification.** The reader `readers.records` reads each chapter whose `file` ends in `.yml` or `.yaml`. The group `read.records.templates` maps the contract that a record names in `_schema` to its template. The `read` block of a chapter overrides an entry of that map, as it overrides every group of `read`. A record without `_schema`, or of a contract absent from the map, stops the conversion with an error. A template is either a path relative to the folder of the specification, or a file of an installed package, written `{package: <name>, path: <file>}`. A lower entry of `templates` replaces the inherited entry whole, so that a path of the consumer never resolves in the package of an inherited entry. The group `read.records.parameters` maps the same contract to the values of the parameters of its template. These values merge name by name from the specification to the document to the part, and an entry `null` clears the values that a contract inherits.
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

---

## Implications

**Dependency graph.** The graph stays acyclic:

- `readers.records` depends on `model` and on Jinja2, and the converter passes its Markdown to `readers.markdown`;
- `spec` depends on `readers.records` beside the Markdown reader;
- the converter depends on no schema of a record;
- the default templates of a producer depend on a version of the template contract, and their tests depend on the converter; the other code of the producer depends on no code of the converter.

**Third input of the converter.** The [shared document model](0001-shared-document-model.md) accepts two inputs, Markdown and the model, from a producer that selects, groups and numbers the parts of a document. A YAML record with its template forms a third input. For that input, the producer computes the derived values, and the template arranges the parts of the document. The model needs no package of its own, since every producer hands over Markdown or YAML.

**Limitation.** A template can filter and compute. Therefore, the rule that a producer computes its derived values binds the authors of templates. No check of the converter detects a template that computes a derived value again.

**Migration.** Step S8 adds `readers.records`, and depends on S3 and S4. The gate of S8 requires two public fixtures, a record without derived values and a resolved record, each with its template. Each fixture must convert to LaTeX and to Markdown. A default template must load from a package, and a template of the consumer must replace it. Each fixture is written for the tests, and holds no record of an existing tool or project.

---

## See Also

### Related Decisions

- [Shared document model](0001-shared-document-model.md): relates by gaining a third input, and by the answer to its open question on a package of the model.
