from __future__ import annotations

import os
from functools import lru_cache
from typing import Any, Optional

from supabase import Client, create_client


@lru_cache
def get_supabase() -> Client:
    url = os.environ["SUPABASE_URL"]
    key = os.environ["SUPABASE_SERVICE_KEY"]
    return create_client(url, key)


def get_user_by_clerk_id(clerk_user_id: str) -> Optional[dict[str, Any]]:
    r = (
        get_supabase()
        .table("users")
        .select("*")
        .eq("clerk_user_id", clerk_user_id)
        .limit(1)
        .execute()
    )
    return r.data[0] if r.data else None


def upsert_user(clerk_user_id: str, email: Optional[str] = None) -> dict[str, Any]:
    sb = get_supabase()
    existing = get_user_by_clerk_id(clerk_user_id)
    if existing:
        if email and existing.get("email") != email:
            sb.table("users").update({"email": email}).eq("id", existing["id"]).execute()
            existing["email"] = email
        return existing
    ins = (
        sb.table("users")
        .insert({"clerk_user_id": clerk_user_id, "email": email})
        .execute()
    )
    return ins.data[0]


def insert_document(
    user_id: str,
    filename: str,
    file_path: str,
    document_type: Optional[str],
    status: str = "pending",
    document_id: Optional[str] = None,
) -> dict[str, Any]:
    row: dict[str, Any] = {
        "user_id": user_id,
        "filename": filename,
        "file_path": file_path,
        "document_type": document_type,
        "status": status,
    }
    if document_id:
        row["id"] = document_id
    r = get_supabase().table("documents").insert(row).execute()
    return r.data[0]


def update_document_status(document_id: str, status: str) -> None:
    get_supabase().table("documents").update({"status": status}).eq("id", document_id).execute()


def insert_report(document_id: str, report_json: dict, risk_score: Optional[int]) -> dict[str, Any]:
    r = (
        get_supabase()
        .table("reports")
        .insert(
            {
                "document_id": document_id,
                "report_json": report_json,
                "risk_score": risk_score,
            }
        )
        .execute()
    )
    return r.data[0]


def get_report_by_id(report_id: str) -> Optional[dict[str, Any]]:
    r = get_supabase().table("reports").select("*").eq("id", report_id).limit(1).execute()
    return r.data[0] if r.data else None


def get_report_for_document(document_id: str) -> Optional[dict[str, Any]]:
    r = (
        get_supabase()
        .table("reports")
        .select("*")
        .eq("document_id", document_id)
        .order("created_at", desc=True)
        .limit(1)
        .execute()
    )
    return r.data[0] if r.data else None


def list_documents_for_user(user_uuid: str) -> list[dict[str, Any]]:
    """user_uuid is internal public.users.id."""
    sb = get_supabase()
    docs = sb.table("documents").select("*").eq("user_id", user_uuid).order("created_at", desc=True).execute()
    out: list[dict[str, Any]] = []
    for d in docs.data or []:
        rep = (
            sb.table("reports")
            .select("id, risk_score")
            .eq("document_id", d["id"])
            .order("created_at", desc=True)
            .limit(1)
            .execute()
        )
        item = dict(d)
        if rep.data:
            item["report_id"] = rep.data[0]["id"]
            item["risk_score"] = rep.data[0].get("risk_score")
        else:
            item["report_id"] = None
            item["risk_score"] = None
        out.append(item)
    return out


def verify_document_owner(document_id: str, user_uuid: str) -> Optional[dict[str, Any]]:
    r = (
        get_supabase()
        .table("documents")
        .select("*")
        .eq("id", document_id)
        .eq("user_id", user_uuid)
        .limit(1)
        .execute()
    )
    return r.data[0] if r.data else None


def upsert_chat_session(
    document_id: str, user_uuid: str, messages: list[dict],
) -> dict[str, Any]:
    sb = get_supabase()
    existing = (
        sb.table("chat_sessions")
        .select("*")
        .eq("document_id", document_id)
        .eq("user_id", user_uuid)
        .limit(1)
        .execute()
    )
    if existing.data:
        sid = existing.data[0]["id"]
        sb.table("chat_sessions").update({"messages": messages}).eq("id", sid).execute()
        return existing.data[0]
    r = (
        sb.table("chat_sessions")
        .insert(
            {
                "document_id": document_id,
                "user_id": user_uuid,
                "messages": messages,
            }
        )
        .execute()
    )
    return r.data[0]


def get_chat_session(document_id: str, user_uuid: str) -> Optional[dict[str, Any]]:
    r = (
        get_supabase()
        .table("chat_sessions")
        .select("*")
        .eq("document_id", document_id)
        .eq("user_id", user_uuid)
        .limit(1)
        .execute()
    )
    return r.data[0] if r.data else None


def delete_user(user_uuid: str) -> None:
    """Delete user row; FK CASCADE removes documents, reports, chat_sessions."""
    get_supabase().table("users").delete().eq("id", user_uuid).execute()
