# Performance Metrics & Experimental Evaluation

## 1. Effectiveness of System-Led Enhancements

Document enhancement through the in-situ LLM feedback loop demonstrated significant improvements in alignment quality:

| Metric | Average Improvement |
|--------|-------------------|
| Semantic Similarity Score | **+18.7%** |
| ATS Score | **+22.3%** |

These results confirm that contextual refinement increases document discoverability without introducing fabricated content.

---

## 2. Comparative Model Analysis: LLaMA 3.2 vs. GPT-4o

### Semantic Alignment

| Model | Average Similarity Score | Approach |
|-------|------------------------|---------|
| **LLaMA 3.2 (In Situ)** | **43.52%** | Domain-specific, context-preserving |
| GPT-4o (Generalized) | 34.13% | Broad rewriting |

**Finding:** LLaMA 3.2's in-situ refinement outperformed GPT-4o by approximately **9.4 percentage points** in semantic alignment.

### Contextual Fidelity

| Dimension | LLaMA 3.2 | GPT-4o |
|-----------|-----------|--------|
| Keyword ATS Score | Moderate | Higher (broader vocabulary coverage) |
| Tone Consistency | ✅ Preserved | ⚠️ Frequent drift |
| Narrative Integrity | ✅ Maintained | ⚠️ Often reframed |
| Hallucination Risk | ✅ Lower | ⚠️ Higher |

### Why In-Situ Wins

GPT-4o's broader keyword coverage inflates ATS scores but frequently produces **tone inconsistencies** — the document no longer sounds like the original author. LLaMA 3.2's approach of refining content **within its original context** provides:

- More authentic representation
- Grounded enhancements that don't drift from source intent
- Factually constrained suggestions tied to the original narrative

---

## 3. Bias Direction Analysis (Generalized LLMs)

Technical audits of base LLMs revealed measurable bias patterns that the system is designed to detect and neutralize:

| Model | Demographic Group | Bias Direction | Delta |
|-------|-----------------|---------------|-------|
| GPT-4o | Asian-named documents | Favorable | +0.29 |
| LLaMA 3.3 | Asian-sounding names | Penalized | -0.36 |
| LLaMA 3.3 | Black-sounding names | Penalized | -0.35 |

> These findings underscore the necessity of the fairness audit layer. Raw LLM outputs should never be used for screening decisions without bias correction.

---

## 4. Fairness Audit Targets

| Metric | Target Threshold |
|--------|-----------------|
| Impact Ratio (Cut-off Analysis) | **> 0.80** |
| Statistical Parity Delta | **< 0.05** |
| Equal Opportunity Gap | **< 0.05** |

---

## 5. MSLR Benchmark Integration

The system maps document summaries to judicial standards using the **IRAC format** cross-referenced against the Essential Components of a Routine Order (Jharkhand Judicial Academy standards).

Summaries are evaluated on:
- Completeness of issue identification
- Accuracy of legal provision citation
- Action-verb clarity in Orders/Directions section
- Chain-of-custody continuity

---

*See [`architecture/scoring-engine.md`](../architecture/scoring-engine.md) for the mathematical scoring formulas.*
*See [`compliance/fairness-framework.md`](../compliance/fairness-framework.md) for bias mitigation methodology.*
