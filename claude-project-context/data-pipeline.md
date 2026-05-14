# Data Pipeline — Ingestion, Cleansing & Storage

## 1. End-to-End Pipeline

```
┌─────────────────────────────────────────────────────────┐
│                     INGESTION LAYER                     │
│                                                         │
│   PDF → pdfplumber        DOCX → python-docx            │
│   (preserves spatial      (structured clause            │
│    headers & metadata)     extraction)                  │
└─────────────────────────┬───────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│                    CLEANSING LAYER                      │
│                                                         │
│  • Lowercase conversion                                 │
│  • Spacing normalization                                │
│  • Alphanumeric filtering (regex)                       │
│  • ⚠️ Citation string preservation (see §2.1)           │
└─────────────────────────┬───────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│                   STORAGE LAYER                         │
│                                                         │
│   Firestore DB          Firebase Storage                │
│   (metadata index)      (binary files)                  │
│   ID, timestamp,        PDF / DOCX originals            │
│   user email                                            │
└─────────────────────────┬───────────────────────────────┘
                          │
                          ▼
┌──────────────────────────────────────────────────────────┐
│               DUAL REPRESENTATION LAYER                  │
│                                                          │
│   Flattened Text             Structured JSON             │
│   ─────────────              ─────────────               │
│   Consolidated string        Categorized metadata:       │
│   optimized for vector-      - Case Number               │
│   based cosine similarity    - Parties                   │
│                              - Orders                    │
│                              Dynamic switching between   │
│                              scoring and queries         │
└──────────────────────────────────────────────────────────┘
```

---

## 2. Ingestion Engine

### PDF Ingestion — `pdfplumber`

- Recovers text from binary PDF format
- Maintains **spatial orientation** of headers and judicial metadata
- Handles multi-column layouts common in court filings
- Extracts table content for structured documents

### DOCX Ingestion — `python-docx`

- Extracts structured clause text from Word-format contracts and motions
- Preserves section hierarchy (headings, subheadings, paragraphs)
- Captures tracked changes and comments where present

---

## 3. Data Cleansing Protocols

### Standard Normalization

```python
# Applied to all ingested text
text = text.lower()
text = re.sub(r'[^a-z0-9\s]', '', text)  # alphanumeric only
text = re.sub(r'\s+', ' ', text).strip()  # normalize whitespace
```

### ⚠️ Citation Preservation — Critical Caveat

Regex cleaning patterns **must explicitly ignore** legal citation strings. Removing these sequences results in **critical data loss and legal invalidity**.

**Protected patterns include:**

| Pattern Type | Examples |
|-------------|---------|
| CrPC / IPC section references | `Section 302`, `u/s 207`, `s. 82 CrPC` |
| Year-based case IDs | `1973`, `2024 SCC` |
| FIR numbers | `FIR No. 123/2024` |
| Article citations | `Article 73` |

```python
# Example: Preserve citations while cleaning
CITATION_PATTERN = r'(section\s*\d+|u/s\s*\d+|\d{4}|fir\s*no\.?\s*\d+)'
citations = re.findall(CITATION_PATTERN, text, re.IGNORECASE)
# ... clean text, then reinsert preserved citations
```

---

## 4. Dual Representation Strategy

The system maintains every document in **two simultaneous formats** for different downstream uses:

### Flattened Text (Vector Modeling)

- Consolidated single string
- Optimized for Sentence-Transformer encoding
- Used for cosine similarity calculations
- Passed to KeyBERT for keyword extraction

### Structured JSON (Queries & UI)

```json
{
  "case_number": "Session Case No. 45/2024",
  "court": "Court of Sessions Judge, District X",
  "date": "2024-03-15",
  "parties": {
    "prosecution": "State vs.",
    "accused": "John Doe"
  },
  "orders": [
    {
      "type": "warrant",
      "category": "NBW",
      "status": "issued"
    }
  ],
  "next_date": "2024-04-10"
}
```

Dynamic switching between formats is enabled at query time — unstructured scoring uses the flattened text; structured lookups use the JSON schema.

---

## 5. Metadata Schema (Firestore)

| Field | Type | Description |
|-------|------|-------------|
| `doc_id` | String (UUID) | Unique document identifier |
| `timestamp` | Timestamp | Upload/processing time (UTC) |
| `user_email` | String | Uploader identity (PII-protected) |
| `doc_type` | Enum | `court_order`, `contract`, `deed`, `transcript`, `esi` |
| `ats_score` | Float | Computed alignment score |
| `privilege_flag` | Boolean | Attorney-client privilege indicator |

---

## 6. Data Retention & PII Handling

In accordance with GDPR **Purpose Limitation**:

- PII is processed strictly for the stated legal analysis task
- Data is **eliminated** once the specific analysis is concluded
- No cross-task or cross-user data persistence
- Privilege-flagged content metadata is logged; content itself is never stored in retrievable form

---

*See [`compliance/regulatory-alignment.md`](../compliance/regulatory-alignment.md) for full GDPR and EU AI Act compliance details.*
