from __future__ import annotations

import io
import re
from dataclasses import dataclass, field

import fitz  # PyMuPDF

try:
    import pytesseract
    from PIL import Image
except ImportError:
    pytesseract = None


@dataclass
class ParsedDocument:
    raw_text: str
    sections: list[str] = field(default_factory=list)


def _guess_extension(name: str) -> str:
    if "." in name:
        return name.rsplit(".", 1)[-1].lower()
    return ""


def extract_pdf_text(file_bytes: bytes) -> str:
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    parts: list[str] = []
    for page in doc:
        parts.append(page.get_text() or "")
    doc.close()
    return "\n".join(parts).strip()


def ocr_pdf_pages(file_bytes: bytes) -> str:
    """OCR each page when PyMuPDF returns no text (scanned PDF). Requires tesseract on PATH."""
    if pytesseract is None:
        return ""
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    out: list[str] = []
    try:
        for i in range(len(doc)):
            page = doc.load_page(i)
            pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
            img = Image.open(io.BytesIO(pix.tobytes("png")))
            text = pytesseract.image_to_string(img)
            if text.strip():
                out.append(text.strip())
    finally:
        doc.close()
    return "\n\n".join(out)


def extract_docx_text(file_bytes: bytes) -> str:
    from docx import Document

    d = Document(io.BytesIO(file_bytes))
    return "\n".join(p.text for p in d.paragraphs if p.text.strip())


def split_into_sections(text: str) -> list[str]:
    """Split on numbered / ALL-CAPS-ish headings (heuristic)."""
    lines = text.splitlines()
    chunks: list[str] = []
    buf: list[str] = []
    heading_re = re.compile(
        r"^(\d+\.[\d.]*\s+|[A-Z][A-Z0-9 ,]{4,80}$|Article\s+\d+|Section\s+\d+)"
    )
    for line in lines:
        if heading_re.match(line.strip()) and buf:
            chunks.append("\n".join(buf).strip())
            buf = [line]
        else:
            buf.append(line)
    if buf:
        chunks.append("\n".join(buf).strip())
    return [c for c in chunks if c.strip()] or ([text] if text.strip() else [])


def parse_document(file_bytes: bytes, filename: str) -> ParsedDocument:
    ext = _guess_extension(filename)
    raw = ""
    if ext == "pdf":
        raw = extract_pdf_text(file_bytes)
        if not raw.strip():
            raw = ocr_pdf_pages(file_bytes)
    elif ext in ("docx", "doc"):
        if ext == "docx":
            raw = extract_docx_text(file_bytes)
        else:
            raise ValueError(".doc (binary) not supported; convert to DOCX.")
    elif ext == "txt":
        raw = file_bytes.decode("utf-8", errors="replace")
    else:
        raise ValueError(f"Unsupported file type: {ext or filename}")

    sections = split_into_sections(raw) if raw.strip() else []
    return ParsedDocument(raw_text=raw, sections=sections or ([raw] if raw else []))
