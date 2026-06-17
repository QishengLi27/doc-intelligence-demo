"""src/parsing/strategy.py — Parser interface and exception hierarchy."""

from abc import ABC, abstractmethod


class ParserStrategy(ABC):
    """Interface for PDF parsers.

    To add a new parser:
      1. Subclass ParserStrategy
      2. Implement parse(), supports(), name
      3. Add it to the ParserRouter's parser list
    """

    @abstractmethod
    def parse(self, filepath: str) -> str:
        """Parse a PDF file and return structured Markdown.

        Args:
            filepath: Absolute or relative path to a PDF file.

        Returns:
            Markdown string with tables, headings, and reading order preserved.

        Raises:
            ParserNotAvailableError: Dependencies not installed.
            ParserExecutionError: Parsing failed for this file.
        """
        ...

    @abstractmethod
    def supports(self, filepath: str) -> bool:
        """Return True if this parser can handle this file.

        Each parser self-reports its capabilities: language, file type,
        layout complexity. Used by ParserRouter for selection.
        """
        ...

    @property
    @abstractmethod
    def name(self) -> str:
        """Human-readable parser name for logging and display."""
        ...


# ── Exception Hierarchy ──────────────────────────────────────────────────────


class ParserError(Exception):
    """Base exception for all parsing errors."""


class ParserNotAvailableError(ParserError):
    """Parser's dependencies (CLI tool, library) are not installed."""


class ParserExecutionError(ParserError):
    """Parser ran but failed for this specific file (bad format, timeout, etc.)."""


class NoParserFoundError(ParserError):
    """No registered parser can handle this file."""
