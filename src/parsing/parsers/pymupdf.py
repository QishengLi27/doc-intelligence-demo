"""src/parsing/parsers/pymupdf.py — PyMuPDF fallback parser."""

from src.parsing.strategy import ParserNotAvailableError, ParserStrategy


class PyMuPDFParser(ParserStrategy):
    """Last-resort fallback using PyMuPDF (fitz).

    Strengths:
      - Always available (lightweight dependency)
      - Extracts text from any readable PDF
      - No table or layout preservation

    Requires: pip install PyMuPDF (bundled with magic-pdf)
    """

    name = "PyMuPDF (fallback)"

    def supports(self, filepath: str) -> bool:
        return True  # Universal fallback

    def parse(self, filepath: str) -> str:
        try:
            import fitz
        except ImportError:
            raise ParserNotAvailableError(
                "PyMuPDF is not installed. Install it: pip install PyMuPDF"
            )

        pages = []
        with fitz.open(filepath) as doc:
            for page in doc:
                md = page.get_text("markdown")
                pages.append(md if md.strip() else page.get_text("text"))

        return "\n\n".join(pages)
