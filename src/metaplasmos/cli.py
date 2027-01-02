"""
Module: `metaplasmos.cli`

Defines the command-line interface for the metaplasmos package.

This module declares command-line commands and associated logic using the `typer` library. The main
entry point is the `convert` subcommand, which transforms Markdown notes into LaTeX files according
to a YAML specification.

Every path given on the command line is read from the current folder. The spec of ``convert`` is a
job file, not a configuration file: the paths written in it are relative to its own folder, so that
a document keeps its spec beside its Markdown. Metaplasmos searches for no configuration file, hence
has no root: the conversion rules of ``convert-file`` come from ``--config`` only. An output never
overwrites an input of the conversion without ``--force``. The exit status is 2 on a usage or spec
error or a missing template, 3 when the package of a template is not installed, and 1 when the
conversion of the Markdown fails.

See Also
--------
typer. https://typer.tiangolo.com/
    Library for building command-line interfaces with Python.

Notes
-----
In the `Typer` constructor, `add_completion=False` disables automatic installation of shell
completion support (e.g., Bash, Zsh) to keep the CLI interface minimal.
"""

import json
from pathlib import Path

import typer
import yaml

from metaplasmos import info as pkg_info, __version__
from metaplasmos.api import convert_file as api_convert_file
from metaplasmos.api import convert_spec as api_convert_spec
from metaplasmos.api import check_overwrites
from metaplasmos.conversion.read_config import TemplateSource
from metaplasmos.conversion.record_templates import locate, read_template_declarations
from metaplasmos.conversion import ConversionConfig, MetaplasmosError
from metaplasmos.utils.io import load_yaml_spec

app = typer.Typer(add_completion=False, no_args_is_help=True)

USAGE_ERROR = 2
"""Exit status of a usage or spec error."""

FORCE_HELP = (
    "Overwrite an input of the conversion, such as the Markdown source, if an output names it."
)


def _fail(error: Exception, code: int) -> typer.Exit:
    """Print an error on the standard error and return the exit to raise."""
    typer.echo(f"metaplasmos: error: {error}", err=True)
    return typer.Exit(code=code)


def _print_version(value: bool) -> None:
    """Print the package version and exit, when the option ``--version`` is given."""
    if value:
        typer.echo(__version__)
        raise typer.Exit()


# The option is eager: click runs its callback while it parses the options, before the
# group checks for a command, so that the option works alone.
@app.callback()
def main_callback(
    _version: bool = typer.Option(
        False,
        "--version",
        "-v",
        callback=_print_version,
        is_eager=True,
        help="Show the package version and exit.",
    )
) -> None:
    """Convert Markdown documents to LaTeX."""


@app.command("info")
def cli_info() -> None:
    """Display package version and platform information."""
    typer.echo(pkg_info())


@app.command()
def convert(
    spec_path: Path = typer.Option(
        ...,
        "--spec",
        "-s",
        exists=True,
        dir_okay=False,
        help="Path to the YAML specification file, whose own paths are relative to its folder.",
    ),
    force: bool = typer.Option(False, "--force", help=FORCE_HELP),
) -> None:
    """
    Convert the documents of a specification, and write each part with each writer of the
    format of its document, into the output folder of the document.

    Arguments
    ---------
    spec_path : Path
        Path to the YAML specification file defining the shared conversion settings and the
        documents with their parts.

    See Also
    --------
    metaplasmos.params.SpecParams
        Class representing the shared settings and the documents extracted from the spec.
    metaplasmos.utils.io.load_yaml_spec
        Function to load and parse the YAML specification file.
    metaplasmos.utils.io.ensure_output_dir
        Function to ensure the output directory exists before writing files.
    metaplasmos.conversion.MarkdownToLaTeXConverter
        Conversion engine used to convert Markdown text to LaTeX format.
    """

    try:
        result = api_convert_spec(spec_path, force=force)
    except (ValueError, yaml.YAMLError, FileNotFoundError) as error:  # a spec or config error
        raise _fail(error, USAGE_ERROR) from error
    except MetaplasmosError as error:
        raise _fail(error, error.exit_code) from error
    for document in result.documents:
        for outputs in document.outputs.values():
            for output in [*outputs.part_outputs, *outputs.auxiliary_outputs]:
                typer.echo(f"[SUCCESS] Generated {output}")
            if outputs.main_output is not None:
                typer.echo(f"[SUCCESS] Generated {outputs.main_output.name}")


