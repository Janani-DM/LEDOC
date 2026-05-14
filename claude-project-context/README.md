# ⚖️ Legal Document Analyzer 2026

> An end-to-end eDiscovery and semantic analysis pipeline for legal professionals — powered by LLMs, fairness-aware scoring, and Human-in-the-Loop oversight.

---

## 📁 Project Structure

```
legal-document-analyzer/
├── README.md                        ← You are here
├── docs/
│   ├── system-overview.md           ← Architecture, pipeline, data flow
│   ├── document-types.md            ← Supported document categories & extraction rules
│   └── performance-metrics.md      ← Evaluation results & model comparisons
├── architecture/
│   ├── scoring-engine.md            ← ATS scoring, semantic similarity, KeyBERT
│   ├── nlp-models.md                ← Transformer models & vectorization strategy
│   └── data-pipeline.md            ← Ingestion, cleansing, storage, dual representation
├── compliance/
│   ├── fairness-framework.md        ← Statistical Parity, Equal Opportunity, bias audits
│   ├── regulatory-alignment.md      ← EU AI Act, GDPR, IEEE EAD, OECD Principles
│   └── ai-card-spec.md             ← AI Card format (human-readable & machine-processable)
├── procedures/
│   ├── court-orders.md              ← Routine order extraction & IRAC mapping
│   ├── real-estate-docs.md          ← Property document verification & deed parsing
│   ├── ediscovery.md               ← ESI filtering, privilege protection, metadata
│   └── contracts.md                 ← Clause extraction & risk identification
└── prompts/
    ├── prompt-engineering.md        ← Grounded prompt construction & output format
    └── llm-constraints.md          ← Non-hallucination rules & feedback principles
```

---

## 🚀 Quick Start

| Role | Start Here |
|------|-----------|
| Legal Professional | [`docs/system-overview.md`](docs/system-overview.md) → [`procedures/`](procedures/) |
| Developer / Integrator | [`architecture/data-pipeline.md`](architecture/data-pipeline.md) → [`architecture/scoring-engine.md`](architecture/scoring-engine.md) |
| Compliance Officer | [`compliance/fairness-framework.md`](compliance/fairness-framework.md) → [`compliance/regulatory-alignment.md`](compliance/regulatory-alignment.md) |
| AI/ML Engineer | [`architecture/nlp-models.md`](architecture/nlp-models.md) → [`prompts/prompt-engineering.md`](prompts/prompt-engineering.md) |

---

## ⚠️ Critical Guardrails

- **Zero Hallucination** — The system extracts only what is present in source documents. Missing fields are left blank.
- **Human-in-the-Loop** — All AI outputs require final review by a qualified legal professional (Ahlmad, Peshkar, or Presiding Officer).
- **High-Risk AI Classification** — This system is classified as High-Risk under the EU AI Act. Mandatory bias testing, logging, and human oversight apply.
- **Attorney-Client Privilege** — Privileged content is flagged and logged by metadata only; the content itself is never revealed.

---

## 🧩 Core Capabilities

- 📄 Contract clause extraction & risk analysis
- 🏛️ Court order summarization via IRAC methodology
- 🏠 Real estate & property document verification
- 🔍 eDiscovery ESI filtering with privilege protection
- 📊 ATS-style legal relevance scoring
- ⚖️ Fairness-audited AI outputs
