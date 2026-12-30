# ADR 0004: Composition of documents

**Status**: Accepted, 2026-12-30; amended 2026-12-30 (paths that no embed reaches)

---

## Problem Statement

A spec converts each of its sources into one LaTeX file, and its assembly inputs these files into one main file. Three limits follow from the current format:

- the spec holds one assembly group, so it assembles one document;
- a spec build writes LaTeX only, since the build keeps the LaTeX output of each source. Markdown output exists for one source at a time, through `convert-file --to markdown` or the functions `convert_string` and `convert_file`;
- an entry of the spec converts its whole source, so no entry selects one heading and its subtree.

A producer may ship one report as several documents, and each document may combine Markdown written by hand with YAML records read through templates. Such a producer needs several documents in one spec, Markdown output of the same content, and parts of files. In this record, a *document* is one deliverable assembled from parts, and a *part* is one source, whole or selected, converted into one output file.

**Questions to be addressed**:

1. How does a spec declare several documents?
2. How does a spec write Markdown, and how is a Markdown document assembled?
3. How does a part select a heading and its subtree?
4. Where do the paths of the outputs and the forms of each writer live?
5. How do the existing specs migrate?

---

## Decision Drivers

- **Decoupling**: each coupling of the format disappears or receives a declared interface, as the [shared document model](0001-shared-document-model.md) requires. The couplings are the spec bound to one document, the spec pipeline bound to the LaTeX writer, the assembly bound to `\input`, and a part bound to a whole file.
- **Agnosticism**: no key, name or default of the format belongs to a producer, and the converter holds no schema of a record.
- **Output coverage**: every writer of the model receives the documents of a spec, as the [reader of YAML records](0003-records-reader.md) requires for a record.
- **Configurability**: the author of a spec chooses the documents, their parts, their formats and the part of each source.
- **Single source**: each setting and each path is written once, and the settings that several documents share are written once.
- **Agreement with Obsidian**: a heading path and an embed name the same target as in Obsidian, the dialect of the reader.
- **Robustness**: a missing or ambiguous selection, a collision of outputs and an overwrite of an input stop the build before any file is written.
- **Testability**: public fixtures test each mechanism in process.
- **Dependency cost**: no new dependency.
- **Migration cost**: each step keeps the output of the maintained specs, or lists each change for the maintainers to approve.

---

## Considered Options

For the documents of a spec:

1. **One spec per document**: the current format; a report of two documents takes two specs.
2. **List of documents**: a spec lists its documents, each with its own parts, metadata and assembly, and the settings of the spec are shared.
3. **Parts name their documents**: each part names the main files that it joins.
4. **Inherited settings**: a spec inherits the settings of a shared file, and each document keeps its own spec.
5. **Several specs per run**: one run converts several specs and checks their outputs together.

For Markdown output:

1. **Single files only**: the current state; `convert-file` writes one Markdown file at a time.
2. **Writer per document, parts only**: a document chooses its writers, and the Markdown writer writes one file per part without a main file.
3. **One file by inclusion**: the models of the parts are joined and written once.
4. **Main note of embeds**: a main note embeds each part file, as Obsidian assembles a note.

For the selection of a part:

1. **Split files**: the author splits each source into one file per selectable part.
2. **Selector key**: a key of the part names a heading, and the reading of the part keeps that heading and its subtree.
3. **Fragment in the path**: the path of the source carries the heading, as in `note.md#Heading`.
4. **Block anchors**: the reader recognizes `^id`, and a selector names a block by it.
5. **Resolved embeds**: a transform replaces each embed of a source by the part that it names.
6. **Transforms per part**: each part names transforms of the registry.

---

## Analysis of Options

Scores run from `--` (worst) through `0` (neutral) to `++` (best). The drivers that score every option alike are left out of each table.

### Documents of a spec

| Driver | 1 One spec per document | 2 List of documents | 3 Parts name documents | 4 Inherited settings | 5 Several specs per run |
| --- | --- | --- | --- | --- | --- |
| Decoupling | `--` (a spec stays one document) | `++` | `+` (metadata stays at the spec) | `0` (repeated settings only) | `-` |
| Single source | `--` (settings repeated per spec) | `++` | `+` | `+` | `--` |
| Robustness | `-` (no check across documents) | `+` (one check per spec) | `+` | `-` | `+` |
| Configurability | `0` | `+` (overrides per document) | `0` | `+` | `0` |
| Migration cost | `++` | `-` (every spec migrates) | `+` | `++` | `++` |

