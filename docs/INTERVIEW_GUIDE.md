# Interview Guide

## 90-Second Explanation

Companies publish sustainability reports with claims like "we reduced Scope 3 emissions by 18%" or "we will reach net zero by 2040." Those claims are usually checked manually by journalists and ESG analysts. I built Carbon Lens AI to automate that workflow at claim level. It extracts claims from reports, classifies the verification strategy, retrieves evidence from emissions disclosures, news, and science-target sources, runs contradiction detection, and returns a credibility score with the exact evidence trail. The system is built as a production-style app with FastAPI, async worker architecture, PostgreSQL/pgvector readiness, and a Next.js analyst dashboard.

## Questions You Should Be Ready For

### How do you detect contradiction?

A claim and evidence item are paired and scored as entailment, neutral, or contradiction. In the MVP I use deterministic directional checks over structured emissions data. In production I would use a DeBERTa NLI cross-encoder and escalate uncertain cases to a structured LLM call.

### Why not just ask an LLM?

Because the output needs to be reproducible, source-grounded, and measurable. LLMs are useful for extraction and explanation, but structured emissions lookup and NLI scoring make the verdict auditable.

### How do you reduce false positives?

Separate vague claims from factual claims, require source excerpts for every verdict, keep confidence thresholds conservative, and evaluate against a manually labeled claim-evidence set.

### What is the hardest engineering problem?

Company identity resolution. Corporate reports use brand names, CDP may use legal names, EDGAR uses CIKs, and subsidiaries complicate emissions ownership. The alias table and matching tests matter as much as the model.

### How would you scale it?

Batch report ingestion, queue analysis jobs through Celery, run embedding/NLI inference in worker pools, cache LLM explanations by claim-evidence hash, persist precomputed scores, and expose read-heavy endpoints through CDN/API caching.

### What metrics would you report?

- Claim extraction precision/recall.
- Contradicted-class precision/recall for NLI.
- Retrieval top-k recall.
- End-to-end report latency.
- LLM escalation rate and cost per report.
- Percentage of verdicts with source-backed evidence.

## Challenges And Solutions

- PDF layout variance: use PyMuPDF/pdfplumber first, OCR fallback for scans, and layout heuristics for multi-column reports.
- Name disambiguation: combine aliases, ticker/CIK/LEI mapping, and rapidfuzz matching with human review for ambiguous joins.
- Green claims can be technically true but misleading: add revenue/production intensity checks and divestiture flags.
- LLM cost: use LLMs only after retrieval and NLI confidence checks.
- Bias and legal risk: present evidence-backed signals, not legal accusations.

