"""src/reasoning.py — Stage 4: Entities → Semantic Reasoning.

Runs 5 pre-built reasoning queries against extracted entities.
Each query demonstrates a different reasoning pattern.
"""

import os
from dataclasses import dataclass

from openai import OpenAI

from src.extraction import ExtractedEntities, _get_llm, LLM_MODEL


@dataclass
class ReasoningResult:
    question: str
    answer: str
    pattern: str  # summarization / comparison / risk_detection / lifecycle


def reason(entities: ExtractedEntities, sections: list) -> list[ReasoningResult]:
    """Run all reasoning queries against extracted entities."""
    print(f"\n{'='*60}")
    print(f"  Stage 4: Entities → Semantic Reasoning")
    print(f"{'='*60}")

    llm = _get_llm()
    context = entities.model_dump_json(indent=2)

    queries = [
        (
            "What are the total financial obligations?",
            _query_total_obligations,
            "summarization",
        ),
        (
            "What are the risks in this contract?",
            _query_risks,
            "risk_detection",
        ),
        (
            "Who owes what to whom?",
            _query_party_obligations,
            "cross_reference",
        ),
        (
            "Are there any conflicting or unusual clauses?",
            _query_conflicts,
            "comparison",
        ),
        (
            "What is the contract lifecycle?",
            _query_lifecycle,
            "lifecycle",
        ),
    ]

    results = []
    for question, query_fn, pattern in queries:
        print(f"  [{pattern:16s}] {question}")
        answer = query_fn(context, entities, llm)
        results.append(ReasoningResult(question, answer, pattern))

    print(f"  [done] {len(results)} reasoning queries completed")
    return results


def _query_total_obligations(
    context: str, entities: ExtractedEntities, llm: OpenAI
) -> str:
    """Sum all financial obligations and present as a structured summary."""
    if not entities.financial_terms:
        return "No financial terms found in this document."

    prompt = f"""You are a financial analyst. Summarize the total financial obligations from this contract data.

Contract data:
{context}

Answer these questions:
1. What is the total value of all recurring payments?
2. What is the total value of all one-time payments?
3. What are the payment terms (when is each payment due)?
4. Are there any unusual payment structures?

Be specific with amounts and evidence. If any information is missing, say so."""
    return _call_llm(prompt, llm)


def _query_risks(
    context: str, entities: ExtractedEntities, llm: OpenAI
) -> str:
    """Identify and explain risks."""
    if not entities.risks:
        return "No explicit risks identified in this document."

    prompt = f"""You are a legal risk analyst. Analyze the risks in this contract.

Contract data:
{context}

Answer:
1. List each risk, its severity, and what it means in plain language.
2. Are there any missing protections that a typical contract should have?
3. Overall risk assessment: Low / Medium / High — and why.

Cite specific evidence for each risk."""
    return _call_llm(prompt, llm)


def _query_party_obligations(
    context: str, entities: ExtractedEntities, llm: OpenAI
) -> str:
    """Cross-reference obligations with parties."""
    if not entities.obligations:
        return "No specific obligations found."

    prompt = f"""You are a contract analyst. Map out who owes what to whom.

Contract data:
{context}

For each party, list:
- What they must do (obligations)
- By when (deadlines)
- What they're owed (payments they receive)

Present as a clear per-party breakdown."""
    return _call_llm(prompt, llm)


def _query_conflicts(
    context: str, entities: ExtractedEntities, llm: OpenAI
) -> str:
    """Detect potentially conflicting or unusual clauses."""
    prompt = f"""You are a contract reviewer. Flag anything unusual, contradictory, or concerning.

Contract data:
{context}

Check for:
1. Conflicting obligations (e.g., Party A must deliver X by date Y, but Party B must approve X by date Y+30)
2. Unusually short or long payment terms
3. Missing standard clauses (no termination clause, no governing law)
4. Anything else that stands out as non-standard

Be specific and cite evidence."""
    return _call_llm(prompt, llm)


def _query_lifecycle(
    context: str, entities: ExtractedEntities, llm: OpenAI
) -> str:
    """Trace the contract lifecycle from signing to expiry."""
    if not entities.key_dates:
        return "No key dates found in this document."

    prompt = f"""You are a contract manager. Map out the full contract lifecycle.

Contract data:
{context}

Provide:
1. Effective date → Key milestones → Expiry date → Renewal (if any)
2. What happens at each milestone?
3. What actions are needed before expiry (notice period, renewal negotiation)?
4. Are there any auto-renewal clauses?

Present as a timeline."""
    return _call_llm(prompt, llm)


def _call_llm(prompt: str, llm: OpenAI) -> str:
    """Call LLM with the reasoning prompt."""
    try:
        resp = llm.chat.completions.create(
            model=LLM_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=1500,
        )
        return resp.choices[0].message.content.strip()
    except Exception as e:
        return f"Reasoning unavailable: {e}"
