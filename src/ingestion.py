"""src/ingestion.py — Stage 2: Markdown → Semantic Chunks.

Splits markdown into sections, then chunks each section
with sentence-window context preservation.
"""

import re


class Section:
    """A document section with heading, body text, and metadata."""

    def __init__(self, level: int, title: str, body: str, page: int = 0):
        self.level = level
        self.title = title
        self.body = body
        self.page = page
        self.chunks: list = []  # populated by chunk_section()

    @property
    def has_table(self) -> bool:
        return "|" in self.body and "---" in self.body

    @property
    def chunk_count(self) -> int:
        return max(1, len(self.body) // 400)


class Chunk:
    """A semantic chunk with window context metadata."""

    def __init__(
        self, text: str, section_title: str, chunk_index: int,
        has_table: bool = False, window_before: str = "",
        window_after: str = "",
    ):
        self.text = text
        self.metadata = {
            "section_title": section_title,
            "chunk_index": chunk_index,
            "has_table": has_table,
        }
        self.window_before = window_before
        self.window_after = window_after

    @property
    def full_context(self) -> str:
        """Return chunk text expanded with sentence windows."""
        parts = []
        if self.window_before:
            parts.append(f"[context before] {self.window_before}")
        parts.append(f"[chunk] {self.text}")
        if self.window_after:
            parts.append(f"[context after] {self.window_after}")
        return "\n".join(parts)


def ingest_markdown(md_text: str) -> list[Section]:
    """Parse Markdown into sections, then chunk each section.

    Returns sections containing chunked text with window context.
    """
    print(f"\n{'='*60}")
    print(f"  Stage 2: Markdown → Semantic Chunks")
    print(f"{'='*60}")

    sections = _parse_sections(md_text)
    total_chunks = sum(s.chunk_count for s in sections)
    table_sections = sum(1 for s in sections if s.has_table)
    print(f"  [done] {len(sections)} sections → ~{total_chunks} chunks")
    print(f"         {table_sections} sections contain tables")
    return sections


def _parse_sections(md_text: str) -> list[Section]:
    """Split Markdown into sections by heading markers."""
    sections = []
    current_title = "Document Header"
    current_level = 0
    current_lines = []

    for line in md_text.split("\n"):
        heading_match = re.match(r"^(#{1,6})\s+(.+)", line)
        if heading_match:
            # Save previous section
            if current_lines:
                body = "\n".join(current_lines).strip()
                if body:
                    sections.append(
                        Section(current_level, current_title, body)
                    )
            # Start new section
            current_level = len(heading_match.group(1))
            current_title = heading_match.group(2).strip()
            current_lines = []
        else:
            current_lines.append(line)

    # Save last section
    if current_lines:
        body = "\n".join(current_lines).strip()
        if body:
            sections.append(Section(current_level, current_title, body))

    return sections


def chunk_section(
    section: Section, window_size: int = 5, window_overlap: int = 1
) -> list[Chunk]:
    """Chunk a section into sentence-window chunks.

    Args:
        section: The section to chunk.
        window_size: Number of sentences per chunk.
        window_overlap: Overlap between adjacent chunks (in sentences).
    """
    sentences = _split_sentences(section.body)
    if not sentences:
        return [Chunk(section.body, section.title, 0, section.has_table)]

    chunks = []
    i = 0
    while i < len(sentences):
        chunk_text = " ".join(sentences[i : i + window_size])
        window_before = (
            " ".join(sentences[max(0, i - window_size) : i])
            if i > 0 else ""
        )
        window_after = (
            " ".join(sentences[i + window_size : i + window_size * 2])
            if i + window_size < len(sentences) else ""
        )
        chunks.append(
            Chunk(
                text=chunk_text,
                section_title=section.title,
                chunk_index=len(chunks),
                has_table=section.has_table,
                window_before=window_before,
                window_after=window_after,
            )
        )
        i += window_size - window_overlap
        if i >= len(sentences):
            break

    return chunks


def _split_sentences(text: str) -> list[str]:
    """Simple sentence splitter. Handles Chinese and English periods."""
    # Split on sentence-ending punctuation, keeping the delimiter
    parts = re.split(r"(?<=[。！？.!?\n])\s*", text)
    return [p.strip() for p in parts if p.strip()]
