"""
Rewrite a specification of a former format into a specification with a list of documents.

The script applies two rewrites, each only to a specification that needs it:

1. a specification with the block ``conversion`` gains the blocks ``read`` and ``write``; the
   keys of the main LaTeX file, such as ``template`` and ``main_output``, move from the top
   level into ``write.latex.assembly``;
2. a specification with the list ``chapters`` becomes a specification with one document.

The first rewrite converts every chapter to the same LaTeX as the original one. It reproduces
three rules of the former reading:

- a chapter took its anchor from its own ``conversion.headings.anchor_level``, else from its
  ``anchor_level``, else from the top-level ``anchor_level`` (default 1); the
  ``headings.anchor_level`` of the top-level ``conversion`` block never reached a chapter;
- a non-empty ``conversion`` block without ``inline.custom_markers`` read no marked span;
- ``labels.label_prefix`` was joined to the label by ``labels.label_separator``, which the
  new prefix now carries itself.

The second rewrite writes the same files as the original specification:

- the chapters become the ``parts`` of the document, and ``title``, ``author``, ``date`` and
  ``write.latex.assembly.main_output`` move into the document;
- the key ``title`` of a chapter becomes the path ``title_output`` of its part and the template
  ``write.latex.title_file.template`` of the part;
- the script removes a final ``.tex`` from each output path, since the LaTeX writer appends it.

Usage::

    python scripts/migrate_spec.py metaplasmos.yml            # print the rewritten specification
    python scripts/migrate_spec.py metaplasmos.yml --write    # replace the file; drops comments

Exit status: 0 on success, 2 when the file is no specification of a former format.
"""

from __future__ import annotations

import argparse
import copy
import sys
from pathlib import Path
from typing import Any

import yaml

DEFAULT_MARKERS = {"==": r"\textbf{{{text}}}"}
GROUP_ALIASES = {"list": "lists", "code-blocks": "code_blocks"}
SETTINGS_ALIASES = ("conversion", "options", "rules")
READ_KEYS = {
    "parsing": {"strip_yaml_front_matter": "strip_yaml_front_matter"},
    "cross_references": {"prefixes": "prefixes"},
    "code_blocks": {"passthrough_languages": "raw_tex_languages"},
    "wiki_links": {"label_separator": "label_separator"},
}
"""Keys of the former block that move to ``read``, by group, with their new names."""
ASSEMBLY_KEYS = (
    "template",
    "main_output",
    "template_vars",
    "bibliography",
    "document_font",
    "callout_title_font",
    "callout_body_font",
)
"""Top-level keys of the former format that move to ``write.latex.assembly``, in this order."""


class MigrationError(Exception):
    """A specification that the script cannot rewrite."""


def _settings_of(owner: dict[str, Any]) -> dict[str, Any]:
    """Return the former settings block of a spec or a chapter, under any of its names."""
    for name in SETTINGS_ALIASES:
        if name in owner:
            value = owner[name] or {}
            if not isinstance(value, dict):
                raise MigrationError(f"'{name}' must be a mapping")
            return {GROUP_ALIASES.get(group, group): items for group, items in value.items()}
    return {}


def _marker_names(markers: dict[str, str]) -> dict[str, str]:
    """Name each marker: ``==`` is ``highlight``, the others ``span1``, ``span2`` and so on."""
    names: dict[str, str] = {}
    counter = 0
    for marker in markers:
        if marker == "==":
            names[marker] = "highlight"
        else:
            counter += 1
            names[marker] = f"span{counter}"
    return names


