from __future__ import annotations

import os
from typing import Any


def upload_document_bytes(content: bytes, path: str, content_type: str | None = None) -> None:
    """Upload bytes to private `documents` bucket."""
    client = _client()
    opts: dict[str, str] = {}
    if content_type:
        opts["content-type"] = content_type
    # supabase-py 2.x: file_options for content-type
    client.storage.from_(BUCKET).upload(
        path,
        content,
        file_options=opts or {"content-type": "application/octet-stream"},
    )


def _client():
    # late import to avoid circular import with database
    from models.database import get_supabase

    return get_supabase()


BUCKET = "documents"


def storage_path(clerk_user_id: str, document_id: str, filename: str) -> str:
    safe = filename.replace("/", "_")
    return f"{clerk_user_id}/{document_id}/{safe}"


def download_document_bytes(path: str) -> bytes:
    from models.database import get_supabase

    return get_supabase().storage.from_(BUCKET).download(path)


def delete_object(path: str) -> None:
    from models.database import get_supabase

    try:
        get_supabase().storage.from_(BUCKET).remove([path])
    except Exception:
        pass
