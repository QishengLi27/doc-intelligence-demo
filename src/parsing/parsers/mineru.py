"""src/parsing/parsers/mineru.py — MinerU (magic-pdf) parser."""

import subprocess
from pathlib import Path

from src.parsing.strategy import (
    ParserExecutionError,
    ParserNotAvailableError,
    ParserStrategy,
)


class MinerUParser(ParserStrategy):
    """Parse PDFs using MinerU (magic-pdf CLI).

    Strengths:
      - Best Chinese table and reading-order preservation
      - Also works well for English documents

    Requires: pip install magic-pdf
    """

    name = "MinerU"
    _TIMEOUT_SECONDS = 120

    def supports(self, filepath: str) -> bool:
        return True  # Primary parser — handles both Chinese and English

    def parse(self, filepath: str) -> str:
        output_dir = Path(filepath).parent.parent / "output"
        output_dir.mkdir(exist_ok=True)

        try:
            result = subprocess.run(
                ["magic-pdf", "-p", filepath, "-o", str(output_dir)],
                capture_output=True, text=True, timeout=self._TIMEOUT_SECONDS,
            )
        except FileNotFoundError:
            raise ParserNotAvailableError(
                "MinerU (magic-pdf) is not installed. "
                "Install it: pip install magic-pdf"
            )
        except subprocess.TimeoutExpired:
            raise ParserExecutionError(
                f"MinerU timed out ({self._TIMEOUT_SECONDS}s) for: {filepath}"
            )

        if result.returncode != 0:
            raise ParserExecutionError(
                f"MinerU exit code {result.returncode}: {result.stderr[:300]}"
            )

        pdf_name = Path(filepath).stem
        md_path = output_dir / pdf_name / f"{pdf_name}.md"
        if not md_path.exists():
            raise ParserExecutionError(
                f"MinerU output not found at: {md_path}"
            )

        return md_path.read_text()