def migrate_block(
    old: dict[str, Any],
    *,
    markers: dict[str, str] | None,
    label_separator: str | None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """
    Split one former settings block into its ``read`` block and its ``write.latex`` block.

    Parameters
    ----------
    old : dict
        Former block, with its group aliases resolved.
    markers : dict | None
        Marked spans that the block reads, by marker, or ``None`` to leave them unset.
    label_separator : str | None
        Separator that joins the label prefix of the block, or ``None`` when the block sets
        no prefix.

    Returns
    -------
    tuple[dict, dict]
        The ``read`` block, then the ``write.latex`` block; each omits the unset keys.
    """
    old = copy.deepcopy(old)
    read: dict[str, Any] = {}
    latex: dict[str, Any] = {}

    for group, keys in READ_KEYS.items():
        items = old.get(group)
        if not isinstance(items, dict):
            continue
        for old_key, new_key in keys.items():
            if old_key in items:
                read.setdefault(group, {})[new_key] = items.pop(old_key)
        if not items:
            old.pop(group)

    headings = old.get("headings")
    if isinstance(headings, dict):
        headings.pop("anchor_level", None)
        if "emit_first" in headings:
            read.setdefault("headings", {})["drop_first_heading"] = not headings.pop("emit_first")
        if not headings:
            old.pop("headings")

    labels = old.get("labels")
    if isinstance(labels, dict):
        if "label_separator" in labels:
            read.setdefault("labels", {})["label_separator"] = labels.pop("label_separator")
        if labels.get("label_prefix") and label_separator is not None:
            labels["label_prefix"] = f"{labels['label_prefix']}{label_separator}"
        if not labels:
            old.pop("labels")

    inline = old.get("inline")
    if isinstance(inline, dict):
        inline.pop("custom_markers", None)
        if not inline:
            old.pop("inline")
    if markers is not None and markers != DEFAULT_MARKERS:
        names = _marker_names(markers)
        read.setdefault("inline", {})["marked_spans"] = {
            names[marker]: marker for marker in markers
        }
        if markers:
            latex.setdefault("inline", {})["marked_spans"] = {
                names[marker]: template for marker, template in markers.items()
            }

    if isinstance(old.get("horizontal_rule"), str):
        old["horizontal_rule"] = {"template": old["horizontal_rule"]}

    for group, items in old.items():
        if isinstance(items, dict) and isinstance(latex.get(group), dict):
            latex[group] = {**items, **latex[group]}
        else:
            latex[group] = items
    return read, latex


def _attach(owner: dict[str, Any], read: dict[str, Any], latex: dict[str, Any]) -> None:
    """Set the blocks ``read`` and ``write`` of a spec or a chapter, when they hold a key."""
    if read:
        owner["read"] = read
    if latex:
        owner["write"] = {"latex": latex}


def migrate_settings_blocks(spec: dict[str, Any]) -> dict[str, Any]:
    """
    Rewrite a specification with the block ``conversion`` into the blocks ``read`` and ``write``.

    Examples
    --------
    >>> former = {"anchor_level": 2, "conversion": {"headings": {"emit_first": False}}}
    >>> migrate_settings_blocks(former)
    {'read': {'headings': {'drop_first_heading': True, 'anchor_level': 2}, \
'inline': {'marked_spans': {}}}}

    Raises
    ------
    MigrationError
        If a settings block is not a mapping.
    """
    spec = copy.deepcopy(spec)
    base = _settings_of(spec)
    spec_anchor = int(spec.pop("anchor_level", 1))
    for name in SETTINGS_ALIASES:
        spec.pop(name, None)
    base_markers = base.get("inline", {}).get("custom_markers")
    if base_markers is None:
        base_markers = {} if base else dict(DEFAULT_MARKERS)
    base_separator = base.get("labels", {}).get("label_separator", "-")
    base_prefix = base.get("labels", {}).get("label_prefix")
    read, latex = migrate_block(
        base, markers=base_markers, label_separator=base_separator if base_prefix else None
    )
    if spec_anchor != 1:
        read.setdefault("headings", {})["anchor_level"] = spec_anchor
    assembly = {key: spec.pop(key) for key in ASSEMBLY_KEYS if key in spec}
    if assembly:
        latex["assembly"] = assembly
    migrated = {key: value for key, value in spec.items() if key != "chapters"}
    _attach(migrated, read, latex)

    chapters = []
    for chapter in spec.get("chapters") or []:
        chapter = dict(chapter)
        overrides = _settings_of(chapter)
        for name in SETTINGS_ALIASES:
            chapter.pop(name, None)
        chapter_anchor = overrides.get("headings", {}).get(
            "anchor_level", chapter.pop("anchor_level", spec_anchor)
        )
        chapter.pop("anchor_level", None)
        markers = overrides.get("inline", {}).get("custom_markers")
        if markers is not None:
            markers = {**base_markers, **markers}
        labels = overrides.get("labels", {})
        separator = labels.get("label_separator", base_separator)
        prefix = labels.get("label_prefix", base_prefix)
        relabel = prefix and ("label_prefix" in labels or "label_separator" in labels)
        if relabel and "label_prefix" not in labels:
            overrides.setdefault("labels", {})["label_prefix"] = prefix
        chapter_read, chapter_latex = migrate_block(
            overrides, markers=markers, label_separator=separator if relabel else None
        )
        if chapter_anchor != read.get("headings", {}).get("anchor_level", 1):
            chapter_read.setdefault("headings", {})["anchor_level"] = chapter_anchor
        _attach(chapter, chapter_read, chapter_latex)
        chapters.append(chapter)
    if "chapters" in spec:
        migrated["chapters"] = chapters
    return migrated


def has_settings_former(spec: dict[str, Any]) -> bool:
    """
    Tell whether a specification holds a key of the format before the blocks ``read`` and ``write``.

    Examples
    --------
    >>> has_settings_former({"conversion": {}, "chapters": []})
    True
    >>> has_settings_former({"read": {}, "chapters": [{"file": "a.md"}]})
    False
    """
    former_keys = {*SETTINGS_ALIASES, *ASSEMBLY_KEYS, "anchor_level"}
    if any(key in spec for key in former_keys):
        return True
    chapter_keys = {*SETTINGS_ALIASES, "anchor_level"}
    return any(
        isinstance(chapter, dict) and any(key in chapter for key in chapter_keys)
        for chapter in spec.get("chapters") or []
    )


def _strip_tex(value: Any) -> Any:
    """
    Remove a final ``.tex`` from an output path, which the LaTeX writer now appends.

    Examples
    --------
    >>> _strip_tex("out/intro.tex"), _strip_tex("intro.ltx")
    ('out/intro', 'intro.ltx')
    """
    if isinstance(value, str) and value.endswith(".tex"):
        return value[: -len(".tex")]
    return value


def _migrate_part(chapter: dict[str, Any]) -> dict[str, Any]:
    """Rewrite a chapter entry into a part entry, keeping the order of its keys."""
    part: dict[str, Any] = {}
    template = None
    for key, value in chapter.items():
        if key == "output":
            part["output"] = _strip_tex(value)
        elif key == "title" and isinstance(value, dict):
            if "output" in value:
                part["title_output"] = _strip_tex(value["output"])
            template = value.get("template")
        else:
            part[key] = copy.deepcopy(value)
    if template is not None:
        write = part.setdefault("write", {})
        latex = write.setdefault("latex", {})
        latex["title_file"] = {"template": template}
    return part


def migrate_documents(spec: dict[str, Any]) -> dict[str, Any]:
    """
    Rewrite a specification with the list ``chapters`` into a specification with one document.

    Examples
    --------
    >>> migrate_documents({"title": "T", "chapters": [{"file": "a.md", "output": "a.tex"}]})
    {'documents': [{'title': 'T', 'parts': [{'file': 'a.md', 'output': 'a'}]}]}

    Raises
    ------
    MigrationError
        If ``chapters`` or ``write.latex.assembly`` is not of the expected type.
    """
    spec = copy.deepcopy(spec)
    chapters = spec.pop("chapters", [])
    if not isinstance(chapters, list):
        raise MigrationError("'chapters' must be a list")
    document: dict[str, Any] = {}
    for key in ("title", "author", "date"):
        if key in spec:
            document[key] = spec.pop(key)
    latex = spec.get("write", {}).get("latex", {}) if isinstance(spec.get("write"), dict) else {}
    assembly = latex.get("assembly") if isinstance(latex, dict) else None
    if assembly is not None:
        if not isinstance(assembly, dict):
            raise MigrationError("'write.latex.assembly' must be a mapping")
        if "main_output" in assembly:
            document["main_output"] = _strip_tex(assembly.pop("main_output"))
        if not assembly:
            latex.pop("assembly")
            if not latex:
                spec["write"].pop("latex")
                if not spec["write"]:
                    spec.pop("write")
    document["parts"] = [_migrate_part(chapter) for chapter in chapters]
    spec["documents"] = [document]
    return spec


def migrate_spec(spec: dict[str, Any]) -> dict[str, Any]:
    """
    Rewrite a specification of any former format into a specification with a list of documents.

    Examples
    --------
    >>> migrate_spec({"template": "main.tex", "chapters": [{"file": "a.md"}]})
    {'write': {'latex': {'assembly': {'template': 'main.tex'}}}, \
'documents': [{'parts': [{'file': 'a.md'}]}]}

    Raises
    ------
    MigrationError
        If the specification already lists its documents, or holds a value of a wrong type.
    """
    if "documents" in spec:
        raise MigrationError("the specification already lists its documents")
    if has_settings_former(spec):
        spec = migrate_settings_blocks(spec)
    return migrate_documents(spec)


def main(argv: list[str] | None = None) -> int:
    """Print or write the rewritten specification, and return the exit status."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0].strip())
    parser.add_argument("spec", type=Path, help="specification of a former format")
    parser.add_argument("--write", action="store_true", help="replace the file; drops comments")
    args = parser.parse_args(argv)
    try:
        spec = yaml.safe_load(args.spec.read_text(encoding="utf-8")) or {}
        migrated = migrate_spec(spec)
    except (MigrationError, yaml.YAMLError, OSError) as error:
        print(f"[ERROR] {args.spec}: {error}", file=sys.stderr)
        return 2
    text = yaml.safe_dump(migrated, sort_keys=False, allow_unicode=True)
    if args.write:
        args.spec.write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
