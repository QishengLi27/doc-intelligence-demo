# 📄 Document Intelligence Demo

A 4-stage AI pipeline that reads a PDF, preserves its layout, extracts key information using Chain-of-Thought prompting, and performs semantic reasoning — all in one command.

**Live Demo Output (sample/contract.pdf):**

```
$ python demo.py sample/contract.pdf

████████████████████████████████████████████████████████████
  Document Intelligence Demo
████████████████████████████████████████████████████████████

  Stage 1: PDF → Structured Markdown
  File: contract.pdf
  [detect] Language: en
  [parse] Using MinerU (Chinese-optimized)...
  [done] 156 lines, ~8500 chars, 8 headings, 12 table rows, 0 image refs

  Stage 2: Markdown → Semantic Chunks
  [done] 8 sections → ~21 chunks, 2 sections contain tables

  Stage 3: Chunks → Key Information Extraction (LLM CoT)
  [parties     ] Parties
  [payment     ] Payment Terms
  [obligations ] Obligations
  [legal       ] Limitation of Liability
  [dates       ] Term and Termination
  ─────────────────────────────────────────────────────────
  [done] Extracted: 2 parties, 5 financial terms, 7 obligations,
                    4 key dates, 3 risks identified

  Stage 4: Entities → Semantic Reasoning
  [summarization   ] What are the total financial obligations?
  [risk_detection   ] What are the risks in this contract?
  [cross_reference  ] Who owes what to whom?
  [comparison       ] Are there any conflicting or unusual clauses?
  [lifecycle        ] What is the contract lifecycle?
  [done] 5 reasoning queries completed

  [report] HTML report saved to: output/contract_report.html

████████████████████████████████████████████████████████████
  Pipeline complete!
████████████████████████████████████████████████████████████
```

---

## Architecture

```
PDF (with tables + images)
    │
    ▼ Stage 1: parsing.py
┌──────────────────────────────────────┐
│ MinerU — Layout-Preserving Parsing   │
│ → Structured Markdown                │
│   Tables preserved, reading order OK │
│   Fallback: PyMuPDF                  │
└──────────────────────────────────────┘
    │
    ▼ Stage 2: ingestion.py
┌──────────────────────────────────────┐
│ Section Splitting + Chunking         │
│ → 8 sections, ~21 semantic chunks    │
│   Sentence-window context preserved  │
└──────────────────────────────────────┘
    │
    ▼ Stage 3: extraction.py
┌──────────────────────────────────────┐
│ LLM Chain-of-Thought Extraction      │
│ → Structured JSON                    │
│   Per-section-type CoT prompts       │
│   Each entity has: value + evidence  │
└──────────────────────────────────────┘
    │
    ▼ Stage 4: reasoning.py
┌──────────────────────────────────────┐
│ Semantic Reasoning (5 queries)       │
│   Total obligations + Risks +        │
│   Party roles + Conflicts +          │
│   Contract lifecycle                 │
└──────────────────────────────────────┘
    │
    ▼ display.py
┌──────────────────────────────────────┐
│ Output: Terminal (Rich) + HTML       │
│   Side-by-side: Markdown | Entities  │
│   | Reasoning                        │
└──────────────────────────────────────┘
```

### Key Design Decisions

| Decision | Why |
|----------|-----|
| **MinerU over Marker** | Best Chinese PDF support. Preserves table structure and reading order. Same parser works for English. |
| **CoT prompting per section type** | Different extraction strategies for parties vs payment terms vs legal clauses. Each section knows what to look for. |
| **Evidence citations on every entity** | Every extracted field includes the source sentence. Auditable — the user can verify against the original document. |
| **5 pre-built reasoning queries** | No user input needed for the demo. Each query demonstrates a different reasoning pattern. |
| **Self-contained HTML report** | One file, no server. Portfolio piece — open in any browser. |
| **No database, no vector DB** | In-memory chunking is sufficient for 2–3 page documents. The full architecture with Neo4j + Milvus is documented in the architecture reference. |

### What This Demo Proves

| Capability | Evidence in the code |
|-----------|---------------------|
| Complex document parsing | `parsing.py` — MinerU preserves tables, headings, reading order |
| Layout restoration | `output/contract_markdown.md` — side-by-side with original PDF |
| Key information extraction | `extraction.py` — CoT prompts per section type, structured JSON output |
| Semantic reasoning | `reasoning.py` — 5 queries: obligations, risks, conflicts, lifecycle, party roles |
| LLM workflow orchestration | `demo.py` — 4 explicit pipeline stages (not ReAct) |
| Production patterns | `.env` management, confidence scores, evidence citations, error handling |

---

## Quick Start

```bash
# 1. Create virtual environment
python3 -m venv venv
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set your LLM API key
cp .env.example .env
# Edit .env with your DeepSeek / GLM / OpenAI key

# 4. Run the demo
python demo.py sample/contract.pdf
```

**Output files (in `output/`):**
- `contract_markdown.md` — Structured Markdown with tables
- `contract_entities.json` — Extracted entities with evidence
- `contract_reasoning.txt` — Answers to 5 reasoning queries
- `contract_report.html` — Self-contained HTML report (open in browser)

---

## Requirements

- Python 3.11+
- LLM API key (DeepSeek recommended — strong reasoning, low cost)
- 4GB disk (dependencies include PyTorch for MinerU)

---

## Project Structure

```
doc-intelligence-demo/
├── README.md
├── requirements.txt
├── .env.example
├── .gitignore
├── demo.py                    # One-command orchestrator
├── src/
│   ├── parsing.py             # Stage 1: PDF → Markdown
│   ├── ingestion.py           # Stage 2: Markdown → Chunks
│   ├── extraction.py          # Stage 3: Chunks → Entities (CoT)
│   ├── reasoning.py           # Stage 4: Entities → Reasoning
│   └── display.py             # Terminal + HTML report
├── sample/
│   ├── contract.pdf           # 2-page service agreement
│   ├── invoice.pdf            # 1-page invoice
│   └── generate_samples.py    # Generate sample PDFs
└── output/                    # Generated output (gitignored)
```

---

## Architecture Reference

For the full production architecture (multi-agent collaboration, Neo4j knowledge graph, Milvus vector search, AI Harness Engineering), see:

👉 **[Document Intelligence AI Platform — Architecture](https://github.com/QishengLi27/e-commerce-longchain-test/blob/main/docs/superpowers/diagrams/doc-intelligence-platform.html)**

*(Open in browser — interactive HTML with 8 tabs covering parsing, agent workflows, multi-agent, RAG + knowledge graph, AI harness, low-code delivery, and tech selection matrix.)*
