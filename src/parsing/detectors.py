"""src/parsing/detectors.py — Document metadata detection utilities."""


class LanguageDetector:
    """Detect document language by sampling text content.

    Not a parser — a shared utility used by parsers to decide
    whether they can handle a file.
    """

    _CJK_START = "一"
    _CJK_END = "鿿"
    _CJK_RATIO_THRESHOLD = 0.1

    def detect(self, filepath: str) -> str:
        """Return 'zh' if >10% CJK characters, 'en' otherwise."""
        try:
            import fitz
            with fitz.open(filepath) as doc:
                text = doc[0].get_text()
        except ImportError:
            return "en"

        if not text:
            return "en"
        cjk_count = sum(1 for ch in text if self._CJK_START <= ch <= self._CJK_END)
        return "zh" if cjk_count > len(text) * self._CJK_RATIO_THRESHOLD else "en"
