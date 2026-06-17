"""src/extraction.py — Stage 3: Chunks → Structured Entities.

Uses Chain-of-Thought LLM prompting per section type.
Outputs structured JSON with evidence citations.
"""

import json
import os
from dataclasses import dataclass, field, asdict

from openai import OpenAI
from pydantic import BaseModel

from src.ingestion import Section

# ── Data Models ──────────────────────────────────────────────────────────────


class Party(BaseModel):
    name: str
    role: str  # supplier / buyer / signatory
    evidence: str
    confidence: float = 1.0


class FinancialTerm(BaseModel):
    description: str
    amount: float | None = None
    currency: str | None = None
    frequency: str | None = None  # monthly / annually / one-time
    term: str | None = None       # Net 30 / Due on Receipt
    evidence: str = ""
    confidence: float = 1.0


class Obligation(BaseModel):
    party: str
    description: str
    deadline: str | None = None
    evidence: str = ""
    confidence: float = 1.0


class KeyDate(BaseModel):
    date_type: str  # effective / expiry / milestone
    value: str
    evidence: str = ""
    confidence: float = 1.0


class Risk(BaseModel):
    risk_type: str
    description: str
    severity: str = "medium"  # low / medium / high
    evidence: str = ""
    confidence: float = 1.0


class ExtractedEntities(BaseModel):
    document_type: str = ""
    parties: list[Party] = field(default_factory=list)
    financial_terms: list[FinancialTerm] = field(default_factory=list)
    obligations: list[Obligation] = field(default_factory=list)
    key_dates: list[KeyDate] = field(default_factory=list)
    risks: list[Risk] = field(default_factory=list)

    class Config:
        extra = "forbid"


# ── LLM Client ────────────────────────────────────────────────────────────────


def _get_llm():
    """Create OpenAI-compatible client from environment variables."""
    return OpenAI(
        api_key=os.getenv("LLM_API_KEY", "sk-placeholder"),
        base_url=os.getenv(
            "LLM_API_BASE", "https://api.deepseek.com/v1"
        ),
    )


LLM_MODEL = os.getenv("LLM_MODEL", "deepseek-chat")


# ── CoT Prompts ──────────────────────────────────────────────────────────────


_SECTION_TYPE_PROMPT = """
Classify this document section into ONE type:
- parties: company names, signatories, addresses
- payment: amounts, currencies, payment schedules, fees
- obligations: deliverables, deadlines, responsibilities
- dates: effective dates, expiry dates, milestones
- legal: termination, liability, jurisdiction, governing law
- other: anything else

Section title: {title}
Section content:
{body}

Type:"""

_EXTRACTION_PROMPTS = {
    "parties": """You are a contract analyst. Extract all parties from this section.

Step 1: Read the section and identify every company or person mentioned as a contract party.
Step 2: Determine their role (supplier / buyer / signatory). "甲方" = buyer, "乙方" = supplier.
Step 3: For each party, quote the exact sentence that identifies them.

Section:
{body}

Respond with ONLY a JSON object:
{{"parties": [{{"name": "...", "role": "...", "evidence": "...", "confidence": 0.95}}]}}""",

    "payment": """You are a financial analyst. Extract ALL financial terms from this section.

Step 1: Find every mention of money: amounts, fees, prices, rates.
Step 2: Identify the currency (USD, CNY, EUR) and frequency (monthly, annually, one-time).
Step 3: Identify payment terms: Net 30, Due on Receipt, Installment, etc.
Step 4: For each term, quote the exact sentence as evidence.

Section:
{body}

Respond with ONLY a JSON object:
{{"financial_terms": [{{"description": "...", "amount": 150000, "currency": "USD", "frequency": "monthly", "term": "Net 30", "evidence": "...", "confidence": 0.90}}]}}""",

    "obligations": """You are a contract analyst. Extract ALL obligations and deliverables from this section.

Step 1: Find every sentence that describes something a party MUST do or deliver.
Step 2: Identify WHO is responsible and the DEADLINE if mentioned.
Step 3: For each obligation, quote the exact sentence.

Section:
{body}

Respond with ONLY a JSON object:
{{"obligations": [{{"party": "...", "description": "...", "deadline": "..." or null, "evidence": "...", "confidence": 0.90}}]}}""",

    "dates": """You are a contract analyst. Extract ALL key dates from this section.

Step 1: Find effective dates, expiry dates, renewal dates, and milestones.
Step 2: Classify each date type.
Step 3: Quote the exact sentence.

Section:
{body}

Respond with ONLY a JSON object:
{{"key_dates": [{{"date_type": "effective|expiry|milestone", "value": "YYYY-MM-DD", "evidence": "...", "confidence": 0.95}}]}}""",

    "legal": """You are a legal analyst. Extract risks and legal terms from this section.

Step 1: Identify: penalty clauses, auto-renewal, unlimited liability, liquidated damages, indemnification.
Step 2: For each risk, classify severity (low / medium / high).
Step 3: Quote the exact sentence.

Section:
{body}

Respond with ONLY a JSON object:
{{"risks": [{{"risk_type": "...", "description": "...", "severity": "low|medium|high", "evidence": "...", "confidence": 0.85}}]}}""",
}


