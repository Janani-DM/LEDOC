"""Optional Firebase ID token verification."""

from __future__ import annotations

import json
from typing import Any, Optional

from fastapi import Header, HTTPException, Request

from .config import get_settings

_firebase_app = None


def _init_firebase(cred_json: Optional[str]) -> bool:
    global _firebase_app
    if _firebase_app is not None:
        return True
    if not cred_json:
        return False
    try:
        import firebase_admin
        from firebase_admin import credentials

        cred = credentials.Certificate(json.loads(cred_json))
        _firebase_app = firebase_admin.initialize_app(cred)
        return True
    except Exception:
        return False


async def get_user_context(
    request: Request,
    authorization: Optional[str] = Header(default=None),
    x_user_id: Optional[str] = Header(default=None, alias="X-User-Id"),
    x_user_email: Optional[str] = Header(default=None, alias="X-User-Email"),
) -> dict[str, Any]:
    """
    Returns uid and email. If require_firebase_token and credentials are set, verifies Bearer JWT.
    Otherwise trusts X-User-Id / X-User-Email (development) or anonymous placeholders.
    """
    settings = get_settings()
    uid: Optional[str] = None
    email: Optional[str] = None

    if settings.require_firebase_token and authorization and authorization.lower().startswith("bearer "):
        token = authorization.split(" ", 1)[1].strip()
        if not _init_firebase(settings.firebase_service_account_json):
            raise HTTPException(
                status_code=500,
                detail="Firebase not configured: set FIREBASE_SERVICE_ACCOUNT_JSON or disable REQUIRE_FIREBASE_TOKEN",
            )
        try:
            import firebase_admin.auth as fb_auth

            dec = fb_auth.verify_id_token(token, check_revoked=True)
            uid = dec.get("uid")
            email = dec.get("email")
        except Exception as e:
            raise HTTPException(status_code=401, detail=f"Invalid token: {e}") from e
    else:
        uid = x_user_id or "anonymous"
        email = x_user_email or "unknown@local"

    return {"uid": uid, "email": email}
