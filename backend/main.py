"""Le'Doc API entrypoint."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

ENV_PATH = Path(__file__).resolve().parent / ".env"
load_dotenv(ENV_PATH)


from routers import account, ask, report, upload  # noqa: E402

# Log Clerk configuration on startup
clerk_issuer = os.environ.get("CLERK_ISSUER", "")
print(f"Le'Doc API starting - Clerk issuer: {clerk_issuer}")

origins_raw = os.environ.get("CORS_ORIGINS", "http://localhost:3000").split(",")

app = FastAPI(title="Le'Doc API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in origins_raw if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {
        "status": "ok",
        "service": "ledoc-api",
        "auth_mode": os.environ.get("LEDOC_AUTH_MODE", "clerk"),
    }


app.include_router(upload.router)
app.include_router(report.router)
app.include_router(ask.router)
app.include_router(account.router)
