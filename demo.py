#!/usr/bin/env python3
"""Document Intelligence Demo — One-command pipeline.

Usage:
    python demo.py sample/contract.pdf

Stages:
    1. PDF → Structured Markdown (layout-preserving parsing)
    2. Markdown → Semantic Chunks (sentence-window chunking)
    3. Chunks → Key Information Extraction (LLM CoT)
    4. Entities → Semantic Reasoning (5 built-in queries)

Output:
    - Terminal: Rich formatted report
    - output/{name}_markdown.md
    - output/{name}_entities.json
    - output/{name}_reasoning.txt
    - output/{name}_report.html (self-contained, side-by-side)
"""

import json
import os
import sys
from pathlib import Path

# Load environment variables from .env before importing project modules
from dotenv import load_dotenv

load_dotenv()

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from src.parsing import get_parser_router  # Strategy Pattern — add parsers in src/parsing/parsers/
from src.ingestion import ingest_markdown, chunk_section
from src.extraction import extract_entities, ExtractedEntities
from src.reasoning import reason
from src.display import print_terminal_report, generate_html_report


def main(pdf_path: str) -> None:
    """Run the full document intelligence pipeline."""
    pdf_path = str(Path(pdf_path).resolve())
    if not Path(pdf_path).exists():
        print(f"Error: PDF not found: {pdf_path}")
        sys.exit(1)

    print(f"\n{'█'*60}")
    print(f"  Document Intelligence Demo")
    print(f"  {'█'*60}")

    # Stage 1: PDF → Structured Markdown
    router = get_parser_router()
    markdown_text = router.parse(pdf_path)

    # Save intermediate output
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)
    stem = Path(pdf_path).stem
    (output_dir / f"{stem}_markdown.md").write_text(markdown_text)

    # Stage 2: Markdown → Semantic Chunks
    sections = ingest_markdown(markdown_text)
    # Chunk each section (needed for RAG context, used in Stage 3-4)
    for section in sections:
        section.chunks = chunk_section(section)

    # Stage 3: Chunks → Key Information Extraction
    entities = extract_entities(sections)
    entities_path = output_dir / f"{stem}_entities.json"
    entities_path.write_text(
        json.dumps(
            json.loads(entities.model_dump_json()), indent=2, ensure_ascii=False
        )
    )
    print(f"  [save] Entities → {entities_path}")

    # Stage 4: Entities → Semantic Reasoning
    reasoning_results = reason(entities, sections)
    reasoning_path = output_dir / f"{stem}_reasoning.txt"
    reasoning_text = "\n\n".join(
        f"Q: {r.question}\nA: {r.answer}" for r in reasoning_results
    )
    reasoning_path.write_text(reasoning_text)
    print(f"  [save] Reasoning → {reasoning_path}")

    # Display
    print_terminal_report(markdown_text, entities, reasoning_results, stem)
    report_path = generate_html_report(
        markdown_text, entities, reasoning_results, pdf_path, "output"
    )

    print(f"\n{'█'*60}")
    print(f"  Pipeline complete!")
    print(f"  Markdown:  output/{stem}_markdown.md")
    print(f"  Entities:  output/{stem}_entities.json")
    print(f"  Reasoning: output/{stem}_reasoning.txt")
    print(f"  Report:    {report_path}")
    print(f"{'█'*60}\n")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python demo.py <pdf_path>")
        print("Example: python demo.py sample/contract.pdf")
        sys.exit(1)
    main(sys.argv[1])
