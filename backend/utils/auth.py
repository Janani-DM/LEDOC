from __future__ import annotations

import os
from typing import Annotated, Any

import jwt
from fastapi import Header, HTTPException
from jwt import PyJWKClient

_clerk_jwks: PyJWKClient | None = None


def _issuer() -> str:
    iss = os.environ.get("CLERK_ISSUER", "").strip().rstrip("/")
    if not iss:
        raise HTTPException(status_code=500, detail="CLERK_ISSUER not configured")
    return iss


def _jwks_url() -> str:
    explicit = os.environ.get("CLERK_JWKS_URL", "").strip()
    if explicit:
        return explicit
    return f"{_issuer()}/.well-known/jwks.json"


def _decode_clerk_jwt(authorization: str | None) -> dict[str, Any]:
    """Validate Clerk JWT from Authorization: Bearer …; return decoded payload."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing Bearer token")

    token = authorization.removeprefix("Bearer ").strip()
    global _clerk_jwks
    if _clerk_jwks is None:
        _clerk_jwks = PyJWKClient(_jwks_url())

    signing_key = _clerk_jwks.get_signing_key_from_jwt(token)
    try:
        return jwt.decode(
            token,
            signing_key.key,
            algorithms=["RS256"],
            issuer=_issuer(),
            options={"verify_aud": False},
        )
    except jwt.PyJWTError as e:
        raise HTTPException(status_code=401, detail=f"Invalid token: {e}") from e


def require_clerk_sub(
    authorization: Annotated[str | None, Header()] = None,
) -> tuple[str, dict[str, Any]]:
    """
    Return (clerk_user_id / subject, payload dict).

    When LEDOC_AUTH_MODE=dev, skips JWT verification and uses fixed DEV_CLERK_SUB so the
    minimal Next.js UI can call the API without Clerk. Never enable dev auth in production.
    """
    mode = os.environ.get("LEDOC_AUTH_MODE", "clerk").strip().lower()
    if mode == "dev":
        sub = os.environ.get("DEV_CLERK_SUB", "dev_ledoc_local").strip() or "dev_ledoc_local"
        email = os.environ.get("DEV_USER_EMAIL", "dev@local.test").strip() or "dev@local.test"
        return sub, {"sub": sub, "email": email}

    payload = _decode_clerk_jwt(authorization)
    sub = payload.get("sub")
    if not sub:
        raise HTTPException(status_code=401, detail="Invalid token: no sub")
    return str(sub), payload
