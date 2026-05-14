# AI Card Specification

## 1. Purpose

AI Cards address the "Black Box" problem in legal AI by documenting the operational logic, data usage, and risk profile of the Legal Document Analyzer in a standardized, auditable format.

Every deployment of the system generates an AI Card. These are **not optional** — they are a mandatory transparency artifact required by the EU AI Act and the IEEE EAD principles.

---

## 2. Two Formats

### Human-Readable AI Card

Intended for: Legal professionals, judges, compliance officers, data subjects.

Purpose: Review of design decisions, data usage, and risk mitigation strategies in plain language.

### Machine-Processable AI Card

Intended for: Automated system auditing pipelines, compliance tracking tools.

Purpose: Structured data ingestion for audit dashboards and regulatory reporting.

---

## 3. Human-Readable AI Card Template

```markdown
# AI Card — Legal Document Analyzer 2026
**Card Version:** 1.0
**Generated:** [ISO 8601 timestamp]
**Document Session ID:** [UUID]

---

## System Identity
- **System Name:** Legal Document Analyzer 2026
- **Version:** [version]
- **Developer:** [organization]
- **Deployment Context:** [court name / jurisdiction / use case]

## Purpose
This AI system assists legal professionals in analyzing, scoring, and summarizing
legal documents. It is an assistive tool — all outputs require final human review.

## Data Processed
| Data Category | Source | Sensitivity | Retention |
|---------------|--------|-------------|-----------|
| Court orders (text) | Uploaded PDF/DOCX | High | Deleted post-task |
| Contract clauses (text) | Uploaded PDF/DOCX | High | Deleted post-task |
| User email (PII) | System login | Medium | Session only |
| Case metadata | Extracted fields | High | Deleted post-task |

## Potential Bias Triggers
- Name-based demographic signals in document text
- Historical bias in LLM training data (see audit findings)
- Formatting variations correlated with document origin

## Bias Mitigation Applied
- Statistical Parity and Equal Opportunity auditing on all outputs
- Impact Ratio monitoring (threshold: > 0.80)
- Demographic signals neutralized as weight-bearing variables

## Human Oversight
- All AI outputs are advisory only
- Mandatory review by: Ahlmad / Peshkar / Presiding Officer
- No output is recorded or acted upon without human sign-off

## Known Limitations
- System cannot verify facts outside the provided document
- Legal citations must be verified against official sources
- Privilege classification is indicative; legal counsel must confirm

## Accountability Contact
[Designated responsible officer name and contact]
```

---

## 4. Machine-Processable AI Card Schema

```json
{
  "ai_card_version": "1.0",
  "session_id": "uuid-here",
  "generated_at": "2024-03-15T10:30:00Z",
  "system": {
    "name": "Legal Document Analyzer 2026",
    "version": "2026.1.0",
    "classification": "High-Risk (EU AI Act Annex III)"
  },
  "data_processed": [
    {
      "category": "court_order_text",
      "sensitivity": "high",
      "retention_policy": "deleted_post_task",
      "gdpr_basis": "legitimate_interest_legal_proceedings"
    }
  ],
  "fairness_audit": {
    "statistical_parity_delta": 0.03,
    "equal_opportunity_gap": 0.02,
    "impact_ratio": 0.91,
    "threshold_met": true,
    "audit_timestamp": "2024-03-15T10:29:55Z"
  },
  "bias_triggers": [
    "name_based_demographic_signals",
    "llm_training_data_historical_bias"
  ],
  "mitigation_applied": [
    "demographic_signal_neutralization",
    "impact_ratio_monitoring",
    "statistical_parity_enforcement"
  ],
  "human_oversight": {
    "required": true,
    "reviewer_roles": ["ahlmad", "peshkar", "presiding_officer"],
    "sign_off_recorded": false
  },
  "compliance_frameworks": [
    "EU_AI_Act",
    "GDPR",
    "OECD_AI_Principles",
    "IEEE_EAD",
    "IEEE_7010-2020"
  ],
  "outputs_are_advisory": true
}
```

---

## 5. AI Card Lifecycle

```
Document Upload
      │
      ▼
  Session Created
  → AI Card initialized with session ID
      │
      ▼
  Processing Runs
  → Fairness metrics computed and logged
  → Bias triggers identified
      │
      ▼
  Human Review
  → Reviewer identity recorded in card
  → Sign-off timestamp captured
      │
      ▼
  Task Concluded
  → PII and document data deleted
  → AI Card retained for audit period
  → Machine-processable version exported to compliance system
```

---

## 6. Retention of AI Cards

AI Cards (without the underlying document content) are retained for the legally required audit period applicable to the jurisdiction of deployment. The cards themselves do not contain the document text — only metadata, fairness metrics, and process records.

---

*See [`compliance/regulatory-alignment.md`](regulatory-alignment.md) for the regulatory mandates that require AI Cards.*