Option 4 wins only when separate runs build the documents of a report.

### Markdown output

| Driver | 1 Single files only | 2 Parts only | 3 One file by inclusion | 4 Main note of embeds |
| --- | --- | --- | --- | --- |
| Decoupling | `--` | `+` (assembly stays bound to `\input`) | `++` | `+` (each writer owns its assembly) |
| Output coverage | `-` | `+` | `++` | `+` |
| Agreement with Obsidian | `0` | `0` | `0` | `+` (Obsidian renders the main note) |
| Robustness | `0` | `+` | `-` (footnote keys, identifiers and front matter collide across parts) | `+` (each part stays a file) |
| Migration cost | `++` | `++` | `+` | `+` |

Option 3 wins when the Markdown deliverable must be one text. Option 4 wins when its readers open the document as linked notes.

### Selection of a part

| Driver | 1 Split files | 2 Selector key | 3 Fragment in the path | 4 Block anchors | 5 Resolved embeds | 6 Transforms per part |
| --- | --- | --- | --- | --- | --- | --- |
| Decoupling | `-` (the output dictates the files) | `+` | `+` | `+` | `++` | `0` |
| Agreement with Obsidian | `0` | `+` (headings as Obsidian names them) | `++` | `+` | `++` | `0` |
| Robustness | `0` | `+` (error on a missing or repeated heading; a heading text that contains `#` cannot be named) | `-` (`#` is valid in a file name) | `0` | `-` (cycles, and the command line has no root) | `-` |
| Dependency cost | `0` | `0` | `0` | `-` (a reader change, possibly a new Merismos contract) | `0` | `0` |
| Migration cost | `++` | `++` | `+` | `-` (the reading of `^id` changes) | `-` (existing embeds change meaning) | `+` |

Option 5 is the strongest alternative to the whole decision, since main notes with embeds would also declare documents and parts. Resolved embeds win when authors compose and preview each document in Obsidian. Resolved embeds need a root for the targets of embeds, rules for cycles, and a template for the LaTeX document.

---

## Conclusions

### Decision

**Chosen options**:

- for the documents, option 2, the list of documents;
- for Markdown output, option 4, the main note of embeds, with a writer per document;
- for the selection, option 2, the selector key.

**Justification**: the list of documents removes the bond between a spec and one document, and keeps the shared settings in one place. The writer per document lets every writer receive the documents. The main note keeps each part a file, so no two parts collide, and Obsidian renders the document. The selector key adds one optional key, with an error for each ambiguous selection, and keeps the reading of every source without `select` unchanged.

**Discarded options**:

- **One spec per document** and **several specs per run**: repeat the shared settings in each spec.
- **Parts name their documents**: spread the definition of a document over its parts.
- **Inherited settings**: remove the repeated settings, but keep one document per spec.
- **Single files only** and **parts only**: write no main file, so a Markdown document has no entry note.
- **One file by inclusion**: needs a renumbering of footnotes and identifiers across parts.
- **Split files**: lets the outputs dictate the files of the author.
- **Fragment in the path**: changes the meaning of a path that contains `#`.
- **Block anchors**: wait for the decision of Merismos on a span kind for block identifiers.
- **Resolved embeds**: deferred; needs a root and rules for cycles.
- **Transforms per part**: leaves the selection to code of the author.

### Final Answers

1. **Documents.** A spec holds `output_dir`, `read`, `write` and `documents`. Each document holds the keys below, and every key except `parts` is optional:
   - `output_dir`, by default the `output_dir` of the spec;
   - `format`, one writer or a list among `latex` and `markdown`, by default `latex`;
   - `title`, `author` and `date`, which describe the document;
   - `main_output`, the path of the main file;
   - `read` and `write`, which override the blocks of the spec key by key;
   - `parts`, the list of its parts.

   The `read` and `write` of a part override those of its document in turn. A source may appear in several documents. One check covers the outputs of every document: two outputs at one path, or an output at an input, stop the build before any file is written.
