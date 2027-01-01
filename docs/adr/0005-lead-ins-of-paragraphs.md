# ADR 0005: Lead-ins of paragraphs

**Status**: Accepted, 2027-01-01; amended 2027-01-01 (the qualifier of a record lead-in in answers 1 and 3, the warning in answer 4, the dependency of the check, the guide and the limitations)

---

## Problem Statement

A *lead-in* is a label that opens a paragraph, such as "Method." in `**Method.** We measure.`. When `read.paragraphs.lead_ins` is on, the Markdown reader reads strong emphasis at the start of a paragraph as a lead-in. The templates of `write.latex.paragraphs` print each lead-in. A template may print the lead-in through a LaTeX macro of the consumer, a *house macro* in this record. The *terminator* of a lead-in is the mark that ends its label, such as `.` or `:`.

Before this decision, the terminator had no owner. The reader removed a final period and kept any other mark in the label. Both writers added a period. Under `lead_ins`, three defects followed:

- `**Scope:** Two sites.` printed `\textbf{Scope:.}`, and `**Scope**: Two sites.` printed `\textbf{Scope.} :`;
- `**Do not** heat the sample.` became a lead-in and printed `\textbf{Do not.} heat`;
- the Markdown writer added or moved a period, so a Markdown source written again as Markdown changed its text.

A lead-in reaches the model by two routes. In a Markdown source, the Markdown reader recognizes the emphasis and the marks of the author, and builds a node `LeadIn`. For a YAML record, a template formats each field into Markdown, and the Markdown reader reads that Markdown. On the second route, the template prints `**Label.**`, and the Markdown reader recognizes it only under the settings of the consumer. The template does not control these settings. Moreover, the [reader of YAML records](0003-records-reader.md) passes each value as a marker, so the Markdown reader sees no mark inside a value.

**Questions to be addressed**:

1. Which unit decides that a text is a lead-in, for a Markdown source and for a record?
2. Which unit owns the terminator as written?
3. Which unit owns the font and the printed terminator?
4. How does a consumer learn that a lead-in template is set wrong?

---

## Decision Drivers

