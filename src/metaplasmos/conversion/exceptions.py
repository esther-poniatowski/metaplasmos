"""Custom exception hierarchy for metaplasmos conversion errors."""

from __future__ import annotations

from typing import Any


class MetaplasmosError(Exception):
    """Base exception for metaplasmos errors.

    Parameters
    ----------
    message : str
        Human-readable error description.
    **context : Any
        Additional context about the error (line number, content, etc.).

    Attributes
    ----------
    context : dict[str, Any]
        Additional context passed to the exception.
    """

    exit_code: int = 1

    def __init__(self, message: str, **context: Any) -> None:
        self.context = context
        super().__init__(message)


class ConversionError(MetaplasmosError):
    """Raised when conversion fails."""


class SelectionError(ConversionError):
    """Raised when the heading path of a part names no heading, or more than one."""


class RecordError(ConversionError):
    """Raised when a record, its template or the rendering of the record fails."""


class TemplateNotFoundError(RecordError):
    """Raised when the file of a template, an imported file or a file of values is missing."""

    exit_code = 2


class FileFormatError(RecordError):
    """Raised when a file of a format of Metaplasmos, such as a file of values, declares no format
    or another format in its first key ``_schema``, or breaks the structure of its format.

    The exit status is 2, as the workspace command-line conventions fix for a wrong ``_schema``.
    """

    exit_code = 2


class PackageNotFoundError(RecordError):
    """Raised when the package named for a template or a file of values is not installed."""

    exit_code = 3


class OverwriteError(MetaplasmosError):
    """Raised when an output would overwrite an input of the conversion, without ``--force``.

    An input, such as the Markdown source, the spec, the template or a conversion config, is not
    derived by metaplasmos and cannot be regenerated, unlike a generated ``.tex`` file.
    """

    exit_code = 2


class ParsingError(ConversionError):
    """Raised when parsing encounters invalid Markdown syntax.

    Parameters
    ----------
    message : str
        Description of the parsing failure.
    line : int, optional
        Line number where the error occurred.
    content : str, optional
        The problematic content.
    """

    exit_code = 2


class InvalidCodeFenceError(ParsingError):
    """Raised when a code fence is malformed."""

    def __init__(self, line: int, content: str) -> None:
        super().__init__(
            f"Invalid code fence at line {line}: {content!r}",
            line=line,
            content=content,
        )


class InvalidMathBlockError(ParsingError):
    """Raised when a display-math block has no closing delimiter."""

    def __init__(self, line: int, content: str) -> None:
        super().__init__(
            f"Invalid display-math block at line {line}: {content!r}",
            line=line,
            content=content,
        )


class InvalidCalloutError(ParsingError):
    """Raised when a callout header is malformed."""

    def __init__(self, line: int, content: str) -> None:
        super().__init__(
            f"Invalid callout header at line {line}: {content!r}",
            line=line,
            content=content,
        )


class InvalidHeadingError(ParsingError):
    """Raised when a heading line is malformed."""

    def __init__(self, line: int, content: str) -> None:
        super().__init__(
            f"Invalid heading at line {line}: {content!r}",
            line=line,
            content=content,
        )


class InvalidListError(ParsingError):
    """Raised when a list structure is malformed."""

    def __init__(self, line: int, content: str) -> None:
        super().__init__(
            f"Invalid list item at line {line}: {content!r}",
            line=line,
            content=content,
        )


class InvalidImageError(ParsingError):
    """Raised when an image tag is malformed."""

    def __init__(self, line: int, content: str) -> None:
        super().__init__(
            f"Invalid image tag at line {line}: {content!r}",
            line=line,
            content=content,
        )