2. **Markdown.** A document writes each part with each writer of its `format`. A writer assembles a main file when its group `assembly` sets a `template`. The Markdown writer fills `{{content}}` with one embed per part, in the order of the parts, separated by a blank line. Each embed is a Markdown link `![](PATH.md)`. PATH is the output path of the part relative to the main note. In PATH, a space is written `%20`. Obsidian reads the characters `#`, `^`, `[`, `]` and `|` in a link as its own syntax, and decodes no escape of them. When the Markdown writer assembles, a part whose PATH holds any of these characters stops the build. The placeholders `{{title}}`, `{{author}}`, `{{date}}` and those of `template_vars` serve both writers. The LaTeX writer wraps `{{title}}`, `{{author}}` and `{{date}}` in braces, and the Markdown writer writes their plain text.
3. **Selection.** A part takes `select: {heading: <path>, level: <level>}`.
   - `heading` is a path of heading texts joined by `#`, as Obsidian names a nested heading in a link. A path of one text names one heading. Each text after the first names a heading below the previous one at any depth, so a path may skip levels.
   - The part runs from that heading to the next heading whose level number is less than or equal to its own.
   - No match, or more than one, stops the build with an error.
   - `level` is the level that the selected heading takes, `1` by default, or `source` to keep its level. Every heading of the subtree shifts by the same number of levels.
   - The selection runs in the reading of the part, after parsing and before the setting `read.headings.drop_first_heading` applies. Therefore, when a part sets `drop_first_heading`, the LaTeX output leaves out the selected heading. The Markdown writer writes a dropped heading back, as it does for a whole source today.
   - The selected heading is the first heading of the part, so the title file of the part holds that heading.
   - A record is selected after its template renders it.
4. **Paths and forms.** The path of each output is written once and without a suffix, and each writer adds its own suffix, `.tex` or `.md`. These paths are the `output` and `title_output` of a part, and the `main_output` of a document. The form of each file belongs to its writer, under `write.<writer>`:
   - `write.<writer>.title_file.template` writes the first heading of a part, rendered by that writer, into the file that the `title_output` of the part names;
   - `write.latex.assembly` holds `template`, `template_vars`, `bibliography` and the three font keys;
   - `write.markdown.assembly` holds `template` and `template_vars`.

   A form set in the `write` block of the spec serves every document and every part. A writer writes the title file of a part only when its title template is set. A writer outside the `format` of a document ignores its forms.
5. **Migration.** The list of a document is named `parts`, so the key `chapters` and the class `Chapter` are renamed. The script `scripts/migrate_spec.py` rewrites the older block `conversion` today. The same script gains a rewrite of a spec of the current format into a spec with one document:
   - the entries of `chapters` become the `parts` of the document;
   - `title`, `author`, `date` and `write.latex.assembly.main_output` move into the document;
   - the key `title` of an entry becomes the path `title_output` and the template `write.latex.title_file.template` of its part;
   - the script removes a final `.tex` from each output path and keeps any other suffix;
   - `output_dir`, `read` and `write` stay at the spec, and `file`, `read` and `write` stay in each part;
   - the other keys of `write.latex.assembly` stay in place.

   Each writer appends its suffix to every output path, so a path stripped of `.tex` names the same file as before. A part without `output` writes to the path of its source without its suffix, inside the `output_dir` of its document, and an absolute source keeps only its file name. A document without `main_output` writes its main file to `main` when its assembly sets a template. An output path that keeps another suffix gains `.tex` after it, so the gate of the migration lists that change.

   No alias keeps the current format, as the amendment of steps S2 and S6 of the [shared document model](0001-shared-document-model.md) decides for every consumer that its owner maintains. Each maintained spec migrates with the raise of its consumer's pin.

