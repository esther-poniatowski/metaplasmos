<a id="pipeline"></a>

# Pipeline

<a id="module-metaplasmos.pipeline.templates"></a>

<a id="templates"></a>

## Templates

Rendering of the templates of main files, which the assembly of each writer shares.

The module depends on no other unit of the package, so that each writer may use it.

<a id="metaplasmos.pipeline.templates.DocumentMetadata"></a>

### *class* metaplasmos.pipeline.templates.DocumentMetadata(title=None, author=None, date=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Description of a document, which each writer writes into the placeholders of its main file.

* **Parameters:**
  * **title** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Title, author and date of the document; `None` when the spec leaves them out.
  * **author** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Title, author and date of the document; `None` when the spec leaves them out.
  * **date** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Title, author and date of the document; `None` when the spec leaves them out.

<a id="metaplasmos.pipeline.templates.DocumentMetadata.title"></a>

#### title *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

<a id="metaplasmos.pipeline.templates.DocumentMetadata.author"></a>

#### author *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

<a id="metaplasmos.pipeline.templates.DocumentMetadata.date"></a>

#### date *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)* *= None*

<a id="metaplasmos.pipeline.templates.TemplateContext"></a>

### *class* metaplasmos.pipeline.templates.TemplateContext(content, values)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Context used for simple placeholder replacement.

<a id="metaplasmos.pipeline.templates.TemplateContext.content"></a>

#### content *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="metaplasmos.pipeline.templates.TemplateContext.values"></a>

#### values *: [Mapping](https://docs.python.org/3/library/typing.html#typing.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

<a id="metaplasmos.pipeline.templates.TemplateContext.as_mapping"></a>

#### as_mapping()

Return the value of each placeholder, where a value named content takes precedence.

<a id="metaplasmos.pipeline.templates.render_template"></a>

### metaplasmos.pipeline.templates.render_template(template_text, context)

Render template by replacing {{key}} placeholders with values.

<a id="metaplasmos.pipeline.templates.load_template"></a>

### metaplasmos.pipeline.templates.load_template(path)

Load a template file from disk.
