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

<a id="module-metaplasmos.utils.sequences"></a>

<a id="sequences"></a>

## Sequences

Module: metaplasmos.utils.sequences

Join and collapse sequences of texts with separators that the caller supplies.

The functions know no markup and no language: the caller passes each separator as text, such as
the printed value of a wording slot, and receives texts. They raise `ValueError` for an input
that breaks their rules, so that the caller names the template or the setting in its own error.

<a id="metaplasmos.utils.sequences.collapse_ranges"></a>

### metaplasmos.utils.sequences.collapse_ranges(items, separator, group=None, ordinal=None, name=None, minimum=3)

Print each run of at least `minimum` consecutive items as its first and last names.

Items are either all integers, each its own ordinal and name, or all mappings, read through
the keys `ordinal` and `name` and, when given, `group`. A run is a sequence of items of
one group whose ordinal rises by one from each item to the next, in the order of the items;
the function neither sorts nor removes duplicates.

* **Parameters:**
  * **items** (*Sequence* *[**Any* *]*) – Integers, or mappings that hold the keys named by the other arguments.
  * **separator** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Text between the first and the last name of a run.
  * **group** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Keys of a mapping item; integer items take none of them. Without `group`, the items
    form one group.
  * **ordinal** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Keys of a mapping item; integer items take none of them. Without `group`, the items
    form one group.
  * **name** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Keys of a mapping item; integer items take none of them. Without `group`, the items
    form one group.
  * **minimum** ([*int*](https://docs.python.org/3/builtins/functions.html#int)) – Shortest run that prints as a range, from 2.
* **Returns:**
  One text per range and per item outside a range, in the order of the items.
* **Return type:**
  [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]
* **Raises:**
  [**ValueError**](https://docs.python.org/3/builtins/exceptions.html#ValueError) – If `minimum` is not an integer from 2, if the items mix integers and mappings, if an
      integer item receives a key argument, if a mapping item lacks a key or if an ordinal is
      not an integer.

### Examples

```pycon
>>> collapse_ranges([1, 2, 3, 4, 7], "-")
['1-4', '7']
>>> collapse_ranges([1, 2], "-")
['1', '2']
>>> items = [{"kind": "m", "rank": 1, "ref": "m1"}, {"kind": "m", "rank": 2, "ref": "m2"},
...          {"kind": "m", "rank": 3, "ref": "m3"}, {"kind": "M", "rank": 4, "ref": "M4"}]
>>> collapse_ranges(items, "\u2013", group="kind", ordinal="rank", name="ref")
['m1–m3', 'M4']
```

<a id="metaplasmos.utils.sequences.join_texts"></a>

### metaplasmos.utils.sequences.join_texts(items, separator)

Join strings and numbers with a separator.

* **Raises:**
  [**ValueError**](https://docs.python.org/3/builtins/exceptions.html#ValueError) – If an item is a boolean, `None` or a composite value.

### Examples

```pycon
>>> join_texts(["a", "b", 3], ", ")
'a, b, 3'
>>> join_texts([], ", ")
''
```

<a id="metaplasmos.utils.sequences.text_of"></a>

### metaplasmos.utils.sequences.text_of(value, context)

Return a string or a number as text, rejecting a boolean, `None` and a composite value.

### Examples

```pycon
>>> text_of("m1", "name"), text_of(12, "name")
('m1', '12')
```
