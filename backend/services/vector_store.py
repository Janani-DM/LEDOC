from __future__ import annotations

import os
import uuid
from typing import Any, Optional

from qdrant_client.http import models as qm


def _chroma_client():
    import chromadb

    path = os.environ.get("CHROMA_PERSIST_DIR", "./chroma_data")
    return chromadb.PersistentClient(path=path)


def _qdrant_client():
    from qdrant_client import QdrantClient

    url = os.environ["QDRANT_URL"].strip().rstrip("/")
    key = os.environ.get("QDRANT_API_KEY", "").strip()
    kwargs: dict[str, Any] = {"url": url}
    if key:
        kwargs["api_key"] = key
    return QdrantClient(**kwargs)


def _use_qdrant() -> bool:
    return bool(os.environ.get("QDRANT_URL", "").strip())


def ensure_qdrant_collection(dim: int) -> str:
    client = _qdrant_client()
    coll = os.environ.get("QDRANT_COLLECTION", "ledoc")
    try:
        client.get_collection(coll)
    except Exception:
        client.create_collection(
            collection_name=coll,
            vectors_config=qm.VectorParams(size=dim, distance=qm.Distance.COSINE),
        )
    return coll


def upsert_chunks(
    document_id: str,
    user_id: str,
    chunk_metas: list[dict[str, Any]],
    texts: list[str],
    embeddings: list[list[float]],
) -> None:
    if _use_qdrant():
        upsert_chunks_qdrant(document_id, user_id, chunk_metas, texts, embeddings)
    else:
        upsert_chunks_chroma(document_id, user_id, chunk_metas, texts, embeddings)


def upsert_chunks_chroma(
    document_id: str,
    user_id: str,
    chunk_metas: list[dict[str, Any]],
    texts: list[str],
    embeddings: list[list[float]],
) -> None:
    chroma = _chroma_client()
    col_name = os.environ.get("CHROMA_COLLECTION", "ledoc")
    coll = chroma.get_or_create_collection(name=col_name, metadata={"hnsw:space": "cosine"})

    ids_list: list[str] = []
    metas: list[dict[str, Any]] = []
    for meta, txt in zip(chunk_metas, texts):
        cid = str(meta.get("id", uuid.uuid4()))
        point_id = f"{document_id}-{cid}"
        ids_list.append(point_id)
        metas.append(
            {
                "document_id": document_id,
                "user_id": user_id,
                "chunk_id": cid,
                "section_index": int(meta.get("section_index", 0)),
            }
        )
    coll.upsert(
        ids=ids_list,
        embeddings=embeddings,
        documents=texts,
        metadatas=metas,
    )


def upsert_chunks_qdrant(
    document_id: str,
    user_id: str,
    chunk_metas: list[dict[str, Any]],
    texts: list[str],
    embeddings: list[list[float]],
) -> None:
    if not embeddings:
        return
    dim = len(embeddings[0])
    coll = ensure_qdrant_collection(dim)
    client = _qdrant_client()

    points: list[qm.PointStruct] = []
    for meta, txt, vec in zip(chunk_metas, texts, embeddings):
        cid = str(meta.get("id", uuid.uuid4()))
        nid = uuid.uuid5(uuid.NAMESPACE_URL, f"{document_id}:{cid}")
        points.append(
            qm.PointStruct(
                id=str(nid),
                vector=vec,
                payload={
                    "document_id": document_id,
                    "user_id": user_id,
                    "text": txt[:16000],
                    "section_index": meta.get("section_index", 0),
                },
            )
        )
    client.upsert(collection_name=coll, points=points)


def query_similar(
    document_id: str,
    user_id: str,
    query_embedding: list[float],
    k: int = 5,
) -> list[tuple[str, float]]:
    """Return list of (chunk_text, distance_or_score)."""
    if _use_qdrant():
        return query_similar_qdrant(document_id, user_id, query_embedding, k)
    return query_similar_chroma(document_id, user_id, query_embedding, k)


def query_similar_chroma(
    document_id: str,
    user_id: str,
    query_embedding: list[float],
    k: int,
) -> list[tuple[str, float]]:
    chroma = _chroma_client()
    col_name = os.environ.get("CHROMA_COLLECTION", "ledoc")
    coll = chroma.get_or_create_collection(name=col_name, metadata={"hnsw:space": "cosine"})
    wf = {"$and": [{"document_id": {"$eq": document_id}}, {"user_id": {"$eq": user_id}}]}
    res = coll.query(
        query_embeddings=[query_embedding],
        n_results=k,
        where=wf,
        include=["documents", "distances"],
    )
    docs = (res.get("documents") or [[]])[0]
    dists = (res.get("distances") or [[]])[0]
    out: list[tuple[str, float]] = []
    for d, dist in zip(docs, dists):
        out.append((d or "", float(dist or 0.0)))
    return out


def query_similar_qdrant(
    document_id: str,
    user_id: str,
    query_embedding: list[float],
    k: int,
) -> list[tuple[str, float]]:
    client = _qdrant_client()
    coll = os.environ.get("QDRANT_COLLECTION", "ledoc")
    hits = client.search(
        collection_name=coll,
        query_vector=query_embedding,
        limit=k,
        query_filter=qm.Filter(
            must=[
                qm.FieldCondition(key="document_id", match=qm.MatchValue(value=document_id)),
                qm.FieldCondition(key="user_id", match=qm.MatchValue(value=user_id)),
            ]
        ),
    )
    out: list[tuple[str, float]] = []
    for h in hits:
        text = ""
        if h.payload:
            text = str(h.payload.get("text") or "")
        out.append((text, float(h.score or 0.0)))
    return out


def delete_chunks_for_document(document_id: str, user_id: str | None = None) -> None:
    """Remove vectors keyed by document (and optionally user)."""
    if _use_qdrant():
        coll = os.environ.get("QDRANT_COLLECTION", "ledoc")
        qc = _qdrant_client()
        must = [qm.FieldCondition(key="document_id", match=qm.MatchValue(value=document_id))]
        if user_id:
            must.append(qm.FieldCondition(key="user_id", match=qm.MatchValue(value=user_id)))
        try:
            qc.delete(collection_name=coll, points_selector=qm.FilterSelector(filter=qm.Filter(must=must)))
        except Exception:
            pass
        return
    chroma = _chroma_client()
    col_name = os.environ.get("CHROMA_COLLECTION", "ledoc")
    coll = chroma.get_collection(col_name)
    wf = {"document_id": {"$eq": document_id}}
    if user_id:
        wf = {"$and": [wf, {"user_id": {"$eq": user_id}}]}
    coll.delete(where=wf)
