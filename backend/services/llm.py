from __future__ import annotations

import json
import logging
import os
import re
from typing import Any

from groq import Groq
from openai import OpenAI

logger = logging.getLogger(__name__)

_groq: Groq | None = None


def _groq_client() -> Groq:
    global _groq
    if _groq is None:
        key = os.environ["GROQ_API_KEY"]
        _groq = Groq(api_key=key)
    return _groq


_gemini_client: OpenAI | None = None
_openrouter_client: OpenAI | None = None


def _gemini_compat_client() -> OpenAI | None:
    global _gemini_client
    key = os.environ.get("GOOGLE_AI_STUDIO_API_KEY", "").strip()
    if not key:
        return None
    if _gemini_client is None:
        _gemini_client = OpenAI(
            api_key=key,
            base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
        )
    return _gemini_client


def _openrouter_client() -> OpenAI | None:
    global _openrouter_client
    key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if not key:
        return None
    if _openrouter_client is None:
        _openrouter_client = OpenAI(
            api_key=key,
            base_url="https://openrouter.ai/api/v1",
        )
    return _openrouter_client


GROQ_MODEL = os.environ.get("GROQ_MODEL", "llama-3.3-70b-versatile")
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash")
OPENROUTER_MODEL = os.environ.get("OPENROUTER_MODEL", "anthropic/claude-3.5-sonnet")


def call_llm(messages: list[dict[str, str]], max_tokens: int = 2048, temperature: float = 0.1) -> str:
    client = _groq_client()
    comp = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=messages,
        max_tokens=max_tokens,
        temperature=temperature,
    )
    return (comp.choices[0].message.content or "").strip()


def call_gemini_llm(messages: list[dict[str, str]], max_tokens: int = 2048, temperature: float = 0.1) -> str:
    c = _gemini_compat_client()
    if not c:
        raise RuntimeError("GEMINI_UNAVAILABLE")
    r = c.chat.completions.create(
        model=GEMINI_MODEL,
        messages=messages,
        max_tokens=max_tokens,
        temperature=temperature,
    )
    return (r.choices[0].message.content or "").strip()


def call_openrouter_llm(messages: list[dict[str, str]], max_tokens: int = 2048, temperature: float = 0.1) -> str:
    client = _openrouter_client()
    logger.debug(f"OpenRouter client type: {type(client)}")
    if not client:
        raise RuntimeError("OPENROUTER_UNAVAILABLE")
    if not hasattr(client, 'chat'):
        raise RuntimeError(f"OpenRouter client object has no 'chat' attribute. Type: {type(client)}")
    response = client.chat.completions.create(
        model=OPENROUTER_MODEL,
        messages=messages,
        max_tokens=max_tokens,
        temperature=temperature,
    )
    return (response.choices[0].message.content or "").strip()


def call_with_fallback(messages: list[dict[str, str]], **kw: Any) -> str:
    # Try Groq first (primary)
    try:
        result = call_llm(messages, **kw)
        logger.info("LLM provider: Groq (primary)")
        return result
    except Exception as groq_e:
        logger.warning("Groq failure, trying Gemini fallback: %s", groq_e)
        
        # Try Gemini second
        try:
            result = call_gemini_llm(messages, **kw)
            logger.info("LLM provider: Gemini (secondary fallback)")
            return result
        except Exception as gemini_e:
            logger.warning("Gemini failure, trying OpenRouter fallback: %s", gemini_e)
            
            # Try OpenRouter third (final fallback)
            try:
                result = call_openrouter_llm(messages, **kw)
                logger.info("LLM provider: OpenRouter (tertiary fallback)")
                return result
            except Exception as openrouter_e:
                logger.error(
                    "All LLMs failed - Groq: %s, Gemini: %s, OpenRouter: %s", 
                    groq_e, gemini_e, openrouter_e
                )
                raise RuntimeError(
                    f"All LLM providers failed. Primary (Groq): {groq_e}. "
                    f"Secondary (Gemini): {gemini_e}. Tertiary (OpenRouter): {openrouter_e}"
                )


def parse_json_maybe(text: str) -> Any:
    t = text.strip()
    if t.startswith("```"):
        t = re.sub(r"^```(?:json)?\s*", "", t, flags=re.IGNORECASE)
        t = re.sub(r"\s*```\s*$", "", t)
    return json.loads(t)
