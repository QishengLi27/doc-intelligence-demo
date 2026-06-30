"""src/parsing/parsers/docling.py — RapidOCR-based parser for scanned PDFs."""

import numpy as np

from src.parsing.strategy import (
    ParserExecutionError,
    ParserNotAvailableError,
    ParserStrategy,
)


class RapidOCRParser(ParserStrategy):
    """Parse image-based / scanned PDFs using RapidOCR + PyMuPDF.

    Strengths:
      - OCR for scanned/image-based PDFs (no text layer required)
      - Bilingual Chinese + English recognition
      - ONNX-based — no GPU needed, fast on CPU
      - Already installed (dependency of docling)

    For text-based PDFs the text is extracted directly without OCR.
    """

    name = "RapidOCR"

    _RENDER_DPI = 200

    def supports(self, filepath: str) -> bool:
        return True  # Universal — handles scanned + text, Chinese + English

    def parse(self, filepath: str) -> str:
        try:
            import fitz
        except ImportError:
            raise ParserNotAvailableError(
                "PyMuPDF is not installed. Install it: pip install PyMuPDF"
            )

        try:
            from rapidocr import RapidOCR
        except ImportError:
            raise ParserNotAvailableError(
                "RapidOCR is not installed. "
                "Install it: pip install rapidocr"
            )

        try:
            ocr = RapidOCR()
            doc = fitz.open(filepath)
            pages_md = []

            for page_num, page in enumerate(doc, start=1):
                # Try direct text extraction first (faster, preserves layout)
                text = page.get_text("text").strip()
                if text:
                    pages_md.append(text)
                    continue

                # No text layer — render page to image and OCR
                mat = fitz.Matrix(
                    self._RENDER_DPI / 72, self._RENDER_DPI / 72
                )
                pix = page.get_pixmap(matrix=mat)
                img = np.frombuffer(
                    pix.samples, dtype=np.uint8
                ).reshape(pix.height, pix.width, pix.n)

                result = ocr(img)
                if not result.txts:
                    pages_md.append("")
                    continue

                # Build markdown: group lines by vertical position
                page_md = self._boxes_to_markdown(result)
                pages_md.append(page_md)

            return "\n\n".join(pages_md)

        except Exception as e:
            raise ParserExecutionError(f"RapidOCR parsing failed: {e}")

    # ── Private ──────────────────────────────────────────────────────────

    @staticmethod
    def _boxes_to_markdown(result) -> str:
        """Convert OCR bounding boxes to markdown text.

        Groups text into lines by vertical position (y-coordinate),
        then sorts lines top-to-bottom, left-to-right.
        """
        if not result.txts:
            return ""

        # Pair each text box with (y_center, x_left, text)
        entries = []
        for box, txt in zip(result.boxes, result.txts):
            # box is [[x1,y1], [x2,y2], [x3,y3], [x4,y4]]
            y_center = sum(p[1] for p in box) / 4
            x_left = min(p[0] for p in box)
            entries.append((y_center, x_left, txt))

        # Sort by vertical position, then left-to-right
        entries.sort(key=lambda e: (e[0], e[1]))

        # Group into lines by y-proximity
        line_height_threshold = 15  # pixels at 200 DPI
        lines = []
        current_line = [entries[0]]
        current_y = entries[0][0]

        for entry in entries[1:]:
            if abs(entry[0] - current_y) < line_height_threshold:
                current_line.append(entry)
            else:
                lines.append(sorted(current_line, key=lambda e: e[1]))
                current_line = [entry]
                current_y = entry[0]
        lines.append(sorted(current_line, key=lambda e: e[1]))

        # Join each line's tokens with spaces
        md_lines = [" ".join(e[2] for e in line) for line in lines]
        return "\n".join(md_lines)
