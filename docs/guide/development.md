# Development Notes

This document captures developer-facing notes about tests, fixtures, and workflows.

## Integration Test Fixtures

The fixtures of the complex integration test are in the folder `tests/fixtures/complex/`.

Notes:
- The key `output_dir`, the assembly `template`, and the `main_output` of the document are intentionally absent from `spec.yml`. These values are filled in by the test, so that the fixture remains portable.
- To build the PDF, the test needs the image `tests/fixtures/complex/assets/figs/diagram.pdf`. Without this image, the test is skipped after the conversion.
- The outputs of the test are written to a temporary working directory.

## Running the Complex Integration Test

<!-- example: none (environment command) -->
```bash
conda run -n metaplasmos pytest tests/test_metaplasmos/test_integration_complex.py
```

To render a PDF into the fixture folder for visual inspection:

<!-- example: none (environment command) -->
```bash
conda run -n metaplasmos python /tmp/metaplasmos_complex_build.py
cd tests/fixtures/complex/out
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

## Conformance with Obsidian

No file of conformance cases is shipped with the package Merismos. Therefore, the cases of the contract `merismos:span-kinds@1` are copied from the pinned release into the file `tests/fixtures/merismos/markdown.yml`. Each case fixes the regions read by Obsidian in a text. For each case, those regions are compared with the document model by the test:

<!-- example: none (environment command) -->
```bash
conda run -n metaplasmos python -m pytest tests/test_metaplasmos/test_conversion/test_conformance.py
```

When the pin is raised, the case file of the new release must also be copied.

### Embeds and Heading Paths

Two behaviours of Obsidian must be checked manually: the rendering of the embeds of a main note, and the resolution of a heading path that skips a level. The vault of this check is the fixture `tests/fixtures/embeds/`. Convert its spec, then open the folder as a vault in Obsidian and follow `obsidian-check.md`:

<!-- example: none (environment command) -->
```bash
conda run -n metaplasmos metaplasmos convert --spec tests/fixtures/embeds/spec.yml
```

The folder `out/` of the conversion and the folder `.obsidian/` of the vault are ignored by Git. Repeat the check after a change to the Markdown assembly or to the selection of a heading.

## Checking Output Parity

A refactoring of the converter must leave its LaTeX output unchanged. The output of the working tree can be compared with a pinned baseline by two checks.

### Fixtures per Settings Group

Each group of the former block `conversion` has its own folder in `tests/fixtures/parity/`, with an input, a settings file and the expected LaTeX. Each input is converted by the test, and the result is compared with the expected file:

<!-- example: none (environment command) -->
```bash
conda run -n metaplasmos python -m pytest tests/test_metaplasmos/test_parity.py
```

An accepted change of output requires new expected files. Set `METAPLASMOS_WRITE_PARITY=1` for one run of the test, then review the diff of the expected files before committing them.

### Specifications of Real Documents

The output for the specifications of real documents is compared by the script `scripts/parity.py`. These documents must stay outside the repository. Each specification is converted twice into temporary folders: once with the package source of a baseline commit, once with the working tree. Then one line of counts is printed per specification, and no output is stored:

<!-- example: none (environment command) -->
```bash
conda run -n metaplasmos python scripts/parity.py --baseline <commit> path/to/metaplasmos.yml
conda run -n metaplasmos python scripts/parity.py --specs-file .agent-work/parity-specs.yml
```

In a specs file, the specification paths are listed under the key `specs`, and the baseline commit can be named under the key `baseline`. A specs file that names private documents must be placed in the ignored folder `.agent-work/`. Three options are available:

- With the option `--show-diff`, each differing line is printed.
- To test the script itself, the option `--plant` adds a line to one output and checks that the planted line is reported.
- For a baseline commit that predates the list `documents`, the option `--migrate` rewrites each specification with the script `scripts/migrate_spec.py` before the run of the working tree.

The exit status is 1 when a line differs or a file is missing on one side, and 2 when the comparison cannot run, for example after a failed conversion. With the option `--plant`, the exit status is 0 when the planted line is reported, and 2 otherwise.

## Examples of the Guide

The test `tests/test_metaplasmos/test_guide/test_examples.py` runs each fenced block of `docs/guide/*.md` and `README.md` as part of an example. A block exempt from the run carries a comment that states the reason. The comments that mark the blocks follow five rules:

- An example opens with the comment `<!-- example: <name> -->` on a line of its own, and closes with `<!-- /example -->`. The name is made of lower-case letters, digits and `-`, and no other example of the same file has it.
- Each fenced block of an example names its role after its language, as in `yaml settings`. The roles `template` and `file` also name a path, as in `jinja template templates/term.md.j2`.
- The opening `<!-- example: <name> (uses <earlier>) -->` also writes the blocks `file` and `template` of an earlier example of the same file. Thus, an example can render a record with a template shown in an earlier section.
- The comment `<!-- example: none (<reason>) -->` exempts the next fenced block. A block is exempt only when it cannot run in an empty folder, such as a command of the environment or the syntax of a command line.
- Every other fenced block fails the test, in any language, indented or not. A comment inside a fenced block counts as code, and marks no block.

The roles are:

| Role | Language | Effect |
| ---- | -------- | ------ |
| `settings` | `yaml` | Read as the settings of `convert-file --config`, and used to convert the input of the example. |
| `spec` | `yaml` | Checked as a spec, or converted when a block `output` of the example names a path. |
| `template <path>` | `jinja` | Written to the path, then read as by `metaplasmos template-declarations`. |
| `file <path>` | any | Written to the path. |
| `input [path]` | `markdown` or `yaml` | Converted with the settings of the example. A YAML record names the path of its file. |
| `output [path]` | any | Compared with the file at the path. Without a path, compared with the input as converted by the writer of the language: `tex` selects LaTeX, and `markdown` selects Markdown. |
| `warning <class>` | `text` | A warning of the class or of a subclass, whose message holds the text of the block. |
| `error <class>` | `text` | An error of the class or of a subclass, whose message holds the text of the block. |
| `python` | `python` | Executed. After the run, the registry of transforms returns to its state before the block. |
| `command` | `sh` or `bash` | Each line run by the command line of Metaplasmos. When a line calls another program, the test fails. |

Each example runs in an empty temporary folder. This folder is the current folder of the run, so each relative path of the example resolves in it. An example holds at most one block `settings`, one block `spec` and one block `input`, and an input excludes a spec and commands. A run fails in three cases:

- the example raises an error or a warning absent from its blocks `error` and `warning`, or a command exits with a status other than 0;
- a stated error or warning is not raised;
- an output differs from its block. The texts are compared character by character, after the final line breaks are removed from both.

The source of a marked example reads as follows:

<!-- example: none (syntax of the marking) -->
````markdown
<!-- example: bold -->

```markdown input
Some **bold** text.
```

```tex output
Some \textbf{bold} text.
```

<!-- /example -->
````

The command below runs the examples. The runner has its own test, the module `tests/test_metaplasmos/test_guide/test_harness.py`. In this test, a short guide text with a planted defect must fail, and a correct text must pass.

<!-- example: none (environment command) -->
```bash
conda run -n metaplasmos python -m pytest tests/test_metaplasmos/test_guide
```
