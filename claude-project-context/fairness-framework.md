# Fairness Framework & Bias Auditing

## 1. Why Fairness Matters in Legal AI

Historical bias patterns are inherent in Large Language Model training data. When applied to legal screening — of professional profiles, intake forms, or property records — these biases can produce **discriminatory outcomes** that violate fundamental rights.

The Legal Document Analyzer integrates fairness auditing as a **core architectural component**, not an afterthought.

---

## 2. Core Fairness Metrics

### 2.1 Statistical Parity

**Definition:** Demographic groups must receive favorable outcomes at nearly identical rates.

```
|P(Ŷ=1 | A=0) - P(Ŷ=1 | A=1)| < ε
```

Where `A` is the protected demographic attribute and `ε` is the acceptable tolerance threshold (target: < 0.05).

**Application:** Ensures that documents associated with any demographic group are not systematically scored higher or lower than equivalently qualified documents from other groups.

---

### 2.2 Equal Opportunity

**Definition:** Documents with identical substantive qualifications must receive equal treatment regardless of group identity.

```
|TPR_group_0 - TPR_group_1| < ε
```

Where TPR = True Positive Rate (proportion of genuinely qualifying documents correctly identified as qualifying).

**Application:** The system actively detects and neutralizes "group identity" as a weight-bearing variable in the final score.

---

### 2.3 Individual Fairness

**Definition:** Identical or near-identical documents must receive consistent scores, regardless of incidental non-substantive differences.

**Application:** Ensures that two documents with the same legal merit but different formatting, name appearances, or stylistic choices receive the same ATS Score.

---

## 3. Advanced Bias Auditing

### Impact Ratio (Cut-off Analysis)

The system monitors the **Impact Ratio** — the ratio of favorable outcome rates between the least-favored and most-favored demographic groups:

```
Impact Ratio = P(Ŷ=1 | disadvantaged group) / P(Ŷ=1 | advantaged group)
```

| Target | Value |
|--------|-------|
| Minimum acceptable Impact Ratio | **> 0.80** |

A ratio below 0.80 triggers a mandatory bias review before outputs are released to human reviewers.

---

### Bias Categorization

| Bias Type | Description | Detection Method |
|-----------|-------------|-----------------|
| **Level Bias** | Systematic average score difference between demographic groups | Mean score comparison across groups |
| **Spread Bias** | Different variance in score distributions between groups | Standard deviation analysis per group |

Both types must be measured separately — a system can exhibit Spread Bias without Level Bias, and vice versa.

---

## 4. Known Baseline Biases in Underlying LLMs

Audits of base models have revealed directional biases that the fairness layer is designed to correct:

| Model | Demographic | Direction | Magnitude |
|-------|-------------|-----------|-----------|
| GPT-4o | Asian-named documents | Favorable | +0.29 |
| LLaMA 3.3 | Asian-sounding names | Penalized | -0.36 |
| LLaMA 3.3 | Black-sounding names | Penalized | -0.35 |

> ⚠️ These biases exist in generalized models and demonstrate why raw LLM output must never be used for screening decisions without a fairness correction layer.

---

## 5. Technical Bias Mitigation

### Pre-Processing
- Demographic signals (names, addresses, gender markers) are analyzed for their influence on embeddings
- Documents are scored on substantive content only

### In-Processing
- Fairness constraints are applied during the scoring pipeline
- Group identity is actively excluded as a weight-bearing variable

### Post-Processing
- Score distributions are audited across demographic groups before release
- Any result set with Impact Ratio < 0.80 is flagged and held for human review

---

## 6. Audit Trail Requirements

Every scoring run must produce an audit record containing:

- Input document IDs evaluated
- Demographic group inference (where applicable and consented)
- Statistical Parity delta for the batch
- Equal Opportunity gap for the batch
- Impact Ratio computed
- Human reviewer sign-off

---

*See [`compliance/ai-card-spec.md`](ai-card-spec.md) for how bias data is documented in AI Cards.*
*See [`docs/performance-metrics.md`](../docs/performance-metrics.md) for experimental bias measurements.*
