"""src/display.py — Rich terminal display + HTML report generation."""

import json
from datetime import datetime
from pathlib import Path

from src.extraction import ExtractedEntities
from src.reasoning import ReasoningResult


def print_terminal_report(
    markdown_text: str,
    entities: ExtractedEntities,
    reasoning_results: list[ReasoningResult],
    pdf_name: str,
) -> None:
    """Print a formatted terminal report."""
    try:
        from rich.console import Console
        from rich.panel import Panel
        from rich.table import Table
        from rich.markdown import Markdown

        console = Console()
        console.print(Panel.fit(
            f"[bold cyan]Document Intelligence Report[/]\n"
            f"[dim]{pdf_name} — {datetime.now():%Y-%m-%d %H:%M}[/]",
            border_style="cyan",
        ))

        # Entities
        if entities.parties:
            t = Table(title="Parties", title_style="bold green")
            t.add_column("Name"); t.add_column("Role"); t.add_column("Evidence")
            for p in entities.parties:
                t.add_row(p.name, p.role, p.evidence[:80])
            console.print(t)

        if entities.financial_terms:
            t = Table(title="Financial Terms", title_style="bold yellow")
            t.add_column("Description"); t.add_column("Amount"); t.add_column("Term")
            for ft in entities.financial_terms:
                amt = f"{ft.currency or ''} {ft.amount or '?'}"
                t.add_row(ft.description, amt, ft.term or "-")
            console.print(t)

        if entities.key_dates:
            t = Table(title="Key Dates", title_style="bold blue")
            t.add_column("Type"); t.add_column("Value")
            for d in entities.key_dates:
                t.add_row(d.date_type, d.value)
            console.print(t)

        if entities.risks:
            t = Table(title="Risks", title_style="bold red")
            t.add_column("Risk"); t.add_column("Severity")
            for r in entities.risks:
                sev_color = {"low": "green", "medium": "yellow", "high": "red"}
                t.add_row(r.description, f"[{sev_color.get(r.severity, 'white')}]{r.severity}[/]")
            console.print(t)

        # Reasoning
        for i, r in enumerate(reasoning_results, 1):
            console.print(Panel(
                r.answer,
                title=f"[bold]{i}. {r.question}[/]",
                border_style="cyan",
            ))
    except ImportError:
        _print_plain(entities, reasoning_results, pdf_name)


def _print_plain(
    entities: ExtractedEntities,
    results: list[ReasoningResult],
    pdf_name: str,
) -> None:
    """Plain text fallback when Rich is not installed."""
    print(f"\n{'='*60}")
    print(f"  Document Intelligence Report: {pdf_name}")
    print(f"{'='*60}")
    print(f"\nEntities extracted: {entities.model_dump_json(indent=2)}")
    for r in results:
        print(f"\n── {r.question} ──")
        print(r.answer)


