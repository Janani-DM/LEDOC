# NLP Models & Vectorization Strategy

## 1. Transformer Architecture Overview

The Legal Document Analyzer uses a **Sentence-Transformers** framework with a **Bi-Encoder** architecture. Both document and target are independently encoded; no cross-attention is required at inference time, enabling fast, scalable similarity computation.

---

## 2. Primary Models

### `multi-qa-MiniLM-L6-cos-v1`

| Attribute | Detail |
|-----------|--------|
| Architecture | MiniLM (6-layer transformer) |
| Training Data | 215 million question-answer pairs |
| Optimization | Retrieval and contextual alignment |
| Vector Dimension | 384 |
| Primary Use | Identifying alignment between document content and specific legal requirements |
| Similarity Metric | Cosine similarity |

**Strengths:**
- Excels at understanding *intent* — matching the meaning behind a clause requirement even when phrased differently in the source document
- Robust to paraphrasing and synonym substitution

---

### `all-MiniLM-L6-v2`

| Attribute | Detail |
|-----------|--------|
| Architecture | MiniLM (6-layer transformer) |
| Training Data | General-purpose corpus |
| Optimization | Balanced semantic and surface representation |
| Vector Dimension | 384 |
| Primary Use | Primary ATS score computation |
| Similarity Metric | Cosine similarity |

**Strengths:**
- Balanced representation of both deep semantic meaning and surface-level term relevance
- Stable scoring behavior across diverse document types

---

## 3. Keyword Extraction Models

### KeyBERT (Unstructured Documents)

Used for documents with variable formatting and noise (e.g., resumes, property deeds, court transcripts).

- Extracts **context-aware keyphrases** using semantic embeddings
- Identifies multi-word legal phrases rather than isolated tokens
- Handles OCR artifacts and formatting irregularities

### CountVectorizer (Structured Documents)

Used for concise, standardized inputs (e.g., job descriptions, clause requirement sets).

- Analyzes **raw term frequency** without embedding overhead
- Efficient for short, predictable text
- Minimizes "formatting noise" from structured templates

---

## 4. Approximate Matching: RapidFuzz

### Method
Levenshtein distance via the `rapidfuzz` Python library.

### Purpose
Handles synonym detection and spelling variation in specialized legal terminology.

### Example Matches

| Document Text | Target Term | Match Type |
|---------------|-------------|-----------|
| "Warranty Deed" | "General Warranty Deed" | Partial synonym |
| "u/s 207" | "Section 207 CrPC" | Abbreviation variant |
| "Bailable Warrant" | "BW" | Acronym expansion |

### Threshold
Partial similarity ratios are computed. Matches above the configured threshold are considered equivalent for scoring purposes.

---

## 5. LLM Feedback Engine: LLaMA 3.2

| Attribute | Detail |
|-----------|--------|
| Model | LLaMA 3.2 (domain-specific deployment) |
| Role | Section-wise improvement suggestion generation |
| Constraint | Non-hallucinating, grounded to source document |
| Output Format | Strict JSON (`SectionName`, `Suggestion`) |

**Why LLaMA 3.2 over GPT-4o for this role:**

LLaMA 3.2's in-situ refinement — working within the original document's context — produces:
- Higher semantic alignment (+9.4 percentage points vs. GPT-4o)
- Preserved tone and narrative integrity
- Fewer hallucinated legal terms or inflated claims

GPT-4o achieves higher raw keyword scores due to broader vocabulary coverage but frequently introduces **tone drift** and **factual inconsistencies** that are unacceptable in legal documentation.

---

## 6. Vectorization Pipeline Summary

```
Input Document
      │
      ▼
  [Text Normalization]
  Lowercase, alphanumeric filter,
  citation string preservation
      │
      ├──────────────────────────────────────┐
      ▼                                      ▼
[KeyBERT]                            [CountVectorizer]
(Unstructured docs)                  (Structured targets)
      │                                      │
      └──────────────┬───────────────────────┘
                     ▼
             [Keyword Score]
                     +
             [Cosine Similarity]
             (MiniLM vectors)
                     │
                     ▼
               [ATS Score]
```

---

*See [`architecture/scoring-engine.md`](scoring-engine.md) for the scoring formula details.*
