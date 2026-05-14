from __future__ import annotations

import asyncio
import uuid
from datetime import datetime
from typing import Any

from models.schemas import LeDocReport, ClauseBreakdown, RiskItem
from services import llm
from services.parser import ParsedDocument


def calculate_risk_score(risk_items: list[RiskItem]) -> int:
    if not risk_items:
        return 40
    w = {"high": 92, "medium": 62, "low": 32}
    avg = sum(w[i.severity] for i in risk_items) / len(risk_items)
    return max(10, min(100, round(avg)))


def get_risk_label(score: int) -> str:
    """Convert numeric risk score to human-readable label"""
    if score <= 25:
        return "Safe to sign"
    elif score <= 50:
        return "Review needed"
    elif score <= 75:
        return "High risk"
    else:
        return "Do not sign"


SUMMARY_PROMPT = """Analyze the legal or medical/property document text below.
Return STRICT JSON ONLY with keys:
"executive_summary" (short plain English overview),
"plain_english_explanation" (longer simplified explanation).

Document text:
---
{text}
"""

RISK_PROMPT = """Identify risk-bearing clauses from the document. Return STRICT JSON ONLY:
{{ "risk_items": [ {{ "clause": "", "risk": "", "severity": "high"|"medium"|"low" }}, ... ] }}
Use at least 3 items if the document has enough substance.

{text}
"""

CLAUSES_PROMPT = """Break down the document into logical sections/clauses with plain explanations.
Return STRICT JSON ONLY: {{ "sections": [ {{ "title": "", "summary": "", "page": null }}, ... ] }}

{text}
"""

MISSING_PROMPT = """Given document type "{doc_type}" and document text below, list provisions that appear missing or unusually thin.
Return STRICT JSON ONLY: {{ "missing_provisions": [ "..."] }}

{text}
"""

QA_PROMPT = """For document type "{doc_type}", list practical questions to ask a qualified {audience}.
Return STRICT JSON ONLY: {{ "suggested_questions": ["..."] }}

{text}
"""

REC_PROMPT = """Based on the document, list concrete next-step recommendations.
Return STRICT JSON ONLY: {{ "recommendations": ["..."] }}

{text}
"""


def _audience_for_doc_type(dt: str) -> str:
    d = (dt or "").lower()
    if "medical" in d or "health" in d:
        return "physician"
    return "lawyer"


def _chunk_for_llm(full_text: str, max_chars: int = 12000) -> str:
    t = full_text.strip()
    if len(t) <= max_chars:
        return t
    head = max_chars // 2
    tail = max_chars // 2
    return (
        t[:head]
        + "\n\n...[middle omitted for limits]...\n\n"
        + t[-tail:]
    )


def _msgs(system: str, user: str) -> list[dict[str, str]]:
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


async def _call_json(system_user: tuple[str, str]) -> dict[str, Any]:
    system, user = system_user

    def _run() -> dict[str, Any]:
        raw = llm.call_with_fallback(_msgs(system, user))
        try:
            return llm.parse_json_maybe(raw)
        except Exception:
            return {"parse_error": True, "raw": raw[:2000]}

    return await asyncio.to_thread(_run)


async def generate_report(parsed: ParsedDocument, document_id: uuid.UUID, document_type: str) -> LeDocReport:
    body = _chunk_for_llm(parsed.raw_text)
    doc_type_safe = document_type or "contract"
    audience = _audience_for_doc_type(doc_type_safe)

    tasks = [
        _call_json(
            ("Respond JSON only.", SUMMARY_PROMPT.format(text=body)),
        ),
        _call_json(
            ("Respond JSON only.", RISK_PROMPT.format(text=body)),
        ),
        _call_json(
            ("Respond JSON only.", CLAUSES_PROMPT.format(text=body)),
        ),
        _call_json(
            (
                "Respond JSON only.",
                MISSING_PROMPT.format(text=body, doc_type=doc_type_safe),
            ),
        ),
        _call_json(
            (
                "Respond JSON only.",
                QA_PROMPT.format(text=body, doc_type=doc_type_safe, audience=audience),
            ),
        ),
        _call_json(
            ("Respond JSON only.", REC_PROMPT.format(text=body)),
        ),
    ]
    sums, risks, clauses, missing, qa, recs = await asyncio.gather(*tasks)

    es = sums.get("executive_summary", "") if isinstance(sums, dict) else ""
    pe = sums.get("plain_english_explanation", "") if isinstance(sums, dict) else ""

    risk_items_raw = []
    if isinstance(risks, dict) and "risk_items" in risks:
        risk_items_raw = risks["risk_items"]
    risk_items: list[RiskItem] = []
    for r in risk_items_raw[:50]:
        if not isinstance(r, dict):
            continue
        severity = r.get("severity", "low")
        if severity not in ("high", "medium", "low"):
            severity = "medium"
        try:
            risk_items.append(
                RiskItem(
                    clause=str(r.get("clause", "") or "")[:1200],
                    risk=str(r.get("risk", "") or "")[:2000],
                    severity=severity,
                )
            )
        except Exception:
            continue

    sections_raw: list[dict] = []
    if isinstance(clauses, dict) and "sections" in clauses:
        sections_raw = clauses["sections"]
    clause_breakdown: list[ClauseBreakdown] = []
    for s in sections_raw[:100]:
        if not isinstance(s, dict):
            continue
        page_val = s.get("page")
        page_int = None
        if page_val is not None:
            try:
                page_int = int(page_val)
            except (ValueError, TypeError):
                pass
        clause_breakdown.append(
            ClauseBreakdown(
                title=str(s.get("title", "Section")),
                summary=str(s.get("summary", "") or "")[:16000],
                page=page_int,
            )
        )

    missing_list: list[str] = []
    if isinstance(missing, dict) and "missing_provisions" in missing:
        missing_list = [str(x) for x in missing["missing_provisions"][:80]]

    qa_list: list[str] = []
    if isinstance(qa, dict) and "suggested_questions" in qa:
        qa_list = [str(x) for x in qa["suggested_questions"][:50]]

    recommendations: list[str] = []
    if isinstance(recs, dict) and "recommendations" in recs:
        recommendations = [str(x) for x in recs["recommendations"][:60]]

    score = calculate_risk_score(risk_items)
    risk_label = get_risk_label(score)

    rep = LeDocReport(
        document_id=str(document_id),
        document_type=doc_type_safe,
        executive_summary=es[:8000],
        plain_english_explanation=pe[:16000],
        risk_score=score,
        risk_label=risk_label,
        risk_analysis=risk_items or [],
        clause_breakdown=clause_breakdown,
        missing_provisions=missing_list,
        recommendations=recommendations,
        suggested_questions=qa_list,
        generated_at=datetime.utcnow(),
    )
    return rep
