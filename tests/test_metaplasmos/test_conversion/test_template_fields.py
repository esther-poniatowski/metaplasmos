"""Tests of the fields of the LaTeX templates, checked when the settings load."""

from __future__ import annotations

import re

import pytest

from metaplasmos.api import convert_string
from metaplasmos.conversion import ConversionConfig

# Each entry: the group, a function that builds the settings of the group around a template,
# the full key that the error names, and a template that uses every field the writer passes.
TEMPLATES = [
    (
        "headings",
        lambda t: {"environments": {"Summary": {"environment": "box", "title_template": t}}},
        "headings.environments.Summary.title_template",
        "[{title}]",
    ),
    (
        "inline",
        lambda t: {"inline_math_template": t},
        "inline.inline_math_template",
        "${content}{text}$",
    ),
    (
        "inline",
        lambda t: {"marked_spans": {"hl": t}},
        "inline.marked_spans.hl",
        r"\hl{{{text}{content}}}",
    ),
    ("inline", lambda t: {"quotation_template": t}, "inline.quotation_template", "``{text}''"),
    (
        "links",
        lambda t: {"external_link_template": t},
        "links.external_link_template",
        r"\href{{{url}}}{{{text}}}",
    ),
    ("links", lambda t: {"url_only_template": t}, "links.url_only_template", r"\url{{{url}}}"),
    ("links", lambda t: {"autolink_template": t}, "links.autolink_template", r"\url{{{url}}}"),
    (
        "links",
        lambda t: {"internal_ref_template": t},
        "links.internal_ref_template",
        r"\ref{{{label}}}",
    ),
    (
        "cross_references",
        lambda t: {"template": t},
        "cross_references.template",
        r"\ref{{{label}}}",
    ),
    ("citations", lambda t: {"cite_template": t}, "citations.cite_template", r"\cite{{{keys}}}"),
    (
        "citations",
        lambda t: {"cite_with_locator_template": t},
        "citations.cite_with_locator_template",
        r"\cite[{locator}]{{{keys}}}",
    ),
    (
        "footnotes",
        lambda t: {"footnote_template": t},
        "footnotes.footnote_template",
        r"\footnote{{{text}}}",
    ),
    (
        "images",
        lambda t: {"block_template": t},
        "images.block_template",
        "{include_command}[width={width}{unit}]{{{path_prefix}/{source}{path_suffix}}}",
    ),
    (
        "code_blocks",
        lambda t: {"options_template": t},
        "code_blocks.options_template",
        "language={language}",
    ),
    (
        "callouts",
        lambda t: {"default_environment_template": t},
        "callouts.default_environment_template",
        "{type}box",
    ),
    ("callouts", lambda t: {"title_template": t}, "callouts.title_template", "[{title}]"),
    ("math", lambda t: {"label_template": t}, "math.label_template", r"\label{{{label}}}"),
    ("labels", lambda t: {"label_template": t}, "labels.label_template", r"\label{{{label}}}"),
    ("wiki_links", lambda t: {"link_template": t}, "wiki_links.link_template", r"\ref{{{label}}}"),
    (
        "wiki_links",
        lambda t: {"alias_template": t},
        "wiki_links.alias_template",
        r"\ref{{{label}}}",
    ),
]
IDS = [key for _, _, key, _ in TEMPLATES]


def _settings(group: str, build, template: str) -> dict:
    return {"write": {"latex": {group: build(template)}}}


@pytest.mark.parametrize(("group", "build", "key", "valid"), TEMPLATES, ids=IDS)
def test_unknown_field_is_rejected_with_its_key(group, build, key, valid) -> None:
    """A field that the writer does not pass stops the reading, and the error names the key."""
    message = re.escape(f"write.latex.{key}: unknown field {{wrong}}")
    with pytest.raises(ValueError, match=message):
        ConversionConfig.from_dict(_settings(group, build, "{wrong}"))


@pytest.mark.parametrize(("group", "build", "key", "valid"), TEMPLATES, ids=IDS)
def test_invalid_template_is_rejected_with_its_key(group, build, key, valid) -> None:
    """A template that ``str.format`` cannot parse stops the reading, and the error names it."""
    with pytest.raises(ValueError, match=re.escape(f"write.latex.{key}: invalid template")):
        ConversionConfig.from_dict(_settings(group, build, "{"))


@pytest.mark.parametrize(("group", "build", "key", "valid"), TEMPLATES, ids=IDS)
def test_template_with_every_field_loads(group, build, key, valid) -> None:
    """A template that uses every field the writer passes loads without an error."""
    ConversionConfig.from_dict(_settings(group, build, valid))


def test_positional_field_is_rejected() -> None:
    """An empty field ``{}`` names no field that the writer passes."""
    with pytest.raises(ValueError, match=re.escape("footnote_template: unknown field {}")):
        settings = {"write": {"latex": {"footnotes": {"footnote_template": "{}"}}}}
        ConversionConfig.from_dict(settings)


def test_default_settings_load() -> None:
    """The default templates hold only the fields that their writers pass."""
    ConversionConfig.from_dict({})


def test_absent_optional_templates_are_not_checked() -> None:
    """A template set to ``None`` means no template, so it holds no field."""
    settings = {"write": {"latex": {"callouts": {"title_template": None}}}}
    ConversionConfig.from_dict(settings)


def test_inline_math_template_may_hold_both_names() -> None:
    """Inline math receives its content as ``{content}`` and as ``{text}``."""
    template = r"\m{{{content}|{text}}}"
    settings = {"write": {"latex": {"inline": {"inline_math_template": template}}}}
    assert convert_string("$x$", config=settings) == r"\m{x|x}"
