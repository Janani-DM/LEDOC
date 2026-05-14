"""
Grounded, non-hallucinating suggestions: only references extracted sections and scores.
No external legal facts. Optional: inject LLM later with strict JSON schema.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List

from .score import _token_set_overlap, clean_for_scoring, semantic_scores


def split_sections(text: str) -> List[Dict[str, str]]:
    """Split on blank lines and heading-like lines."""
    parts: List[str] = []
    buf: List[str] = []
    for line in text.splitlines():
        if not line.strip():
            if buf:
                parts.append("\n".join(buf).strip())
                buf = []
            continue
        s = line.strip()
        if len(s) < 120 and (s.isupper() or s.endswith(":") or re.match(r"^(\d+[\).]\s+)", s)):
            if buf:
                parts.append("\n".join(buf).strip())
            buf = [line]
        else:
            buf.append(line)
    if buf:
        parts.append("\n".join(buf).strip())
    out = []
    for i, p in enumerate(parts):
        if len(p) < 15:
            continue
        title = p.splitlines()[0][:200]
        out.append({"id": f"section_{i}", "title": title, "body": p})
    if not out:
        return [{"id": "section_0", "title": "Document", "body": text[:15000]}]
    return out


def grounded_suggestions(
    full_text: str, target: str, unstructured: bool = True
) -> List[Dict[str, Any]]:
    """
    For each section, compute local semantic alignment to target; suggest review if low.
    Suggestion text cites only the section title/snippet, no invented facts.
    """
    if not target.strip():
        target = clean_for_scoring(full_text)[:2000] or "legal document"
    secs = split_sections(full_text)
    out: List[Dict[str, Any]] = []
    for sec in secs:
        body = sec["body"]
        sem = semantic_scores(body, target)
        score = float(sem["blend"])
        kw = _token_set_overlap(clean_for_scoring(body), clean_for_scoring(target))
        combined = 0.6 * score + 0.4 * kw
        if combined < 0.55:
            snippet = body.replace("\n", " ")[:240]
            out.append(
                {
                    "section": sec["id"],
                    "section_title": sec["title"][:200],
                    "suggestion": (
                        f"Review this segment for alignment with the analysis context "
                        f"(observed local alignment ~{combined:.2f}). "
                        f"Excerpt: “{snippet}...”"
                    ),
                    "local_semantic": score,
                }
            )
    return out[:25]