# ── Extraction Pipeline ──────────────────────────────────────────────────────


def extract_entities(sections: list[Section]) -> ExtractedEntities:
    """Extract structured entities from all sections.

    For each section: classify section type → apply CoT extraction prompt.
    Results merged into a single ExtractedEntities object.
    """
    print(f"\n{'='*60}")
    print(f"  Stage 3: Chunks → Key Information Extraction (LLM CoT)")
    print(f"{'='*60}")

    llm = _get_llm()
    result = ExtractedEntities()

    for section in sections:
        section_type = _classify_section_type(section, llm)
        print(f"  [{section_type:12s}] {section.title[:50]}")

        if section_type == "other":
            continue

        entities = _extract_from_section(section, section_type, llm)
        _merge(result, entities, section_type)

    _print_extraction_summary(result)
    return result


def _classify_section_type(section: Section, llm: OpenAI) -> str:
    """LLM classifies what type of content this section contains."""
    try:
        resp = llm.chat.completions.create(
            model=LLM_MODEL,
            messages=[{
                "role": "user",
                "content": _SECTION_TYPE_PROMPT.format(
                    title=section.title, body=section.body[:2000]
                ),
            }],
            temperature=0.0,
            max_tokens=20,
        )
        raw = resp.choices[0].message.content.strip().lower()
        valid_types = {"parties", "payment", "obligations", "dates", "legal"}
        for t in valid_types:
            if t in raw:
                return t
        return "other"
    except Exception:
        return "other"


def _extract_from_section(
    section: Section, section_type: str, llm: OpenAI
) -> dict:
    """Run the CoT extraction prompt for this section type."""
    prompt_template = _EXTRACTION_PROMPTS.get(section_type, "")
    if not prompt_template:
        return {}

    try:
        resp = llm.chat.completions.create(
            model=LLM_MODEL,
            messages=[{
                "role": "user",
                "content": prompt_template.format(body=section.body[:3000]),
            }],
            temperature=0.0,
            max_tokens=2000,
        )
        raw = resp.choices[0].message.content.strip()
        # Strip markdown code fences if present
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[1]
            if raw.endswith("```"):
                raw = raw[:-3]
        return json.loads(raw)
    except (json.JSONDecodeError, Exception) as e:
        print(f"  [warn] Extraction failed for {section.title}: {e}")
        return {}


def _merge(result: ExtractedEntities, entities: dict, section_type: str) -> None:
    """Merge extracted entities into the result object."""
    if section_type == "parties":
        for p in entities.get("parties", []):
            result.parties.append(Party(**p))
    elif section_type == "payment":
        for ft in entities.get("financial_terms", []):
            result.financial_terms.append(FinancialTerm(**ft))
    elif section_type == "obligations":
        for o in entities.get("obligations", []):
            result.obligations.append(Obligation(**o))
    elif section_type == "dates":
        for d in entities.get("key_dates", []):
            result.key_dates.append(KeyDate(**d))
    elif section_type == "legal":
        for r in entities.get("risks", []):
            result.risks.append(Risk(**r))


def _print_extraction_summary(result: ExtractedEntities) -> None:
    """Print extraction statistics."""
    print(f"{'─'*60}")
    print(f"  [done] Extracted:")
    print(f"         {len(result.parties)} parties")
    print(f"         {len(result.financial_terms)} financial terms")
    print(f"         {len(result.obligations)} obligations")
    print(f"         {len(result.key_dates)} key dates")
    print(f"         {len(result.risks)} risks identified")
