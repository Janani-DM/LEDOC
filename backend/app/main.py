"""
Legal Document Analyzer API — ingestion, hybrid scoring, markdown report.
"""

from __future__ import annotations

import json
from typing import Any, Optional

import numpy as np
from fastapi import Depends, FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .auth_deps import get_user_context
from .config import get_settings
from .ingest import extract_text, rough_structure_from_text
from .privilege import privilege_flag_heuristic
from .report import build_markdown_report, new_doc_id
from .score import band_for_ats, compute_ats
from .suggest import grounded_suggestions

app = FastAPI(title="Legal Document Analyzer 2026", version="0.1.0")

_settings = get_settings()
_origins = [o.strip() for o in _settings.cors_origins.split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_origins or ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/analyze")
async def analyze(
    file: UploadFile = File(...),
    target_text: Optional[str] = Form(default=None),
    doc_type: str = Form(default="auto"),
    user: dict[str, Any] = Depends(get_user_context),
) -> JSONResponse:
    name = file.filename or "document"
    low = name.lower()
    if not (low.endswith(".pdf") or low.endswith(".docx")):
        raise HTTPException(status_code=400, detail="Only .pdf and .docx files are accepted.")

    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="Empty file.")

    settings = get_settings()
    try:
        raw_text = extract_text(name, data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e

    if not raw_text.strip():
        raise HTTPException(status_code=422, detail="No extractable text from document.")

    structure = rough_structure_from_text(raw_text)
    target = (target_text or "").strip() or (
        settings.default_legal_context.strip()
        or (
            "The document should clearly identify parties, dates, subject matter, "
            "and any orders, clauses, or obligations. Wording should be internally consistent."
        )
    )

    priv = privilege_flag_heuristic(raw_text)
    ats_result = compute_ats(
        raw_text,
        target,
        w_sem=settings.ats_w_semantic,
        w_kw=settings.ats_w_keyword,
        unstructured=True,
    )
    ats = float(ats_result["ats_score"])
    suggestions = grounded_suggestions(raw_text, target, unstructured=True)

    doc_id = new_doc_id()
    resolved_type = doc_type if doc_type != "auto" else "unspecified"

    md = build_markdown_report(
        doc_id=doc_id,
        filename=name,
        user_id=str(user.get("uid")),
        user_email=str(user.get("email")),
        doc_type=resolved_type,
        ats=ats,
        ats_meta=ats_result,
        structure=structure,
        suggestions=suggestions,
        privilege_flag=priv,
    )

    def _json_default(o: Any) -> Any:
        if isinstance(o, (np.floating, np.integer)):
            return o.item()
        if isinstance(o, np.ndarray):
            return o.tolist()
        return str(o)

    payload = {
        "doc_id": doc_id,
        "filename": name,
        "user": user,
        "doc_type": resolved_type,
        "ats_score": ats,
        "ats_band": band_for_ats(ats),
        "semantic": ats_result.get("semantic"),
        "keyword_score": ats_result.get("keyword_score"),
        "privilege_flag": priv,
        "structure": structure,
        "suggestions": suggestions,
        "markdown_report": md,
        "disclaimer": "Assistive output only; human review required before any legal use.",
    }
    return JSONResponse(content=json.loads(json.dumps(payload, default=_json_default)))
