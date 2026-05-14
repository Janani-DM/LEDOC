"""Generate Markdown summary report (assistive; human review required)."""

from __future__ import annotations

import datetime as dt
import uuid
from typing import Any, Dict, List, Optional

from .score import band_for_ats


def build_markdown_report(
    *,
    doc_id: str,
    filename: str,
    user_id: str,
    user_email: str,
    doc_type: str,
    ats: float,
    ats_meta: Dict[str, Any],
    structure: Dict[str, Any],
    suggestions: List[Dict[str, Any]],
    privilege_flag: bool,
) -> str:
    band = band_for_ats(ats)
    ts = dt.datetime.now(dt.timezone.utc).isoformat()
    lines = [
        f"# Legal Document Analyzer — Summary Report",
        f"",
        f"**Report ID:** `{doc_id}`  ",
        f"**Generated (UTC):** {ts}  ",
        f"**Source file:** {filename}  ",
        f"**Uploader:** {user_email} (uid: `{user_id}`)  ",
        f"**Document type (inferred/selected):** {doc_type}  ",
        f"",
        f"> **Assistive output only.** This report does not constitute legal advice. A qualified professional must review before any decision or filing.",
        f"",
        f"## Compliance",
        f"",
        f"- **Privilege flag (metadata):** {'**YES** — handle under your privilege protocol.' if privilege_flag else 'Not flagged (automated heuristics only).'}",
        f"- **EU AI Act / governance:** This system is intended for use with human-in-the-loop review; retain audit logs as required by your policy.",
        f"",
        f"## ATS-style relevance score",
        f"",
        f"| Metric | Value |",
        f"|--------|-------|",
        f"| **ATS score** | **{ats:.3f}** |",
        f"| **Band** | {band} |",
        f"| Semantic (all-MiniLM) | {ats_meta.get('semantic', {}).get('all_mini', 0):.3f} |",
        f"| Semantic (multi-qa) | {ats_meta.get('semantic', {}).get('multi_qa', 0):.3f} |",
        f"| Keyword component | {ats_meta.get('keyword_score', 0):.3f} |",
        f"",
        f"**Interpretation:** ",
        f"- 0.85–1.00: strong alignment  ",
        f"- 0.65–0.84: moderate  ",
        f"- 0.40–0.64: weak  ",
        f"- <0.40: poor  ",
        f"",
        f"## Extracted context (preview)",
        f"",
        f"```",
        f"{(structure.get('preview') or '')[:1800]}",
        f"```",
        f"",
        f"## Structure hints (machine-assisted)",
        f"",
    ]
    for h in (structure.get("headings_guess") or [])[:12]:
        lines.append(f"- {h}")
    if not (structure.get("headings_guess") or []):
        lines.append("_(no heading-like lines detected in first pass)_")
    lines += [
        f"",
        f"## Section-level suggestions (grounded in source text)",
        f"",
    ]
    if not suggestions:
        lines.append("_No low-alignment sections flagged at current thresholds._")
    for s in suggestions:
        lines.append(f"### {s.get('section', '')} — {s.get('section_title', '')[:80]}")
        lines.append(f"{s.get('suggestion', '')}")
        lines.append("")

    lines += [
        f"---",
        f"**End of report**",
    ]
    return "\n".join(lines)


def new_doc_id() -> str:
    return str(uuid.uuid4())
