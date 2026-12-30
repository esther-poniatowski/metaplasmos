<a id="pipeline"></a>

# Pipeline

<a id="module-metaplasmos.pipeline.assembly"></a>

<a id="assembly"></a>

## Assembly

Document assembly utilities for generating a main LaTeX file.

<a id="metaplasmos.pipeline.assembly.AssemblyPlan"></a>

### *class* metaplasmos.pipeline.assembly.AssemblyPlan(output_dir, part_outputs, template_path, main_output, template_vars)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Plan describing how to assemble a main LaTeX document.

<a id="metaplasmos.pipeline.assembly.AssemblyPlan.output_dir"></a>

#### output_dir *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

<a id="metaplasmos.pipeline.assembly.AssemblyPlan.part_outputs"></a>

#### part_outputs *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)]*

<a id="metaplasmos.pipeline.assembly.AssemblyPlan.template_path"></a>

#### template_path *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

<a id="metaplasmos.pipeline.assembly.AssemblyPlan.main_output"></a>

#### main_output *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

<a id="metaplasmos.pipeline.assembly.AssemblyPlan.template_vars"></a>

#### template_vars *: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

<a id="metaplasmos.pipeline.assembly.build_inputs"></a>

### metaplasmos.pipeline.assembly.build_inputs(part_outputs, \*, main_output)

Build a sequence of input{…} lines for the part outputs of a document.

<a id="metaplasmos.pipeline.assembly.render_assembly"></a>

### metaplasmos.pipeline.assembly.render_assembly(plan)

Render an assembly plan without writing its target file.

<a id="metaplasmos.pipeline.assembly.assemble"></a>

### metaplasmos.pipeline.assembly.assemble(plan)

Assemble and write a main LaTeX file.

<a id="module-metaplasmos.pipeline.templates"></a>

<a id="templates"></a>

## Templates

Template rendering utilities for LaTeX assembly.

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