- **Modularity**: each property of a lead-in has one owning unit.
- **Separation of concerns**: recognizing, declaring and printing a lead-in belong to three units; the Markdown writer writes the terminator as read, and the LaTeX writer translates it.
- **Flexibility**: a label may end with a period, a colon or no mark, before or after the emphasis, or after a qualifier.
- **Configurability**: a consumer sets the recognized marks and the output of each writer in declarative settings.
- **Extensibility**: a new terminator, a new writer or a new language needs settings or one visitor, not a change of the reader.
- **Clarity**: a consumer can name the setting that printed each character of a lead-in.
- **User-friendliness**: the common forms need no template, and each error names its key and its field.
- **Robustness**: no strong emphasis becomes a lead-in by accident, a form outside the settings prints as written, and a template with an unknown field stops before any write.
- **Testability**: the reader, each writer and the filter of templates can each be tested alone.
- **Output preservation**: the output of the consumers stays unchanged, as the [migration principle](0001-shared-document-model.md#^migration) requires.
- **Contract `@3`**: a terminator can come from a wording value of the [contract `@3`](0003-records-reader.md), since a language may print a colon after a space.

---

## Considered Options

1. **Current reading**: the reader removes a final period, and each writer adds a period.
2. **Writer template with a fixed period**: the Markdown writer receives a lead-in template, with the current period as default.
3. **End punctuation of the writer**: the reader keeps any mark other than the period in the label. A writer adds its period only when the label ends with no mark of a configured set.
4. **Mark owned by the writer**: the reader removes every recognized mark, and each writer prints a fixed mark of its own.
5. **Presentation per source**: the writer settings hold one presentation for a lead-in from a record and another for a lead-in from a Markdown source.
6. **Kept terminator**: the node keeps the terminator as written, and the reader recognizes only listed terminators. The LaTeX templates receive the terminator as a field, and the Markdown writer copies it.
7. **Kept terminator with kinds**: option 6, with named kinds of lead-in that the reader maps from the font and the terminator, and one template per kind.
8. **Kept terminator, declared lead-ins and templates per terminator**: option 6, with a filter of the contract `@3` that declares a lead-in from a record, and an optional template per terminator.

---

## Analysis of Options

| Option | Modularity | Separation of concerns | Flexibility | Configurability | Extensibility | Clarity | User-friendliness | Robustness | Testability | Output preservation | Contract `@3` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1. Current reading | LOW | LOW | LOW | MEDIUM | LOW | LOW | MEDIUM | LOW | MEDIUM | HIGH | LOW |
| 2. Writer template with a fixed period | LOW | LOW | LOW | MEDIUM | LOW | MEDIUM | MEDIUM | LOW | MEDIUM | HIGH | LOW |
| 3. End punctuation of the writer | MEDIUM | MEDIUM | MEDIUM | MEDIUM | LOW | MEDIUM | HIGH | MEDIUM | MEDIUM | HIGH | LOW |
| 4. Mark owned by the writer | MEDIUM | HIGH | LOW | MEDIUM | MEDIUM | MEDIUM | MEDIUM | MEDIUM | HIGH | MEDIUM | LOW |
| 5. Presentation per source | LOW | MEDIUM | MEDIUM | HIGH | LOW | LOW | LOW | MEDIUM | MEDIUM | HIGH | MEDIUM |
| 6. Kept terminator | MEDIUM | HIGH | MEDIUM | HIGH | MEDIUM | HIGH | HIGH | HIGH | HIGH | HIGH | LOW |
| 7. Kept terminator with kinds | HIGH | HIGH | HIGH | HIGH | HIGH | MEDIUM | MEDIUM | HIGH | HIGH | HIGH | MEDIUM |
| 8. Kept terminator, declared lead-ins and templates per terminator | HIGH | HIGH | MEDIUM | HIGH | HIGH | HIGH | HIGH | HIGH | HIGH | HIGH | HIGH |

The column Output preservation rests on the three consumers that read lead-ins. Under option 8, the parity check of their outputs reports no changed line. The other options keep these outputs as well, since no label in their sources ends with a mark other than the period. Option 4 scores lower because it removes every recognized mark: a consumer whose house macro prints no mark would lose a question mark.

---

## Conclusions

### Decision

**Chosen option**: kept terminator, declared lead-ins and templates per terminator.

**Justification**: the terminator is a fact of the document, so the node carries it to every writer. A template declares the lead-in of a field. As a result, a record lead-in no longer depends on the settings of the consumer. Both routes build one node, and the writer alone prints the font and the house terminator. Therefore, the lead-ins of a document print in one style, even when the document mixes a Markdown part and a record part. A label ending with a colon can select its own template. The other lead-ins keep the house macro and its period.

**Discarded options**:

- **Current reading**: the reader removes the period, and each writer and house macro adds one, so no single unit owns the period and a colon prints as `:.`.
- **Writer template with a fixed period**: the reader removes the period and the template adds it, so the period still has no single owner.
- **End punctuation of the writer**: a house macro that prints its own mark still receives no terminator.
- **Mark owned by the writer**: a label loses the mark that its author wrote.
- **Presentation per source**: the presentation of one writer has two owners, so one document prints two styles.
- **Kept terminator**: a template still depends on the settings `read.paragraphs` of the consumer, and a consumer whose house macro prints a period cannot keep the colon of a label.
- **Kept terminator with kinds**: the kinds need a mapping of cues in `read` and a mapping of templates in `write` that must agree, although no consumer distinguishes labels by font.

### Final Answers

1. **Identification.** For a Markdown source, the Markdown reader recognizes strong emphasis that opens a paragraph under `read.paragraphs`. The Markdown reader recognizes each terminator listed in `lead_in_terminators`, by default the period, inside the emphasis, after it or after a qualifier. Three forms stay strong emphasis as written:
   - a label that ends with a mark of `.:;?!` absent from `lead_in_terminators`;
   - a label without a mark followed by text on the same line;
   - a label without a mark followed by parentheses that no qualifier pattern matches.

   For a record, a template declares a lead-in with the filter `lead_in` of the contract `@3`, independently of `read.paragraphs`, as stated in answer 9 of the [reader of YAML records](0003-records-reader.md). The filter takes the terminator and an optional qualifier. The run stops when a label given to `lead_in` ends with its terminator or with another mark of `.:;?!`. The Markdown reader still recognizes strong emphasis that a template prints in its own text.
2. **Terminator.** The node `LeadIn` carries the terminator as written, or an empty terminator when the source writes none. The Markdown writer copies the terminator. A lead-in without a terminator or a qualifier ends its line, so that the Markdown reader reads it again as a lead-in.
3. **Font and printed terminator.** The writer alone prints the font and the terminator of a lead-in. The LaTeX templates receive `{label}`, `{qualifier}` and `{terminator}`. The field `{terminator}` holds the terminator as written, or `default_terminator` when the source writes none. `terminator_templates` and `qualified_terminator_templates` map the same value, the terminator as written or `default_terminator`, to a template. Without `{terminator}`, a template imposes the mark of its own text. The LaTeX writer writes the qualifier and the terminator as literal text, since a record supplies them from its data.
4. **Errors and warnings.** The settings fail to load when a lead-in template holds a field other than `{label}`, `{terminator}` and, in a qualified template, `{qualifier}`. The error names the key and the field. When `read.paragraphs.lead_ins` is on, the check of the settings warns of these settings:
   - when qualifiers are read, one template of a pair changed while the other keeps its default, or a terminator with a template in only one of the two maps;
   - a template for a terminator outside both `lead_in_terminators` and `default_terminator`, when the settings name no template in `read.records.templates`, since the filter `lead_in` of a record may pass any terminator.

---

## Implications

**Dependency graph.** The graph stays acyclic:

- `model.LeadIn` carries the label, the qualifier and the terminator, and depends on no other unit;
- `readers.markdown` depends on `read.paragraphs` for its terminators and qualifiers, and on no writer setting;
- `readers.records` builds a declared lead-in into the model, without `read.paragraphs`;
- `writers.latex` reads the templates of `write.latex.paragraphs`, and `writers.markdown` reads only the node;
- the check of the settings compares `read.paragraphs` with `write.latex.paragraphs` for the two warnings alone, and reads whether `read.records.templates` is empty for the second warning.

**Migration.** Six steps change the reader and the writers:

- F1 checks the fields of the lead-in templates when the settings load;
- F2 keeps the terminator in the node, with `lead_in_terminators`, and leaves strong emphasis with another mark as written;
- F3 gives the LaTeX templates the field `{terminator}` and the key `default_terminator`;
- F4 makes the Markdown writer copy the terminator, in place of the lead-in template of step W6 of the [reader of YAML records](0003-records-reader.md);
- F5 reads strong emphasis without a mark as a lead-in only at the end of a line or before a qualifier;
- F6 adds the templates per terminator.

The filter `lead_in` belongs to step W3 of the reader of YAML records. Step W3 also documents the filter in the guide.

**Limitations.**

- The Markdown reader recognizes strong emphasis only, so a label in italics in a Markdown source stays emphasis and prints as written.
- The model has no kinds of lead-in, so the template of a lead-in depends on its terminator alone.
- No node represents a paragraph that opens with two labels, such as a field label followed by a title.
- The Markdown writer writes every terminator inside the emphasis, so `**Method**.` becomes `**Method.**`.
- While the settings name a record template, the check does not warn of a template for a terminator outside `lead_in_terminators`, so a mistyped key of `terminator_templates` goes unreported.
- A record lead-in whose terminator is absent from `lead_in_terminators` reads back from the Markdown output as strong emphasis.

---

## See Also

### Related Decisions

- [Shared document model](0001-shared-document-model.md): relates by adding the terminator to the node `LeadIn` of the model.
- [Reader of YAML records](0003-records-reader.md): relates by the filter `lead_in` of the contract `@3` and by replacing the lead-in template of step W6.