@app.command("template-declarations")
def template_declarations(
    template: Path = typer.Argument(
        ...,
        help="Record template, or, with --package, its path inside that package.",
    ),
    package: str | None = typer.Option(
        None, "--package", help="Installed package that holds the template."
    ),
    output_format: str = typer.Option(
        "text", "--format", help="Output format: text, printed as YAML, or json."
    ),
    output_path: Path | None = typer.Option(
        None, "--output", "-o", help="Optional output path. Defaults to stdout."
    ),
) -> None:
    """
    Print the contract, the parameters and the wording slots of a record template, with the
    files that it imports, includes or extends.
    """
    try:
        if output_format not in ("text", "json"):
            raise ValueError(f"--format must be text or json, not {output_format!r}")
        declarations = read_template_declarations(template, package=package).to_dict()
        if output_path is not None:
            located = locate(TemplateSource(path=str(template), package=package), None, "template")
            # The files read hold the template and every file that it loads, named in its folder.
            read = {(located.parent / name).resolve() for name in declarations["files"]}
            if output_path.resolve() in read:
                raise ValueError(
                    f"refusing to overwrite {output_path}, which the template {template} reads"
                )
    except ValueError as error:
        raise _fail(error, USAGE_ERROR) from error
    except MetaplasmosError as error:
        raise _fail(error, error.exit_code) from error
    if output_format == "json":
        written = json.dumps(declarations, indent=2, ensure_ascii=False) + "\n"
    else:
        written = yaml.safe_dump(declarations, sort_keys=False, allow_unicode=True)
    if output_path is None:
        typer.echo(written, nl=False)
        return
    output_path.write_text(written, encoding="utf-8")
    typer.echo(f"[SUCCESS] Wrote the declarations of {template} to {output_path}")


@app.command("convert-file")
def convert_file(
    input_path: Path = typer.Argument(
        ..., exists=True, dir_okay=False, help="Markdown file or YAML record to convert."
    ),
    output_path: Path | None = typer.Option(
        None, "--output", "-o", help="Optional output .tex path. Defaults to stdout."
    ),
    config_path: Path | None = typer.Option(
        None,
        "--config",
        "-c",
        exists=True,
        dir_okay=False,
        help=(
            "Optional YAML settings file, with the blocks read and write of a spec; a "
            "relative template path of read.records resolves against its folder."
        ),
    ),
    anchor_level: int | None = typer.Option(
        None,
        "--anchor",
        "-a",
        help="Markdown heading level read as the top section; overrides the settings file.",
    ),
    force: bool = typer.Option(False, "--force", help=FORCE_HELP),
    to: str = typer.Option(
        "latex", "--to", help="Output format: latex, or markdown for Obsidian Markdown."
    ),
) -> None:
    """
    Convert a single Markdown file or YAML record to LaTeX or Markdown, to stdout or a file.
    """
    try:
        if to not in ("latex", "markdown"):
            raise ValueError(f"--to must be latex or markdown, not {to!r}")
        if output_path is not None and config_path is not None:
            check_overwrites([output_path], [config_path], force)
        config_data = load_yaml_spec(config_path) if config_path else {}
        if config_data is None:
            config_data = {}
        config = ConversionConfig.from_dict(config_data)
        if anchor_level is not None:
            config = config.with_overrides({"read": {"headings": {"anchor_level": anchor_level}}})
        latex_text = api_convert_file(
            input_path,
            output_path,
            config=config,
            force=force,
            to="markdown" if to == "markdown" else "latex",
            base_dir=config_path.resolve().parent if config_path is not None else None,
        )
    except (ValueError, yaml.YAMLError) as error:  # a config error
        raise _fail(error, USAGE_ERROR) from error
    except MetaplasmosError as error:
        raise _fail(error, error.exit_code) from error

    if output_path is None:
        typer.echo(latex_text)
        return

    typer.echo(f"[SUCCESS] Converted {input_path} to {output_path}")
