# Architecture

Carbon Lens AI is designed as a five-stage AI system with a product UI and public API on top.

## Layer 1: Ingestion

Inputs:

- PDF upload
- TXT report input
- Future URL scraper with Playwright
- Scheduled imports from CDP, SBTi, EDGAR, and news sources

The MVP supports TXT directly and PDF through `pdfplumber` when backend dependencies are installed.

## Layer 2: Claim Extraction

The extractor identifies climate-related sentences and converts them into structured claim objects:

```json
{
  "text": "Company reduced Scope 1 and Scope 2 emissions by 30% between 2021 and 2023.",
  "claim_type": "quantitative_historical",
  "entities": {
    "percentages": [30],
    "years": [2021, 2023],
    "scopes": [1, 2],
    "direction": "decrease"
  }
}
```

Production upgrade:

- spaCy transformer pipeline for sentence/entity detection.
- Few-shot LLM extraction with strict JSON schema.
- DistilBERT classifier fine-tuned on manually labeled corporate sustainability sentences.

## Layer 3: Evidence Retrieval

Evidence retrieval is routed by claim type:

- Historical quantitative claims use structured emissions lookup.
- Target claims use SBTi and IPCC grounding.
- Vague claims are scored for verifiability.
- Process claims use news/report retrieval and require external corroboration.

The MVP uses CSV/JSONL retrieval. Production uses PostgreSQL plus pgvector for semantic search over news, filings, report chunks, and science documents.

## Layer 4: Verification And Scoring

Each claim-evidence pair is scored as:

- `entailment`: evidence supports the claim.
- `neutral`: evidence is relevant but inconclusive.
- `contradiction`: evidence conflicts with the claim.

Production model:

- `cross-encoder/nli-deberta-v3-base` for first-pass NLI.
- Structured LLM escalation only when confidence is low or evidence is multi-hop.
- Cached LLM responses keyed by claim/evidence hash.

The final credibility score is weighted:

```yaml
specificity: 0.30
evidence_alignment: 0.40
trend_consistency: 0.20
science_alignment: 0.10
```

## Layer 5: Product And API

FastAPI exposes:

- `POST /api/analyze/text`
- `POST /api/analyze/pdf`
- `POST /api/analyze/jobs`
- `GET /api/companies/{company_slug}/sample`

The UI is a Next.js analyst workspace with:

- Company score ring
- Claim-level verdict cards
- Evidence side panel
- Year-over-year credibility trend
- Sector comparison bars

## Deployment Shape

Local:

- Docker Compose
- FastAPI API
- Celery worker
- Redis
- PostgreSQL with pgvector
- Next.js frontend

Production:

- API and worker on Railway, Render, or Fly.io
- Frontend on Vercel
- PostgreSQL with pgvector on Supabase, Neon, or Railway
- Redis on Upstash or Railway
- PDF storage on Cloudflare R2 or S3
- CI through GitHub Actions

