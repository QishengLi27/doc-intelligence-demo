"""src/parsing/parsers/unstructured.py — Unstructured.io parser."""

from src.parsing.detectors import LanguageDetector
from src.parsing.strategy import (
    ParserExecutionError,
    ParserNotAvailableError,
    ParserStrategy,
)

_lang_detector = LanguageDetector()


class UnstructuredParser(ParserStrategy):
    """Parse PDFs using Unstructured.io library.

    Strengths:
      - Decomposes documents into typed elements (Title, NarrativeText, Table, Image)
      - Best for RAG preprocessing where distinguishing element types matters

    Requires: pip install unstructured
    """

    name = "Unstructured"

    def supports(self, filepath: str) -> bool:
        lang = _lang_detector.detect(filepath)
        return lang == "en"

    def parse(self, filepath: str) -> str:
        try:
            from unstructured.partition.pdf import partition_pdf
        except ImportError:
            raise ParserNotAvailableError(
                "Unstructured is not installed. "
                "Install it: pip install unstructured"
            )

        try:
            elements = partition_pdf(filename=filepath)
        except Exception as e:
            raise ParserExecutionError(f"Unstructured partition failed: {e}")

        return self._elements_to_markdown(elements)

    # ── Private ──────────────────────────────────────────────────────────────

    @staticmethod
    def _elements_to_markdown(elements: list) -> str:
        md_lines = []
        for el in elements:
            category = (
                str(el.category)
                if hasattr(el, "category")
                else str(type(el).__name__)
            )
            handler = _ELEMENT_HANDLERS.get(category)
            if handler:
                md_lines.append(handler(el))
            else:
                md_lines.append(el.text)
            md_lines.append("")
        return "\n".join(md_lines)

    @staticmethod
    def _table_to_markdown(table_element) -> str:
        text = (
            table_element.text
            if hasattr(table_element, "text")
            else str(table_element)
        )
        rows = [r.strip() for r in text.split("\n") if r.strip()]
        if not rows:
            return text
        result = []
        for i, row in enumerate(rows):
            cells = [c.strip() for c in row.split("  ") if c.strip()]
            if not cells:
                continue
            result.append("| " + " | ".join(cells) + " |")
            if i == 0:
                result.append("|" + "|".join(["---"] * len(cells)) + "|")
        return "\n".join(result)

    @staticmethod
    def _image_handler(el) -> str:
        path = ""
        if hasattr(el, "metadata") and el.metadata:
            path = el.metadata.get("image_path", "")
        return f"![image]({path})"


# ── Element Handler Registry ────────────────────────────────────────────────

_ELEMENT_HANDLERS = {
    "Title": lambda el: f"## {el.text}",
    "Header": lambda el: f"### {el.text}",
    "NarrativeText": lambda el: el.text,
    "ListItem": lambda el: f"- {el.text}",
    "Table": UnstructuredParser._table_to_markdown,
    "Image": UnstructuredParser._image_handler,
}
