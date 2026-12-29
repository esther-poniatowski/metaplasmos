<a id="parsers"></a>

# Parsers

<a id="module-metaplasmos.parsers.markdown_converter"></a>

<a id="markdown-converter"></a>

## Markdown Converter

Module: metaplasmos.parsers.markdown_converter

Markdown-to-LaTeX transformation logic.

This module provides the legacy `convert_markdown_to_latex` helper. It delegates to the
canonical `api.convert_string` entry point so that all conversion paths share a single
implementation.

<a id="metaplasmos.parsers.markdown_converter.convert_markdown_to_latex"></a>

### metaplasmos.parsers.markdown_converter.convert_markdown_to_latex(markdown_text, anchor_level=1, options=None)

Convert a Markdown string to LaTeX.

* **Parameters:**
  * **markdown_text** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Raw Markdown source text.
  * **anchor_level** ([*int*](https://docs.python.org/3/builtins/functions.html#int)) – Heading level in Markdown to be mapped to section{}. Lower headings are mapped
    accordingly.
  * **options** ([*dict*](https://docs.python.org/3/builtins/stdtypes.html#dict) *,* *optional*) – Reader and writer settings: the blocks `read` and `write` of a spec. Their
    `read.headings.anchor_level` takes precedence over `anchor_level`.
* **Returns:**
  LaTeX-formatted output string.
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)
