from __future__ import annotations

from typing import Any

from services import embedder
from services import llm
from services.vector_store import query_similar


def build_context_and_answer(
    document_id: str,
    user_id_internal: str,
    question: str,
    conversation_history: list[dict[str, str]],
    clerk_user_id: str,
) -> tuple[str, list[str]]:
    q_emb = embedder.embed_texts([question])[0]
    chunks = query_similar(document_id, clerk_user_id, q_emb, k=5)

    cites: list[str] = []
    ctx_parts = []
    for idx, (tx, _) in enumerate(chunks, start=1):
        trimmed = tx[:3000].strip()
        if not trimmed:
            continue
        cites.append(f"[{idx}] {trimmed[:500]}...")
        ctx_parts.append(f"[Snippet {idx}]\n{trimmed}")

    context = "\n\n".join(ctx_parts)[:18000]

    hist_lines = []
    for m in conversation_history[-8:]:
        if m.get("role") == "user":
            hist_lines.append(f"User: {m.get('content', '')}")
        elif m.get("role") == "assistant":
            hist_lines.append(f"Assistant: {m.get('content', '')}")

    sys = """You are Le'Doc Assist. Answer ONLY from the CONTEXT snippets unless they are empty (then refuse briefly).
Provide short factual answers and cite snippets by number inline e.g. [1]. Legal/medical information is informational only — not advice."""

    user_prompt = (
        f"CONVERSATION\n{chr(10).join(hist_lines)}\n\n"
        f"CONTEXT\n{context}\n\nQuestion: {question}"
    )

    messages: list[dict[str, Any]] = [
        {"role": "system", "content": sys},
        {"role": "user", "content": user_prompt},
    ]

    ans = llm.call_with_fallback(messages, max_tokens=800, temperature=0.25)
    return ans, cites
