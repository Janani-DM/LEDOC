# Regulatory Alignment

## 1. EU AI Act

### Classification: High-Risk

The Legal Document Analyzer is classified as a **High-Risk AI system** under the EU AI Act, due to its application in legal proceedings, document analysis affecting legal rights, and potential use in judicial administration.

### Mandatory Requirements

| Requirement | Implementation |
|-------------|---------------|
| Regular bias testing | Continuous fairness auditing on every scoring batch |
| Detailed logging | Full audit trail for all AI-generated outputs |
| Human-in-the-Loop oversight | Mandatory review by Ahlmad / Peshkar / Presiding Officer |
| Transparency | AI Cards generated for every operational deployment |
| Technical documentation | Architecture, training data scope, and limitation disclosures |
| Conformity assessment | Pre-deployment evaluation against EU AI Act Annex III criteria |

---

## 2. GDPR Compliance

### Data Minimization

Only the minimum necessary data is processed for each legal analysis task:
- Documents are processed for the stated purpose only
- No secondary use of legal document data
- PII is not retained after task completion

### Purpose Limitation

```
Data collected for: [specific legal analysis task]
     ↓
Processed for: that task only
     ↓
Deleted upon: task conclusion
```

### Data Subject Rights

| Right | Implementation |
|-------|---------------|
| Right of Access | Users can request what data was processed |
| Right to Erasure | Data eliminated post-task (default behavior) |
| Right to Explanation | AI Card provides reasoning transparency |
| Data Portability | Structured JSON outputs exportable by data subject |

---

## 3. OECD AI Principles — Five Pillars

| Pillar | System Implementation |
|--------|----------------------|
| **Fairness** | Statistical Parity, Equal Opportunity, Individual Fairness metrics enforced |
| **Safety** | Non-hallucination constraints, HITL review, privilege protection |
| **Human Rights** | Bias auditing prevents discriminatory outcomes; data subject rights respected |
| **Transparency** | AI Cards document all operational logic; outputs are explainable |
| **Accountability** | Human operator remains ultimate decision authority; audit trail maintained |

> A human operator must remain the **ultimate authority** in the decision-making loop. The system is assistive, never determinative.

---

## 4. IEEE Ethically Aligned Design (EAD) — 8 Principles

| Principle | Implementation |
|-----------|---------------|
| **Human Rights** | Fundamental rights of all parties respected; bias actively mitigated |
| **Well-being** | AI serves the broader welfare of the justice system |
| **Accountability** | Clear responsibility chain for AI outputs (system → reviewer → officer) |
| **Transparency** | Explanations provided for every conclusion; AI Cards document logic |
| **Awareness of Misuse** | System designed against harmful application of legal data |
| **Competence** | Operators required to have requisite ethical and technical knowledge |
| **Data Agency** | Individuals empowered with control over their processed personal information |
| **Trustworthiness** | System is reliable, safe, and procedurally fair |

---

## 5. IEEE 7010-2020

**Standard:** Recommended Practice for Assessing the Impact of Autonomous and Intelligent Systems on Human Well-Being.

**Application:** The system is evaluated for its influence on:
- Psychological well-being of parties involved in legal proceedings
- Social connections and access to justice
- Long-term impact on the legal system's fairness and efficiency

---

## 6. Attorney-Client Privilege Protection

The system implements a strict **privilege firewall**:

1. **Detection:** Communications potentially covered by attorney-client privilege or work-product doctrine are identified via author/recipient role analysis
2. **Logging:** Metadata only is logged (author, recipient, date, privilege type)
3. **Content Blackout:** Privileged content is **never** revealed, stored in retrievable form, or passed to the LLM
4. **Privilege Log:** A structured privilege log entry is generated for human review

---

## 7. Compliance Summary Matrix

| Framework | Status | Key Obligation |
|-----------|--------|---------------|
| EU AI Act | ✅ High-Risk compliant | Bias testing, logging, HITL |
| GDPR | ✅ Compliant | Data minimization, purpose limitation |
| OECD AI Principles | ✅ Implemented | All 5 pillars addressed |
| IEEE EAD | ✅ Implemented | All 8 principles addressed |
| IEEE 7010-2020 | ✅ Implemented | Well-being impact assessment |

---

*See [`compliance/fairness-framework.md`](fairness-framework.md) for detailed fairness metric implementation.*
*See [`compliance/ai-card-spec.md`](ai-card-spec.md) for transparency documentation format.*
