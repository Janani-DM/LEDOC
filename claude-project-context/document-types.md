# Supported Document Types & Extraction Rules

## 1. Contracts & Agreements

### Targeted Clauses

The extraction engine is trained to identify and analyze the following clause types:

| Clause Type | Risk Signals to Flag |
|-------------|---------------------|
| Indemnity | Unlimited indemnity exposure, missing caps |
| Limitation of Liability | Absence of liability caps, mutual vs. one-sided |
| Termination | Notice periods, for-cause vs. convenience |
| Renewal & Notice Periods | Auto-renewal traps, inadequate notice windows |
| Governing Law / Jurisdiction | Unfavorable forum, choice-of-law ambiguity |
| Force Majeure | Pandemic / cyber exclusions, vague triggers |
| Payment Terms | Late payment penalties, currency risk |
| Warranties | Implied warranty disclaimers, fitness representations |
| Non-Compete / Non-Solicitation | Scope, geography, duration enforceability |
| Exclusivity | Market lockout risk, carve-outs |
| Dispute Resolution | Arbitration vs. litigation, seat of arbitration |

### Output Format
- Executive summary (audience-tailored)
- Risk register with severity ratings
- Missing clause checklist
- Regulatory compliance flags

---

## 2. Court Filings & Routine Orders

### Mandatory Extraction Components

```
Court Details
  ├── Court Name
  ├── Case Number (FIR No., Session Case No., etc.)
  └── Date of Order

Parties
  ├── Prosecution (State / Complainant)
  └── Accused (Name, custody status)

Presence
  ├── Public Prosecutor / APP
  └── Defense Advocate / Amicus

Hearing Purpose
  └── What is being decided today?

Orders / Directions
  ├── Adjournments
  ├── Warrants (BW / NBW)
  ├── Bail / Custody directives
  ├── Document compliance mandates
  └── Next date

Reasoning
  └── Legal provisions cited (CrPC sections, etc.)
```

### IRAC Mapping

| Routine Order Component | IRAC Equivalent | Focus |
|------------------------|-----------------|-------|
| Brief Background / Purpose | **Issue** | Why is the case listed today? |
| Parties & Legal Standing | **Rule / Context** | Standing, representation, applicable law |
| Reasoning | **Application** | Legal provisions mapped to facts |
| Orders / Directions | **Conclusion** | Clear, unambiguous, actionable mandates |
| Heading & Case Details | **Metadata** | Court name, FIR No., dates |

### Warrant Logic

| Condition | Suggested Action |
|-----------|-----------------|
| Accused absent, bailable offense, first absence | Issue **Bailable Warrant (BW)** |
| Prior BW returned unexecuted | Issue **Non-Bailable Warrant (NBW)** |
| NBW returned unexecuted, accused absconding | **Proclamation under Section 82 CrPC** |

> ⚠️ The AI must explicitly record whether warrants were "executed," "returned unexecuted," or "not received" — based only on the provided case record.

---

## 3. Transcripts & Depositions

### Contradiction & Credibility Analysis
- Identify testimony contradicting prior sworn affidavits or statements
- Flag hesitations, qualifying language, and hedging phrases
- Note demeanor-related annotations where present in transcript

### Timeline Construction
- Build chronological event timelines from witness statements
- Flag inconsistencies in dates, sequences, or described locations

### Output Format
- Direct quotes with paragraph and page citations
- Contradiction matrix (claim vs. prior statement)
- Credibility assessment flags

---

## 4. eDiscovery & Electronically Stored Information (ESI)

### Metadata Extraction

| Field | Description |
|-------|-------------|
| To | All recipients |
| From | Sender identity |
| Date | Timestamp (UTC preferred) |
| Subject | Thread subject line |
| Privilege Flag | Attorney-client / work-product indicator |

### Privilege Protection Protocol
1. Identify communications potentially covered by attorney-client privilege or work-product doctrine
2. Log the **metadata only**: author, recipient, date, privilege type
3. **Never reveal** the privileged content itself
4. Generate a privilege log entry for review

---

## 5. Real Estate & Property Documents

### Priority Document Hierarchy

| Priority | Document | Key Elements |
|----------|----------|-------------|
| 1 | **Title Deed** | Grantor/Grantee, legal description, chain of title |
| 2 | **Encumbrance Certificate** | Liens, mortgages, claims against the property |
| 3 | **Occupancy Certificate** | Regulatory approval for habitation |
| 4 | **Mutation Letter** | Transfer of ownership in municipal records |
| 5 | **Conversion Certificate** | Land use change authorization |

### Legal Land Description Parsing

**Metes and Bounds:**
- Bearings (compass direction)
- Distances (feet/meters)
- Curves (radius, arc length, chord bearing)

**Sectional Surveys:**
- Township and Range designations
- Quarter-section and subdivision boundaries

**RapidFuzz Synonym Matching:**
Uses Levenshtein distance to detect approximate matches in deed terminology.

*Example:* "General Warranty Deed" ↔ "Warranty Deed" → recognized as synonyms

### Form Book Classification

| Category | Document Types |
|----------|---------------|
| **Transactional (Legal) Forms** | Deeds, mortgages, leases, contracts |
| **Pleading and Practice Forms** | Court motions, complaints, answers |

---

*All document types enforce **Zero Hallucination** — missing fields are left blank, never fabricated.*
