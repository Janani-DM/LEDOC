"""
Normalization with citation preservation (see claude-project-context data-pipeline).
"""

from __future__ import annotations

import re
from typing import List, Tuple

# Indian / legal citation style patterns to preserve (examples from spec)
CITATION_PATTERN = re.compile(
    r"(?i)(section\s*\d+|s\.?\s*\d+|u/s\s*\d+|\b\d{4}\s+scc\b|"
    r"fir\s*no\.?\s*[\d/]+|article\s+\d+|\bcrpc\b|\bipc\b)",
    re.IGNORECASE,
)


def _placeholder(idx: int) -> str:
    return f" __CIT_{idx}__ "


def preserve_citations(text: str) -> Tuple[str, List[str]]:
    citations: List[str] = []
    out = text

    def repl(m: re.Match) -> str:
        citations.append(m.group(0))
        return _placeholder(len(citations) - 1)

    out = CITATION_PATTERN.sub(repl, out)
    return out, citations


def restore_citations(normalized: str, citations: List[str]) -> str:
    t = normalized
    for i, c in enumerate(citations):
        t = t.replace(_placeholder(i), c)
    return t


def clean_for_scoring(text: str) -> str:
    """
    Lowercase, collapse whitespace, strip most punctuation but keep citation placeholders
    and digits where part of preserved spans.
    """
    preserved, cits = preserve_citations(text)
    t = preserved.lower()
    t = re.sub(r"[^a-z0-9\s_]", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    t = restore_citations(t, cits)
    return t


def flatten_for_vector(text: str) -> str:
    """Single consolidated string for embeddings."""
    return clean_for_scoring(text)
