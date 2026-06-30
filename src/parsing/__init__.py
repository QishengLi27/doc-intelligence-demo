"""src/parsing/ — Extensible PDF parsing with Strategy Pattern.

Public API:
    get_parser_router() → ParserRouter
    ParserStrategy        — ABC for implementing new parsers
    ParserRouter          — tries parsers in priority order with fallback

To add a parser:
    1. Create src/parsing/parsers/myparser.py
    2. Subclass ParserStrategy, implement parse() + supports() + name
    3. Register in parsers/__init__.py
    4. Add to the default parser list in get_parser_router() below
"""

from src.parsing.parsers import MinerUParser, PyMuPDFParser, RapidOCRParser, UnstructuredParser
from src.parsing.router import ParserRouter
from src.parsing.strategy import (
    NoParserFoundError,
    ParserError,
    ParserExecutionError,
    ParserNotAvailableError,
    ParserStrategy,
)

__all__ = [
    "ParserStrategy",
    "ParserRouter",
    "ParserError",
    "ParserNotAvailableError",
    "ParserExecutionError",
    "NoParserFoundError",
    "get_parser_router",
]


def get_parser_router(
    parsers: list[ParserStrategy] | None = None,
) -> ParserRouter:
    """Create a ParserRouter with sensible defaults.

    Default priority: MinerU → Unstructured → PyMuPDF (fallback).

    For custom parsers:
        router = get_parser_router(
            parsers=[MyParser(), MinerUParser(), PyMuPDFParser()]
        )
    """
    if parsers is None:
        parsers = [
            RapidOCRParser(),
            MinerUParser(),
            UnstructuredParser(),
            PyMuPDFParser(),
        ]
    return ParserRouter(parsers)
