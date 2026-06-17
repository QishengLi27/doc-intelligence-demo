"""src/parsing/router.py — ParserRouter: selects and executes parsers."""

from pathlib import Path

from src.parsing.strategy import (
    NoParserFoundError,
    ParserExecutionError,
    ParserNotAvailableError,
    ParserStrategy,
)
from src.parsing.utils import print_stats


class ParserRouter:
    """Selects and executes the right parser for a given file.

    Tries parsers in priority order. The first parser whose supports()
    returns True gets to parse. On failure, automatically falls back
    to the next parser in the chain.

    Usage:
        router = ParserRouter([
            MinerUParser(),
            UnstructuredParser(),
            PyMuPDFParser(),
        ])
        markdown = router.parse("contract.pdf")
    """

    def __init__(self, parsers: list[ParserStrategy]):
        if not parsers:
            raise ValueError("At least one parser is required")
        self._parsers = parsers

    @property
    def registered_parsers(self) -> list[str]:
        return [p.name for p in self._parsers]

    def parse(self, filepath: str) -> str:
        filepath = str(Path(filepath).resolve())
        if not Path(filepath).exists():
            raise FileNotFoundError(f"PDF not found: {filepath}")

        self._print_header(filepath)

        errors: list[str] = []
        for parser in self._parsers:
            if not parser.supports(filepath):
                print(f"  [skip] {parser.name} — not suitable for this file")
                continue

            try:
                print(f"  [parse] Trying {parser.name}...")
                text = parser.parse(filepath)
            except ParserNotAvailableError as e:
                print(f"  [warn] {parser.name} unavailable: {e}")
                errors.append(str(e))
                continue
            except ParserExecutionError as e:
                print(f"  [warn] {parser.name} failed: {e}")
                errors.append(str(e))
                continue

            print_stats(text, parser.name)
            return text

        raise NoParserFoundError(
            f"No parser could handle '{filepath}'. Errors:\n"
            + "\n".join(f"  - {e}" for e in errors)
        )

    @staticmethod
    def _print_header(filepath: str) -> None:
        print(f"\n{'='*60}")
        print(f"  Stage 1: PDF → Structured Markdown")
        print(f"  File: {Path(filepath).name}")
        print(f"{'='*60}")
