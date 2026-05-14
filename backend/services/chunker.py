from __future__ import annotations

TEXT_CHUNK_CHARS = 600 * 4
OVERLAP_CHARS = 80 * 4


def chunk_text_sections(sections: list[str]) -> list[dict]:
    """Section-aware sliding windows; ~600 token chunks with overlap by character approximation."""
    out: list[dict] = []
    cid = 0
    for sec_idx, section in enumerate(sections):
        body = section.strip()
        if not body:
            continue
        start = 0
        while start < len(body):
            chunk = body[start : start + TEXT_CHUNK_CHARS]
            out.append({"id": str(cid), "text": chunk, "section_index": sec_idx})
            cid += 1
            start += TEXT_CHUNK_CHARS - OVERLAP_CHARS
            if len(body) <= start:
                break
    if not out:
        return [{"id": "0", "text": "\n".join(sections), "section_index": 0}]
    return out
