"""Rendering of templates, shared by the assembly of each writer."""

from .templates import DocumentMetadata, TemplateContext, load_template, render_template

__all__ = [
    "DocumentMetadata",
    "TemplateContext",
    "load_template",
    "render_template",
]
