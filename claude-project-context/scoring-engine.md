# Scoring Engine

## 1. ATS-Style Legal Relevance Scoring

The system generates a transparent **ATS Score** (Applicant Tracking System–style scoring, adapted for legal relevance) to assess how well a document aligns with a target clause, job description, or legal standard.

### Formula

```
ATS_score = (sem_score × w₁) + (keyword_score × w₂)
```

| Variable | Default | Description |
|----------|---------|-------------|
| `sem_score` | — | Deep contextual alignment via transformer cosine similarity |
| `keyword_score` | — | Surface-level lexical overlap via KeyBERT / CountVectorizer |
| `w₁` | **0.5** | Weight for semantic score |
| `w₂` | **0.5** | Weight for keyword score |

**Design rationale:** Equal weighting prevents over-penalizing documents with non-standard phrasing while ensuring core legal terminology is present alongside deep contextual alignment. A document cannot "keyword stuff" its way to a high score — semantic depth is equally required.

---

## 2. Semantic Similarity via Sentence-Transformers

### Bi-Encoder Architecture

Both input document and target requirement are independently encoded into **384-dimensional vectors**. Alignment is measured via **cosine similarity**:

```
similarity = (A · B) / (|A| × |B|)
```

Where A = document vector, B = target clause vector.

### Dual-Model Redundancy

| Model | Primary Role | Strength |
|-------|-------------|---------|
| `multi-qa-MiniLM-L6-cos-v1` | Intent & contextual alignment | Fine-tuned on 215M Q&A pairs; excels at matching document content to specific requirements |
| `all-MiniLM-L6-v2` | Scoring & compatibility | Balanced semantic + surface representation; primary scoring model |

The dual-model approach provides a **redundancy layer**: if one model experiences phrasing-based drift, the other maintains score stability.

---

## 3. Keyword Scoring: KeyBERT vs. CountVectorizer

The system selects the keyword extraction method based on input characteristics:

| Input Type | Method | Reason |
|-----------|--------|--------|
| **Unstructured** (resumes, property deeds, transcripts) | **KeyBERT** | Context-aware phrase extraction via semantic embeddings; handles noise and variable formatting |
| **Structured / Standardized** (job descriptions, clause requirements) | **CountVectorizer** | Raw term frequency analysis; lower overhead for concise, predictable inputs |

This distinction ensures **high-precision lexical overlap** even across inconsistent document formats.

---

## 4. RapidFuzz — Synonym & Approximate Match Handling

Legal documents frequently use non-standard terminology, abbreviations, and phrasing variants. The system uses **RapidFuzz** with Levenshtein distance to handle:

- Synonym detection (e.g., "General Warranty Deed" ≈ "Warranty Deed")
- Spelling variations in jurisdiction-specific terminology
- Partial string matching for clause title recognition

**Partial similarity ratios** are computed to avoid false negatives caused purely by formatting differences.

---

## 5. Score Interpretation

| ATS Score Range | Interpretation |
|----------------|---------------|
| 0.85 – 1.00 | Strong alignment — document closely matches target requirements |
| 0.65 – 0.84 | Moderate alignment — targeted improvements recommended |
| 0.40 – 0.64 | Weak alignment — significant gaps identified |
| < 0.40 | Poor alignment — document may not meet the legal standard |

> Scores are **assistive indicators only**. Final determination rests with the human reviewer.

---

## 6. Improvement Feedback Loop

After scoring, the system passes results to LLaMA 3.2 for **section-wise improvement suggestions**. See [`prompts/prompt-engineering.md`](../prompts/prompt-engineering.md) for the grounded prompt structure that governs this loop.
