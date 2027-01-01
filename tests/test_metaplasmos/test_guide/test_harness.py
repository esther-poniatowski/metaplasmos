"""Test the runner of the guide examples on short guide texts.

A text with a planted defect must fail, and a correct text must pass.
"""

from pathlib import Path

import pytest

from .guide_examples import ExampleFailure, read_guide, run_example

GUIDE = Path("planted.md")

GOOD = """# Planted

<!-- example: bold -->

```markdown input
Some **bold** text.
```

```tex output
Some \\textbf{bold} text.
```

<!-- /example -->
"""


def _problems(text: str) -> list[str]:
    return read_guide(GUIDE, text).problems


def _run(text: str, tmp_path: Path) -> None:
    guide = read_guide(GUIDE, text)
    assert not guide.problems
    for example in guide.examples:
        run_example(example, tmp_path)


def test_a_correct_example_passes(tmp_path: Path) -> None:
    _run(GOOD, tmp_path)


def test_a_wrong_output_fails(tmp_path: Path) -> None:
    with pytest.raises(ExampleFailure, match="the output differs"):
        _run(GOOD.replace("\\textbf{bold}", "\\textit{bold}"), tmp_path)


@pytest.mark.parametrize(
    "fence",
    [
        "```yaml\nread: {}\n```",
        "```yml\nread: {}\n```",
        "```latex\n\\x\n```",
        "```\nread: {}\n```",
        "```sh\nls\n```",
        "1. Step\n\n   ```sh\n   ls\n   ```",
    ],
    ids=["yaml", "yml", "latex", "untyped", "shell", "indented"],
)
def test_a_fence_outside_any_example_fails(fence: str) -> None:
    problems = _problems(f"{GOOD}\n{fence}\n")
    assert len(problems) == 1 and "belongs to no example" in problems[0]


def test_an_exempt_fence_passes() -> None:
    assert not _problems(
        f"{GOOD}\n<!-- example: none (environment command) -->\n\n```sh\nls\n```\n"
    )


def test_an_exemption_without_reason_fails() -> None:
    assert any(
        "states its reason" in p for p in _problems("<!-- example: none -->\n\n```sh\nls\n```\n")
    )


def test_a_fence_without_role_inside_an_example_fails() -> None:
    text = GOOD.replace("```markdown input", "```markdown")
    assert any("names its role" in problem for problem in _problems(text))


def test_an_unknown_role_fails() -> None:
    text = GOOD.replace("```markdown input", "```markdown source")
    assert any("unknown role source" in problem for problem in _problems(text))


def test_a_role_of_another_language_fails() -> None:
    text = GOOD.replace("```markdown input", "```python input")
    assert any("takes a block of" in problem for problem in _problems(text))


def test_a_duplicated_name_fails() -> None:
    assert any("used twice" in problem for problem in _problems(GOOD + "\n" + GOOD))


def test_an_unclosed_example_fails() -> None:
    text = GOOD.replace("<!-- /example -->", "")
    assert any("is not closed" in problem for problem in _problems(text))


def test_a_marker_inside_a_fence_is_code() -> None:
    text = "```markdown\n<!-- example: shown -->\n```\n"
    problems = _problems(text)
    assert len(problems) == 1 and "belongs to no example" in problems[0]


WARNED = """<!-- example: warned -->

```yaml settings
read:
  paragraphs:
    lead_ins: true
    lead_in_terminators: ["."]
write:
  latex:
    paragraphs:
      terminator_templates:
        ":": "\\\\textbf{{{label}:}}"
```

{stated}
<!-- /example -->
"""


def test_a_missing_stated_warning_fails(tmp_path: Path) -> None:
    text = WARNED.replace("{stated}", "").replace('        ":": "\\\\textbf{{{label}:}}"\n', "")
    text = text.replace("      terminator_templates:\n", "")
    stated = "```text warning UserWarning\nterminator_templates\n```\n"
    guide = read_guide(GUIDE, text.replace("<!-- /example -->", stated + "<!-- /example -->"))
    assert not guide.problems
    with pytest.raises(ExampleFailure, match="is not raised"):
        run_example(guide.examples[0], tmp_path)


def test_an_unstated_warning_fails(tmp_path: Path) -> None:
    guide = read_guide(GUIDE, WARNED.replace("{stated}", ""))
    assert not guide.problems
    with pytest.raises(ExampleFailure, match="UserWarning"):
        run_example(guide.examples[0], tmp_path)


def test_a_stated_warning_passes(tmp_path: Path) -> None:
    stated = "```text warning UserWarning\nterminator_templates\n```\n"
    guide = read_guide(GUIDE, WARNED.replace("{stated}", stated))
    run_example(guide.examples[0], tmp_path)


def test_an_environment_command_in_an_example_fails(tmp_path: Path) -> None:
    text = "<!-- example: env -->\n\n```sh command\nconda list\n```\n\n<!-- /example -->\n"
    guide = read_guide(GUIDE, text)
    with pytest.raises(ExampleFailure, match="command of the environment"):
        run_example(guide.examples[0], tmp_path)


USES = """<!-- example: template -->

```jinja template term.md.j2
{# metaplasmos:record-template@1 #}
{{ record.term | escape_markdown }}
```

<!-- /example -->

<!-- example: render (uses template) -->

```yaml settings
read:
  records:
    templates:
      example:term@1: term.md.j2
```

```yaml input term.yml
_schema: example:term@1
term: Fixed point
```

```tex output
Fixed point
```

<!-- /example -->
"""


def test_an_example_reads_the_files_of_the_example_it_uses(tmp_path: Path) -> None:
    guide = read_guide(GUIDE, USES)
    assert not guide.problems
    run_example(guide.examples[1], tmp_path)


def test_an_example_that_uses_no_earlier_example_fails() -> None:
    problems = _problems(USES.replace("(uses template)", "(uses absent)"))
    assert any("uses absent, which names no earlier example" in problem for problem in problems)
