from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from models import database as db
from models.schemas import AskRequest, AskResponse
from services.rag import build_context_and_answer
from utils.auth import require_clerk_sub

router = APIRouter(prefix="/ask", tags=["ask"])


@router.post("", response_model=AskResponse)
def ask_question(
    body: AskRequest,
    auth: tuple[str, dict] = Depends(require_clerk_sub),
):
    clerk_id, _ = auth
    user = db.get_user_by_clerk_id(clerk_id)
    if not user:
        raise HTTPException(403, "User not synced")

    rep = db.get_report_by_id(body.report_id)
    if not rep:
        raise HTTPException(404, "Report not found")

    doc = db.verify_document_owner(rep["document_id"], user["id"])
    if not doc:
        raise HTTPException(403, "Forbidden")

    ans, cites = build_context_and_answer(
        doc["id"],
        user["id"],
        body.question,
        body.conversation_history,
        clerk_id,
    )

    sess = db.get_chat_session(doc["id"], user["id"])
    msgs = (sess["messages"] if sess and sess.get("messages") else []) or []
    if not isinstance(msgs, list):
        msgs = []
    msgs = list(msgs)
    msgs.append({"role": "user", "content": body.question})
    msgs.append({"role": "assistant", "content": ans})
    db.upsert_chat_session(doc["id"], user["id"], msgs)

    return AskResponse(answer=ans, citations=cites)
