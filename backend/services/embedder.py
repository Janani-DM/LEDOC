from __future__ import annotations

import os
from typing import Any

import httpx


def embed_texts(texts: list[str]) -> list[list[float]]:
    """
    Use Hugging Face Inference API feature-extraction (BGE-compatible).
    Set HUGGINGFACE_API_KEY for higher rate limits; model default bge-small (free-tier friendly).
    """
    hf_token = os.environ.get("HUGGINGFACE_API_KEY", "")
    model = os.environ.get("HF_EMBEDDING_MODEL", "BAAI/bge-small-en-v1.5")
    api_url = f"https://api-inference.huggingface.co/models/{model}"
    headers: dict[str, str] = {"Content-Type": "application/json"}
    if hf_token:
        headers["Authorization"] = f"Bearer {hf_token}"

    out_vecs: list[list[float]] = []
    with httpx.Client(timeout=120.0) as client:
        for text in texts:
            r = client.post(api_url, headers=headers, json={"inputs": text})
            r.raise_for_status()
            payload: Any = r.json()

            vec = _flatten_embedding(payload)
            out_vecs.append(vec)
    return out_vecs


def _flatten_embedding(payload: Any) -> list[float]:
    if isinstance(payload, list):
        inner = payload[0] if payload else payload
        if not inner:
            return []
        if isinstance(inner[0], list):
            rows = inner
            n = len(rows)
            d = len(rows[0])
            return [
                float(sum(rows[t][j] for t in range(n)) / n)
                for j in range(d)
            ]
        return [float(x) for x in inner]
    if isinstance(payload, dict) and "embeddings" in payload:
        e = payload["embeddings"][0]
        return [float(x) for x in e]
    raise ValueError(f"Unexpected embedding response shape: {type(payload)}")
