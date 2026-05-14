from functools import lru_cache
from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Set to a JSON string of the Firebase service account for production token verify
    firebase_service_account_json: Optional[str] = None
    # If false, X-User-Id / X-User-Email headers are trusted (dev only)
    require_firebase_token: bool = False
    cors_origins: str = (
        "http://localhost:3000,http://127.0.0.1:3000,"
        "http://localhost:5173,http://127.0.0.1:5173"
    )
    ats_w_semantic: float = 0.5
    ats_w_keyword: float = 0.5
    # Optional: short target text for requirement alignment; empty = self-summary mode
    default_legal_context: str = ""


@lru_cache
def get_settings() -> Settings:
    return Settings()
