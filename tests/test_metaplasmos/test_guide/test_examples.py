"""Run each example of the guide, and reject each fenced block that no example or exemption covers."""

from pathlib import Path

import pytest

from .guide_examples import GUIDE_FILES, Example, GuideFile, read_guide, run_example

GUIDES = [read_guide(path) for path in GUIDE_FILES]
EXAMPLES = [example for guide in GUIDES for example in guide.examples]


@pytest.mark.parametrize("guide", GUIDES, ids=[guide.path.name for guide in GUIDES])
def test_every_fenced_block_is_an_example_or_exempt(guide: GuideFile) -> None:
    assert not guide.problems, "\n".join(guide.problems)


@pytest.mark.parametrize("example", EXAMPLES, ids=[example.label for example in EXAMPLES])
def test_the_example_prints_what_the_guide_states(example: Example, tmp_path: Path) -> None:
    run_example(example, tmp_path)
