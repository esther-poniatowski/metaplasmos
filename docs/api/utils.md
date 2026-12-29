<a id="utils"></a>

# Utils

<a id="module-metaplasmos.utils.io"></a>

<a id="input-and-output"></a>

## Input and Output

Module: metaplasmos.utils.io

Utility functions for file and I/O operations.

<a id="metaplasmos.utils.io.load_yaml_spec"></a>

### metaplasmos.utils.io.load_yaml_spec(path)

Load and formats YAML specification file as a dictionary.

* **Parameters:**
  **path** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Path to the YAML file.
* **Returns:**
  Contents of the YAML file as a dictionary.
* **Return type:**
  [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)

<a id="metaplasmos.utils.io.ensure_output_dir"></a>

### metaplasmos.utils.io.ensure_output_dir(path)

Ensure that the specified output directory exists, creating it if necessary.

* **Parameters:**
  **path** (*Path*) – Path to the output directory.