```yaml
output_dir: ./out
read:
  records:
    templates:
      example:item@1: templates/item.md.j2
write:
  latex:
    title_file:
      template: "\\title{{{title}}}\n"
documents:
  - output_dir: ./out/report
    format: [latex, markdown]
    title: Annual report
    main_output: report
    write:
      latex:
        assembly:
          template: ./templates/report.tex
      markdown:
        assembly:
          template: ./templates/report.md
    parts:
      - file: notes/source.md
        select:
          heading: "Methods#Estimation"
        output: estimation
        title_output: estimation-title
      - file: records/item.yml
        output: item
  - output_dir: ./out/appendix
    main_output: appendix
    write:
      latex:
        assembly:
          template: ./templates/appendix.tex
    parts:
      - file: notes/appendix.md
```

---

## Implications

**Dependency graph.** The graph stays acyclic:

- `spec` reads the documents and parts, and calls the engine with the readers, the selection and the writers of each document;
- the selection is a function from model to model, so it belongs to `transforms` and depends on `model` alone;
- the engine receives the selection of each part from `spec`, and runs it after the reader parses the part and before the first heading is dropped and the title is taken;
- the parser drops the first heading and takes the title from the first heading of the whole source today, so the parser splits its reading in two steps, and the selection runs after the body is read and before the first heading is taken;
- `writers.latex` assembles with `\input` and takes over this assembly from `pipeline.assembly`, and `writers.markdown` assembles with embeds;
- both writers fill their main template through the `{{key}}` renderer of `pipeline.templates`, a helper of the writers that depends on no other unit;
- the title templates keep the placeholder `{title}` of Python string formatting;
- no unit gains a dependency outside the package.

**Public names.** Step S10 renames the public names that carry a chapter, a Markdown source or the LaTeX suffix:

- the field `SpecParams.chapters`;
- the class `Chapter` and its fields `md_path` and `tex_output`;
- the field `SpecResult.chapter_outputs`;
- the field `AssemblyPlan.chapter_outputs`.

The fields `title`, `author`, `date` and `main_output` of `SpecParams` move into each document, and `SpecResult` returns the outputs of each document. The class `TitleOutput` keeps the path of the title file, and its template moves into the group `write.<writer>.title_file`. Step S11 adds the outputs of each writer.

**Amendment of the shared document model.** Template assembly no longer belongs to `writers.latex` alone, since the Markdown writer assembles too. Each writer owns its form of assembly, and `spec` handles documents, parts, paths and outputs.

**Migration.** The steps extend the [migration](0001-shared-document-model.md#^migration) of the shared document model:

| Step | Depends on | State after the step | Gate |
| --- | --- | --- | --- |
| S9 selection of a part | none | the key `select`, applied in the reading stage before the first heading is dropped | public fixtures select a heading and its subtree, and fail on a missing or repeated heading; the maintained specs keep their output |
| S10 list of documents | none | the key `documents`, the rename to `parts`, the paths without suffix, the key `title_output`, the group `write.latex.title_file`, the public result by document, the migration script | the migrated maintained specs give zero differing lines, or list each changed path for the maintainers to approve |
| S11 writer per document | S10 | the key `format`, and the group `write.markdown.title_file` | one public fixture writes LaTeX and Markdown from one spec; the maintained specs keep their output |
| S12 Markdown assembly | S11 | the group `write.markdown.assembly` | the main note embeds each part by a relative Markdown link, and Obsidian renders the embeds |

**Limitations.**

- No reference crosses from one document to another.
- An embed inside a source stays a link in the output, since resolved embeds are deferred.
- A heading path cannot name a heading whose text contains `#`.
- The check of the gates of S9 and S12 in Obsidian confirms two claims. An embed written as a Markdown link with a relative path renders, `../` included, and a heading path that skips levels resolves. The same check refutes the escape `%23`, and the amendment of answer 2 stops the build in its place.
- A throwaway note in the ignored output folder of the fixture confirms that Obsidian decodes `%20` in an embed. The note stays out of the fixture, whose tracked file names hold no space. That `^`, `[`, `]` and `|` break a link as `#` does is stated from the warning of Obsidian, from memory.

---

## See Also

### Related Decisions

- [Shared document model](0001-shared-document-model.md): relates by the amendment of its assembly and of its unit `spec`, and by the steps S9 to S12.
- [Reader of YAML records](0003-records-reader.md): relates by its driver of output coverage: this record extends that driver from a record to a spec.
