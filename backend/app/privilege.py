"""Heuristic privilege flag (metadata only; spec: log flag, do not expose content)."""

from __future__ import annotations

import re

PRIV_PAT = re.compile(
    r"(?i)(attorney[-\s]?client|legal\s+privilege|privileged\s+communication|work[-\s]?product)",
)


def privilege_flag_heuristic(text: str) -> bool:
    sample = text[:15000]
    return bool(PRIV_PAT.search(sample))
