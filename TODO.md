# Metaplasmos task list

- [ ] Decide the effect of an empty map in the settings of a part. The [configuration guide](docs/guide/configuration.md#readinline) states that no marked span is read with an empty `marked_spans`, and that literal text is left unescaped with an empty `text_escape_map`. Both statements hold in a settings file of `convert-file`, but in a part the empty map is merged with the default entries and has no effect. Correct the merge or state the limit in the guide, and add a test at the level of a part.
- [ ] Replace or remove the instructions that build the PDF of the complex fixture. The [development guide](docs/guide/development.md#running-the-complex-integration-test) runs `/tmp/metaplasmos_complex_build.py`, a script absent from the repository.
