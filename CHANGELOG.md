# Changelog

All notable changes to this project will be documented in this file.

The format is based on Keep a Changelog, and this project adheres to Semantic Versioning.

## [Unreleased]

The command line follows the workspace [command-line conventions](https://github.com/esther-poniatowski/keystone/blob/main/docs/internals/cli-conventions.md).

### Added
- The contract `metaplasmos:record-template@2` gives a record template the variable `parameters`, for a choice that varies by document, not by record. The template declares each parameter in a second comment, `{# parameters: ... #}`, with an optional `default` and optional `choices`, and the spec sets the values in `read.records.parameters.<contract>.<name>`. The values merge name by name from the spec to the document to the part, and `null` clears the inherited values. An undeclared value, a missing required value, a value of another kind or outside `choices`, and values for a contract without a template stop the run before any file is written. Templates under `@1` keep working, and take no value.
- The group `write.markdown.assembly` of a spec or a document writes a main Markdown note, whose `{{content}}` embeds each part with a Markdown link `![](PATH)`. PATH is relative to the note, with a space written `%20`, and a PATH that holds `#`, `^`, `[`, `]` or `|` stops the run. The note receives the title, the author and the date as plain text.
- The key `format` of a document names its writers, `latex`, `markdown` or both, and each writer writes every part. The group `write.markdown.title_file` gives the template of the Markdown title file of a part, and a writer outside the `format` ignores its forms.
- The key `select` of a part keeps one heading of its source and the subtree of that heading. Its `heading` joins heading texts with `#`, as an Obsidian link to a nested heading does, and its `level` sets the level of the heading, or `source` keeps it. A missing or repeated heading raises `SelectionError` before any file is written. `HeadingSelection` and `select_heading` carry the selection, and `MarkdownParser.read_body` and `MarkdownParser.take_first_heading` let it run before the first heading titles the document.
- A heading mapped in `headings.environments` can pass its text to its environment. The mapping form `{environment: <name>, title_template: <template>}` opens the environment followed by the template, in which `{title}` stands for the converted heading. The name form keeps opening the environment without an argument.
- `metaplasmos convert --force` and `metaplasmos convert-file --force` allow an output to overwrite an input of the conversion. Without `--force`, an output that names the Markdown source, the spec, the template or the `--config` file stops the command with status 2 and an error naming the file, before any file is written.
- Inline nodes in the document model: `Text`, `RawInline`, `Code`, `Math`, `LineBreak`, `Strong`, `Emphasis`, `MarkedSpan`, `Link`, `Citation`, `CrossReference`, `Footnote` and `WikiLink`, read by `InlineParser`. `NodeVisitor` is generic in the return type of its visit methods.
- `inline.text_escape_map` escapes the special characters of literal text; its default escapes `#`, `%` and `&`.
- The blocks `read` and `write.latex` of a spec, of a chapter and of the settings file of `convert-file -c`. `read` holds the reader settings: `parsing`, `headings.anchor_level`, `headings.drop_first_heading`, `inline.marked_spans`, `cross_references.prefixes`, `code_blocks.raw_tex_languages` and the label separators. `write.latex` holds the settings of the LaTeX writer. `ReadConfig` and `LaTeXConfig` model the two blocks, and `ConversionConfig` holds both.
- The group `write.latex.assembly` of a spec holds the keys of the main LaTeX file: `template`, `main_output`, `bibliography`, `template_vars` and the three font keys. `title`, `author` and `date` stay at the top level.
- The Markdown reader takes the front matter, headings, code blocks, code spans, formulas, quotations, links and wikilinks from the regions of Merismos, under the contract `merismos:span-kinds@1`, and agrees with Obsidian on its 55 conformance cases. The dependency `merismos>=0.2,<1` installs from its repository.
- `BlockQuote` and the group `write.latex.quotations` for the quotations that are not callouts; `Document.front_matter`; `Math.display`; the `embed` flag of `Link` and `WikiLink`; `Text.literal` for escaped characters.
- `MarkdownWriter` writes the document model as Obsidian Markdown. The reader reads the written Markdown back into the same regions, and each link keeps its syntax. `convert_string`, `convert_file` and `metaplasmos convert-file --to markdown` produce it, under the block `write.markdown`. `Footnote.key` and `Document.dropped_heading` let the writer write footnote definitions and a dropped first heading back.
- Three conventions read into typed nodes, each off by default: the lead-in of a paragraph (`read.paragraphs`, written with `write.latex.paragraphs`), straight double quotes (`read.inline.straight_quotes`, written with `write.latex.inline.quotation_template`), and citation keys without `@` (`read.citations.bare_key_pattern`). They replace the regular-expression substitutions that write these conventions, with the same output.
- A lead-in keeps its terminator as written, in `LeadIn.terminator`. `read.paragraphs.lead_in_terminators` lists the marks that end a label, by default the period. The LaTeX templates of `write.latex.paragraphs` receive the field `{terminator}`, with `default_terminator` for a label written without one, and `terminator_templates` and `qualified_terminator_templates` give a template per terminator. The Markdown writer writes the terminator as read. Strong emphasis that ends with another mark of `.:;?!`, such as `**Scope:**`, or that has no mark and text after it on the same line, such as `**Do not** heat`, stays strong emphasis. It printed with an added period, such as `\textbf{Scope:.}`. Two settings that leave a lead-in template unused, or that print lead-ins in two styles, raise a warning.
- The script `scripts/migrate_spec.py` rewrites a spec of the former format into the blocks `read` and `write`, with the same output.
- Tests of output parity: one fixture per settings group, and the script `scripts/parity.py`. The script compares the output for real specifications with the output of a pinned commit.
- The reader of YAML records reads a chapter or a `convert-file` input ending in `.yml` or `.yaml`. The record template named for its `_schema` in `read.records.templates` renders the record into Markdown. A record template is a Jinja file, named by a path or inside an installed package. The record template reads each field as `record.<name>`, also a field named `items` or `keys`. The record template follows the contract `metaplasmos:record-template@1`, with the variable `record` and the filters `escape_markdown`, `heading`, `shift_headings` and `bullet_list`. The dependency `jinja2>=3.1` installs with the package.

### Changed
- Every template of `write.latex` is checked when the settings load. The settings fail to load when a template holds a field outside the fields of its writer or is not a valid format string, and the error names the key and the field. Before, such a template raised a bare `KeyError` at the first node of its kind. `inline.inline_math_template` receives the formula as both `{content}` and `{text}`, as `inline.marked_spans` does.
- A spec lists its `documents`, and each document lists its `parts`, so one spec builds several documents and shares its settings across them. A document holds its `output_dir`, `title`, `author`, `date`, `main_output`, `read`, `write` and `parts`, and a part holds `file`, `output`, `title_output`, `select`, `read` and `write`. The blocks of a document override those of the spec, and those of a part override those of its document. One check covers the outputs of every document before any file is written. No alias keeps the list `chapters`: `scripts/migrate_spec.py` rewrites a spec of a former format into one document with the same files.
- Output paths are written without a suffix, and the LaTeX writer appends `.tex`. A path that ends in `.tex` or `.md` stops the run with an error.
- The template of a title file moves into the group `write.latex.title_file` of the spec, a document or a part, and the part names the path of the file in `title_output`. The key `main_output` moves from the group `write.latex.assembly` into the document, and a document may set the group `write.latex.assembly`. A `title_output` or a `main_output` without its template stops the run with an error.
- The assembly of each writer moves into its module: `metaplasmos.conversion.latex_assembly`, with `LaTeXAssembly` and the font defaults, replaces `metaplasmos.pipeline.assembly`, `AssemblyPlan`, `render_assembly` and `assemble`, and `metaplasmos.conversion.markdown_assembly` adds `MarkdownAssembly`. `DocumentParams.assemblies` holds the form of each assembling writer, in place of `template_path`, `template_vars`, `bibliography` and the three fonts, and `LATEX_ASSEMBLY_KEYS` replaces `ASSEMBLY_KEYS`. A `template_vars` that is not a mapping, such as an empty list, now stops the run.
- `MarkdownToLaTeXConverter.convert_result` takes the writer in `to`, and its `ConversionResult.text` replaces `ConversionResult.latex`; the first heading is written by the same writer.
- `Part`, `DocumentParams` and `SpecParams.documents` replace `Chapter` and `SpecParams.chapters`, and `Part.source` and `Part.output` replace `Chapter.md_path` and `Chapter.tex_output`. `SpecResult.documents` holds one `DocumentResult` per document, whose `outputs` hold one `WriterOutputs` per writer, with `part_outputs`, `auxiliary_outputs` and `main_output`. `AssemblyPlan.part_outputs` replaces `AssemblyPlan.chapter_outputs`.
- A character reference, such as `&#91;` or `&amp;`, reads as literal text, as in Obsidian. A code span keeps a reference as written, and heading identifiers derive from the characters that the references stand for.
- The Markdown writer escapes a character of literal text only where it could open or close a construct, and writes the literal `\`, `[` and `]` as `&#92;`, `&#91;` and `&#93;`. Literal text written by the writer then reads back as the same text, which the escapes `\\`, `\[` and `\]` of the former writer, read as raw TeX, prevented.
- The tool takes the name Metaplasmos, which names a change of form while the substance stays, since LaTeX is now one writer among others: the Python package `metaplasmos`, the command `metaplasmos`, the environment `metaplasmos`, the style file `metaplasmos-callouts.sty` with its macros and colors, and the repository. No alias keeps the former name `loretex`.
- The characters `#`, `%` and `&` of prose, headings, link texts, table cells and footnotes reach LaTeX escaped. Raw TeX, such as `\%` or `\url{...}`, stays unchanged.
- `Paragraph`, `Section`, `Callout` and `Table` hold inline nodes instead of Markdown strings. `Section.text` keeps the heading as written, and `TableCell` carries the column and row spans. The parser reads the spans in place of the generator.
- `LaTeXGenerator.render_inline(text)` is replaced by `render_inlines(nodes)`, and `MarkdownParser.parse` accepts the `InlineParser` that reads the text of the blocks.
- The reader derives the identifiers of headings, internal links and wiki links, and records the first heading as the document title. Heading levels in the model are relative to the anchor.
- `write.latex.labels.label_prefix` is prepended as is: a former prefix `sec` with separator `-` is now written `sec-`.
- A marked span is declared by name: `read.inline.marked_spans` maps each name to its marker, and `write.latex.inline.marked_spans` maps each name to its template.
- `metaplasmos convert-file --anchor` overrides the anchor of the settings file, and the option has no default of its own.
- The reading follows Obsidian in each case where the former reading differed from it:
  - quotations write a `quote` environment instead of losing their markers;
  - fences open with backticks or tildes and any info string, an unclosed fence or display formula runs to the end of its container instead of stopping the conversion, and a line indented by four spaces after a blank line is code;
  - headings drop their closing run of `#`, and up to three spaces may precede the marker;
  - code spans take runs of backticks; links drop their title, accept a destination in angle brackets and read no destination with spaces; a pipe inside a code span, a formula or a link splits no table cell;
  - callouts accept a fold sign and lazy continuation lines; `* * *` is a horizontal rule;
  - a backslash before a punctuation character makes it literal, as `\*` does, except the TeX commands `\(`, `\)`, `\[`, `\]`, `\,`, `\;`, `\:` and `\\`, which stay raw TeX;
  - emphasis may surround a formula, marked spans may hold code spans, and footnotes read code spans, formulas and links;
  - a link to `#My%20Title` decodes its target before the identifier is derived.
- `metaplasmos --help` states the purpose of the command.
- `metaplasmos convert-file` names its output file `--output` (short form `-o`), the name that the conventions reserve for one output file. The former name `--out` is no longer accepted.
- An absent `--spec`, `--config` or input file, an invalid spec and an invalid conversion config stop the command with status 2 and a message, instead of a traceback.

### Removed
- The block `conversion` and its aliases `rules` and `options`, the top-level and chapter key `anchor_level`, the group aliases `list` and `code-blocks`, the string form of `horizontal_rule`, and `has_anchor_override`. A spec that holds them stops with an error naming the key.
- The top-level keys `template`, `main_output`, `bibliography`, `template_vars`, `document_font`, `callout_title_font` and `callout_body_font`, replaced by the group `write.latex.assembly`.
- `headings.emit_first`, replaced by `read.headings.drop_first_heading` with the opposite value, and `code_blocks.passthrough_languages`, replaced by `read.code_blocks.raw_tex_languages`.
- `InvalidCodeFenceError` and `InvalidMathBlockError` are no longer raised by the reader, since an unclosed fence or formula runs to the end of its container.
- `InlineTransformer`, and the `inline_transformer` argument of `LaTeXGenerator`. The inline parser and the generator replace them.

### Fixed
- A settings value of the wrong type, such as a number for the group `read.headings`, stops `convert` and `convert-file` with status 2 and a message that names the key, as an invalid configuration does. It ended the command in a traceback with status 1. The type errors of the settings raise `SettingsTypeError`, which derives from both `TypeError` and `ValueError`.
- A mapping entry of `read.records.templates` in the `read` block of a document or a part replaces the inherited entry whole, as the configuration guide states. The entry was merged key by key, so an entry that named only `path` kept the `package` of the inherited entry and read the template from that package; such an entry is now rejected.
- An exception raised while a record template renders, such as a `KeyError` from `str.format`, a division by zero or a recursive macro, stops the run with a `RecordError` that names the record and the template. Such an exception ended the run in a traceback without these names.

## [0.1.0] - 2026-02-03

### Added
- Full Markdown → LaTeX conversion engine with AST, inline rules, and generator.
- Configurable rules for headings, callouts, lists, tables, images, links, citations, footnotes, wiki links, and math.
- YAML spec pipeline for batch conversion.
- Template-based `main.tex` assembly with placeholders.
- Transform registry/pipeline for extensibility.
- Docs with usage examples and architecture overview.
- Spec validation with friendly errors.

