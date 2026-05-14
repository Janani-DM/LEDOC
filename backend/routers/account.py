from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from models import database as db
from utils.auth import require_clerk_sub
from utils.storage import delete_object as storage_delete_obj
from services.vector_store import delete_chunks_for_document

router = APIRouter(tags=["account"])


@router.delete("/account/me")
def delete_my_account(auth: tuple[str, dict] = Depends(require_clerk_sub)):
    """Delete all persisted user data including objects in Storage and vectors."""
    clerk_id, _ = auth
    user = db.get_user_by_clerk_id(clerk_id)
    if not user:
        return {"deleted": False, "detail": "no user"}

    uid = user["id"]
    docs = db.list_documents_for_user(uid)

    for d in docs:
        did = str(d["id"])
        try:
            delete_chunks_for_document(did, clerk_id)
        except Exception:
            pass
        fp = d.get("file_path")
        if fp:
            try:
                storage_delete_obj(fp)
            except Exception:
                pass

    db.delete_user(uid)
    return {"deleted": True}
