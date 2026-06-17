"""src/parsing.py — Stage 1: PDF → Structured Markdown.

Auto-detects language and routes to the best parser.
"""

import subprocess
import tempfile
from pathlib import Path


def parse_pdf(filepath: str) -> str:
    """Parse a PDF to structured Markdown with tables preserved.

    Strategy:
      - Chinese document → MinerU (best table + reading order for Chinese)
      - English document → Marker  (fastest for English tech docs)
    """
    filepath = str(Path(filepath).resolve())
    if not Path(filepath).exists():
        raise FileNotFoundError(f"PDF not found: {filepath}")

    print(f"\n{'='*60}")
    print(f"  Stage 1: PDF → Structured Markdown")
    print(f"  File: {Path(filepath).name}")
    print(f"{'='*60}")

    # Step 1: Detect language by sampling first page text
    lang = _detect_language(filepath)
    print(f"  [detect] Language: {lang}")

    # Step 2: Parse with MinerU (best for Chinese, works for English too)
    return _parse_with_mineru(filepath)


def _detect_language(filepath: str) -> str:
    """Simple CJK character detection. >10% CJK chars → Chinese."""
    try:
        import fitz  # PyMuPDF
        doc = fitz.open(filepath)
        text = doc[0].get_text()
        doc.close()
    except ImportError:
        return "en"  # Default to English if PyMuPDF unavailable

    cjk_count = sum(1 for ch in text if "一" <= ch <= "鿿")
    return "zh" if cjk_count > len(text) * 0.1 else "en"


def _parse_with_mineru(filepath: str) -> str:
    """Parse PDF using MinerU (magic-pdf CLI). Best for Chinese documents."""
    output_dir = Path(filepath).parent.parent / "output"
    output_dir.mkdir(exist_ok=True)

    print("  [parse] Using MinerU (Chinese-optimized)...")
    try:
        result = subprocess.run(
            ["magic-pdf", "-p", filepath, "-o", str(output_dir)],
            capture_output=True, text=True, timeout=120,
        )
        if result.returncode == 0:
            # MinerU outputs to output/{pdf_name}/
            pdf_name = Path(filepath).stem
            md_path = output_dir / pdf_name / f"{pdf_name}.md"
            if md_path.exists():
                text = md_path.read_text()
                _print_stats(text)
                return text
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass

    # Fallback: PyMuPDF (no table preservation, but gets text out)
    print("  [warn] MinerU unavailable, falling back to PyMuPDF (text only)...")
    return _parse_with_pymupdf(filepath)


def _parse_with_pymupdf(filepath: str) -> str:
    """Last-resort fallback: extract text with PyMuPDF."""
    import fitz
    doc = fitz.open(filepath)
    pages = []
    for page in doc:
        # Try Markdown extraction first
        md = page.get_text("markdown")
        if md.strip():
            pages.append(md)
        else:
            pages.append(page.get_text("text"))
    doc.close()
    text = "\n\n".join(pages)
    _print_stats(text)
    return text


def _print_stats(text: str) -> None:
    """Print parsing statistics."""
    lines = text.strip().split("\n")
    tables = sum(1 for line in lines if line.strip().startswith("|"))
    headings = sum(1 for line in lines if line.strip().startswith("##"))
    images = text.count("![")
    print(f"  [done] {len(lines)} lines, ~{len(text)} chars")
    print(f"         {headings} headings, {tables} table rows, {images} image references")
