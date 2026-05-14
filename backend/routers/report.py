from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from models import database as db
from utils.auth import require_clerk_sub

router = APIRouter(tags=["documents"])


@router.get("/report/{report_id}")
def get_report(report_id: str, auth: tuple[str, dict] = Depends(require_clerk_sub)):
    clerk_id, _ = auth
    user = db.get_user_by_clerk_id(clerk_id)
    if not user:
        raise HTTPException(403, "User not synced")

    rep = db.get_report_by_id(report_id)
    if not rep:
        raise HTTPException(404, "Report not found")

    doc = db.verify_document_owner(rep["document_id"], user["id"])
    if not doc:
        raise HTTPException(403, "Forbidden")

    return {"report": rep["report_json"], "document": doc}


@router.get("/documents")
def list_documents(auth: tuple[str, dict] = Depends(require_clerk_sub)):
    clerk_id, _ = auth
    user = db.get_user_by_clerk_id(clerk_id)
    if not user:
        return []
    docs = db.list_documents_for_user(user["id"])
    return {"documents": docs}
