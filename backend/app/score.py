"""
Hybrid ATS-style scoring: semantic cosine (Sentence-Transformers) + keyword overlap.
"""

from __future__ import annotations

import re
from functools import lru_cache
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity as sk_cos

from .clean import clean_for_scoring

# Lazy model load
_encoder_primary = None
_encoder_secondary = None


def _get_encoders():
    global _encoder_primary, _encoder_secondary
    if _encoder_primary is None:
        from sentence_transformers import SentenceTransformer

        _encoder_primary = SentenceTransformer("all-MiniLM-L6-v2")
        _encoder_secondary = SentenceTransformer("multi-qa-MiniLM-L6-cos-v1")
    return _encoder_primary, _encoder_secondary


def cos_sim(a: np.ndarray, b: np.ndarray) -> float:
    if np.linalg.norm(a) == 0 or np.linalg.norm(b) == 0:
        return 0.0
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


def semantic_scores(doc_text: str, target: str) -> Dict[str, float]:
    t_doc = clean_for_scoring(doc_text)
    t_tar = clean_for_scoring(target)
    if not t_doc or not t_tar:
        return {"all_mini": 0.0, "multi_qa": 0.0, "blend": 0.0}
    ep, es = _get_encoders()
    v_doc_p = ep.encode(t_doc, convert_to_numpy=True, show_progress_bar=False)
    v_tar_p = ep.encode(t_tar, convert_to_numpy=True, show_progress_bar=False)
    v_doc_s = es.encode(t_doc, convert_to_numpy=True, show_progress_bar=False)
    v_tar_s = es.encode(t_tar, convert_to_numpy=True, show_progress_bar=False)
    s1 = float(cos_sim(v_doc_p, v_tar_p))
    s2 = float(cos_sim(v_doc_s, v_tar_s))
    blend = (s1 + s2) / 2.0
    return {"all_mini": s1, "multi_qa": s2, "blend": max(0.0, min(1.0, blend))}


def _token_set_overlap(a: str, b: str) -> float:
    ta = set(re.findall(r"[a-z0-9_]+", a.lower()))
    tb = set(re.findall(r"[a-z0-9_]+", b.lower()))
    if not ta or not tb:
        return 0.0
    inter = len(ta & tb)
    union = len(ta | tb)
    return inter / union if union else 0.0


def keyword_score_countvectorizer(doc_text: str, target: str) -> float:
    t_doc = clean_for_scoring(doc_text)
    t_tar = clean_for_scoring(target)
    if not t_doc or not t_tar:
        return 0.0
    try:
        vec = CountVectorizer(max_features=2000, ngram_range=(1, 2), lowercase=True)
        X = vec.fit_transform([t_doc, t_tar]).toarray()
        return float(max(0.0, min(1.0, sk_cos(X[0:1], X[1:2])[0][0])))
    except Exception:
        return _token_set_overlap(t_doc, t_tar)


@lru_cache(maxsize=1)
def _keybert_model():
    from keybert import KeyBERT
    from sentence_transformers import SentenceTransformer

    m = SentenceTransformer("all-MiniLM-L6-v2")
    return KeyBERT(model=m)


def keyword_score_keybert(doc_text: str, target: str, top_n: int = 20) -> float:
    t_doc = clean_for_scoring(doc_text)
    t_tar = clean_for_scoring(target)
    if not t_doc or not t_tar:
        return 0.0
    try:
        kw = _keybert_model()
        kd = [k[0] for k in kw.extract_keywords(t_doc, keyphrase_ngram_range=(1, 3), top_n=top_n) or []]
        kt = [k[0] for k in kw.extract_keywords(t_tar, keyphrase_ngram_range=(1, 3), top_n=top_n) or []]
        if not kd or not kt:
            return _token_set_overlap(t_doc, t_tar)
        sdoc = " ".join(kd)
        star = " ".join(kt)
        return _token_set_overlap(sdoc, star)
    except Exception:
        return keyword_score_countvectorizer(doc_text, target)


def compute_ats(
    doc_text: str,
    target: str,
    w_sem: float = 0.5,
    w_kw: float = 0.5,
    unstructured: bool = True,
) -> Dict[str, Any]:
    """ATS_score = w1*sem + w2*keyword (spec)."""
    sem = semantic_scores(doc_text, target)
    sem_score = sem["blend"]
    kw = keyword_score_keybert(doc_text, target) if unstructured else keyword_score_countvectorizer(doc_text, target)
    ats = w_sem * sem_score + w_kw * kw
    ats = max(0.0, min(1.0, float(ats)))
    return {
        "ats_score": ats,
        "semantic": {k: float(v) for k, v in sem.items()},
        "keyword_score": float(kw),
        "weights": {"semantic": w_sem, "keyword": w_kw},
    }


def band_for_ats(score: float) -> str:
    if score >= 0.85:
        return "strong"
    if score >= 0.65:
        return "moderate"
    if score >= 0.40:
        return "weak"
    return "poor"
