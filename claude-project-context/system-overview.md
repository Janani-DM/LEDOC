# System Overview & Technical Architecture

## 1. What Is the Legal Document Analyzer?

The **Legal Document Analyzer 2026** is an end-to-end eDiscovery and semantic analysis pipeline designed to process complex legal documents with high precision. It combines transformer-based NLP, fairness-aware scoring, and structured LLM feedback to assist legal professionals in analyzing:

- Court filings and routine orders
- Contracts and agreements
- Real estate and property documents
- Transcripts and depositions
- Electronically Stored Information (ESI)

The system is designed as an **assistive tool** — all outputs require final human review before being recorded or acted upon.

---

## 2. Core Pipeline

```
Raw Document (PDF / DOCX)
        │
        ▼
  [Ingestion Engine]
  pdfplumber / python-docx
        │
        ▼
  [Data Cleansing]
  Regex normalization, citation preservation
        │
        ▼
  [Dual Representation Storage]
  ┌─────────────────┬────────────────────┐
  │  Flattened Text │  Structured JSON   │
  │  (for vectors)  │  (for UI/queries)  │
  └─────────────────┴────────────────────┘
        │
        ▼
  [Hybrid Analysis]
  Semantic scoring + Keyword matching
        │
        ▼
  [LLM Feedback Loop]
  LLaMA 3.2 — grounded, non-hallucinating suggestions
        │
        ▼
  [Human Review]
  Ahlmad / Peshkar / Presiding Officer
        │
        ▼
  Final Output (Summary / Score / Suggestions)
```

---

## 3. Extraction Engine

### PDF Documents
- **Library:** `pdfplumber`
- **Capability:** Recovers text while maintaining spatial orientation of headers and judicial metadata.

### Word Documents
- **Library:** `python-docx`
- **Capability:** Structured clause extraction from Word-based contracts and motions.

---

## 4. Hybrid Analysis Model

The system uses a **dual-model transformer architecture** to reconcile semantic intent with lexical precision:

| Model | Role | Details |
|-------|------|---------|
| `multi-qa-MiniLM-L6-cos-v1` | Semantic Intent | Fine-tuned on 215M Q&A pairs; identifies contextual alignment between document content and legal requirements |
| `all-MiniLM-L6-v2` | Scoring & Compatibility | Balanced representation of deep semantic meaning and surface-level term relevance |

Both models produce **384-dimensional vectors**; cosine similarity is used for document-to-requirement alignment.

---

## 5. Storage & Database

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Metadata index | Firestore DB | Unique ID, timestamp, user email |
| Raw file storage | Firebase Storage | Binary document retention |
| Structured access | JSON schema | UI rendering, metadata queries |
| Vector modeling | Flattened strings | Semantic cosine similarity |

---

## 6. Human-in-the-Loop (HITL)

Automated summaries and grades are **not final**. They must be validated by:

- **Ahlmad** — Administrative court officer responsible for file management
- **Peshkar** — Judicial assistant / court clerk
- **Presiding Officer** — Judge or magistrate

This review ensures the Chain of Custody remains intact and corrects any automated reasoning errors before an order is entered into the official court record.

---

## 7. System Classification

| Attribute | Value |
|-----------|-------|
| EU AI Act Classification | **High-Risk** |
| Oversight Model | Human-in-the-Loop (mandatory) |
| Data Retention | Purpose-limited (GDPR compliant) |
| Bias Testing | Mandatory, continuous |
| Logging | Detailed audit trail required |

---

*See [`architecture/data-pipeline.md`](../architecture/data-pipeline.md) for detailed pipeline specifications.*
*See [`compliance/regulatory-alignment.md`](../compliance/regulatory-alignment.md) for compliance details.*
