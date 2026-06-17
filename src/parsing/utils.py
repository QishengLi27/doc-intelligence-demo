"""src/parsing/utils.py — Shared parsing utilities."""


def print_stats(text: str, parser_name: str) -> None:
    """Print parsing statistics: line count, headings, tables, images."""
    lines = text.strip().split("\n")
    table_rows = sum(1 for line in lines if line.strip().startswith("|"))
    headings = sum(1 for line in lines if line.strip().startswith("##"))
    images = text.count("![")
    print(f"  [done] {parser_name}: {len(lines)} lines, ~{len(text)} chars")
    print(f"         {headings} headings, {table_rows} table rows, "
          f"{images} image references")