def generate_html_report(
    markdown_text: str,
    entities: ExtractedEntities,
    reasoning_results: list[ReasoningResult],
    pdf_path: str,
    output_dir: str,
) -> str:
    """Generate a self-contained HTML report with side-by-side views."""
    output_dir = Path(output_dir)
    output_dir.mkdir(exist_ok=True)
    report_path = output_dir / f"{Path(pdf_path).stem}_report.html"

    entities_json = json.dumps(
        json.loads(entities.model_dump_json()), indent=2
    )

    reasoning_html = ""
    for r in reasoning_results:
        reasoning_html += f"""
        <div class="reasoning-item">
          <h3>{r.question} <span class="pattern-tag">{r.pattern}</span></h3>
          <div class="reasoning-answer">{r.answer.replace(chr(10), '<br>')}</div>
        </div>"""

    entities_html = ""
    if entities.parties:
        entities_html += "<h4>Parties</h4><ul>"
        for p in entities.parties:
            entities_html += f"<li><b>{p.name}</b> — {p.role} <span class='evidence'>[{p.evidence[:60]}]</span></li>"
        entities_html += "</ul>"
    if entities.financial_terms:
        entities_html += "<h4>Financial Terms</h4><ul>"
        for ft in entities.financial_terms:
            amt = f"{ft.currency or ''} {ft.amount or '?'}"
            entities_html += f"<li><b>{ft.description}</b>: {amt} ({ft.frequency or 'N/A'}, {ft.term or 'N/A'})</li>"
        entities_html += "</ul>"
    if entities.obligations:
        entities_html += "<h4>Obligations</h4><ul>"
        for o in entities.obligations:
            entities_html += f"<li><b>{o.party}</b>: {o.description}</li>"
        entities_html += "</ul>"
    if entities.risks:
        entities_html += "<h4>Risks</h4><ul>"
        for r in entities.risks:
            sev = r.severity.upper()
            entities_html += f"<li><span class='risk-{r.severity}'>{sev}</span> {r.description}</li>"
        entities_html += "</ul>"

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Doc Intelligence — {Path(pdf_path).stem}</title>
<style>
  body {{ font-family:-apple-system,system-ui,sans-serif; background:#0f172a; color:#e2e8f0; margin:0; padding:1rem; }}
  h1 {{ color:#38bdf8; margin-bottom:0; }}
  .meta {{ color:#64748b; font-size:0.85rem; margin-bottom:2rem; }}
  .grid {{ display:grid; grid-template-columns:1fr 1fr; gap:1.5rem; }}
  @media(max-width:900px){{ .grid {{ grid-template-columns:1fr; }} }}
  .col {{ background:#1e293b; border-radius:12px; padding:1.5rem; border:1px solid #334155; }}
  .col h2 {{ color:#38bdf8; border-bottom:1px solid #334155; padding-bottom:0.5rem; margin-top:0; }}
  .col h3 {{ color:#38bdf8; margin:1.2rem 0 0.5rem; }}
  .col h4 {{ color:#94a3b8; margin:0.8rem 0 0.3rem; }}
  .col ul {{ margin:0.3rem 0; padding-left:1.2rem; }}
  .col li {{ margin:0.2rem 0; font-size:0.9rem; color:#cbd5e1; }}
  .reasoning-item {{ background:#0f172a; padding:1rem; border-radius:8px; margin:0.8rem 0; border-left:3px solid #38bdf8; }}
  .reasoning-answer {{ color:#cbd5e1; font-size:0.9rem; line-height:1.6; }}
  .pattern-tag {{ font-size:0.7rem; background:#1e40af; color:#93c5fd; padding:0.1rem 0.4rem; border-radius:3px; }}
  .evidence {{ color:#64748b; font-size:0.75rem; }}
  .risk-low {{ background:#065f46; color:#6ee7b7; padding:0.1rem 0.4rem; border-radius:3px; font-size:0.7rem; font-weight:600; }}
  .risk-medium {{ background:#78350f; color:#fcd34d; padding:0.1rem 0.4rem; border-radius:3px; font-size:0.7rem; font-weight:600; }}
  .risk-high {{ background:#881337; color:#fda4af; padding:0.1rem 0.4rem; border-radius:3px; font-size:0.7rem; font-weight:600; }}
  pre {{ background:#0f172a; padding:1rem; border-radius:8px; overflow-x:auto; font-size:0.8rem; color:#e2e8f0; }}
</style>
</head>
<body>
<h1>📄 Document Intelligence Report</h1>
<p class="meta">{Path(pdf_path).name} — {datetime.now():%Y-%m-%d %H:%M}</p>
<div class="grid">
  <div class="col" style="grid-row:span 2;">
    <h2>📝 Structured Markdown</h2>
    <pre>{_escape_html(markdown_text[:8000])}</pre>
  </div>
  <div class="col">
    <h2>🔍 Extracted Entities</h2>
    {entities_html}
    <h3>📋 Raw JSON</h3>
    <pre>{_escape_html(entities_json)}</pre>
  </div>
  <div class="col">
    <h2>🧠 Semantic Reasoning</h2>
    {reasoning_html}
  </div>
</div>
</body>
</html>"""

    report_path.write_text(html)
    print(f"\n  [report] HTML report saved to: {report_path}")
    return str(report_path)


def _escape_html(text: str) -> str:
    """Escape HTML entities."""
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
