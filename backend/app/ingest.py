"""PDF and DOCX text extraction (pdfplumber / python-docx)."""

from __future__ import annotations

import io
from typing import Any, Dict, List, Optional

import pdfplumber
from docx import Document as DocxDocument


def extract_pdf_bytes(data: bytes) -> str:
    parts: List[str] = []
    with pdfplumber.open(io.BytesIO(data)) as pdf:
        for page in pdf.pages:
            t = page.extract_text()
            if t:
                parts.append(t)
    return "\n\n".join(parts).strip()


def extract_docx_bytes(data: bytes) -> str:
    doc = DocxDocument(io.BytesIO(data))
    paras: List[str] = []
    for p in doc.paragraphs:
        if p.text and p.text.strip():
            paras.append(p.text.strip())
    # simple table text
    for table in doc.tables:
        for row in table.rows:
            cells = [c.text.strip() for c in row.cells if c.text.strip()]
            if cells:
                paras.append(" | ".join(cells))
    return "\n\n".join(paras).strip()


def extract_text(filename: str, data: bytes) -> str:
    low = filename.lower()
    if low.endswith(".pdf"):
        return extract_pdf_bytes(data)
    if low.endswith(".docx"):
        return extract_docx_bytes(data)
    raise ValueError("Only .pdf and .docx are supported.")


def rough_structure_from_text(text: str, max_chunks: int = 40) -> Dict[str, Any]:
    """Lightweight 'structured JSON' for UI: first lines as metadata hints."""
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()][:200]
    preview = text[:2000]
    return {
        "line_count": len([ln for ln in text.splitlines() if ln.strip()]),
        "char_count": len(text),
        "preview": preview,
        "headings_guess": [ln for ln in lines[:20] if len(ln) < 120 and (ln.isupper() or ln.endswith(":"))],
        "section_snippets": lines[: max_chunks * 2][: max_chunks],
    }
