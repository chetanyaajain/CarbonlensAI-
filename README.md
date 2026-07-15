# Carbon Lens AI

**Carbon Lens AI** is an AI-powered sustainability report auditor. It helps users upload a company climate or ESG report, extracts the climate claims inside it, checks those claims against evidence sources, and returns a clear claim-by-claim credibility report.

The goal is simple: companies make climate claims every year, but checking whether those claims are specific, measurable, and supported by evidence is still mostly manual. Carbon Lens AI turns that workflow into a structured AI system.

---

## What The Project Does

Carbon Lens AI reads a sustainability report and answers questions like:

- What climate claims did the company make?
- Are the claims specific or vague?
- Do the claims mention measurable numbers, years, scopes, or targets?
- Is there evidence that supports or contradicts the claim?
- Which public sources should be opened to verify the claim?
- What is the credibility score for each claim?

The app returns:

- Extracted climate claims
- Claim type labels
- Credibility scores
- Verdicts such as `supported`, `unverified`, `contradicted`, or `vague`
- Evidence excerpts
- Source links for verification
- JSON export for researchers or analysts

---

## Why This Matters

Corporate sustainability reports often contain claims like:

> "We reduced Scope 3 emissions by 18%."

> "We will reach net-zero emissions by 2040."

> "We are committed to a greener future."

Some claims are measurable and can be checked. Others are vague, incomplete, or difficult to verify. Journalists, ESG analysts, climate researchers, investors, NGOs, and regulators spend a lot of time manually checking these statements.

Carbon Lens AI demonstrates how AI/ML can support that process with a transparent, evidence-first workflow.

---

## Key Features

### Report Upload

- Upload a sustainability report as PDF or TXT.
- Paste report text directly if you want a quick test.
- Analyze reports from any climate or ESG company.

### Claim Extraction

- Finds climate-related sentences in long report text.
- Focuses on emissions, carbon, net zero, renewable energy, sustainability, Scope 1, Scope 2, and Scope 3 claims.

### Claim Classification

Claims are classified into:

- `quantitative_historical`: past measurable claim
- `quantitative_target`: future target or commitment
- `qualitative_vague`: broad or aspirational language
- `process_claim`: action or implementation claim

### Evidence And Verification Links

Each claim includes evidence rows and verification links. Current source types include:

- CDP public data search
- SBTi target registry
- SEC EDGAR filing search
- IPCC AR6 climate benchmarks
- GDELT climate/news lookup
- Local sample emissions rows for demo companies

### Credibility Scoring

Each claim gets a score from 0 to 100 based on:

- Specificity
- Evidence alignment
- Emissions trend consistency
- Science-target alignment

The scoring weights are documented in [config/scoring.yaml](config/scoring.yaml).

### Analyst Dashboard

The frontend includes:

- Company audit summary
- Animated credibility ring
- Claim cards
- Evidence side panel
- Verification source links
- Search/filter
- JSON export
- PDF/TXT upload UI
- Professional 3D-style motion and dashboard polish

---

## Tech Stack

### Frontend

- Next.js
- React
- TypeScript
- Lucide icons
- Custom responsive CSS

### Backend

- Python
- FastAPI
- Pydantic
- SQLAlchemy models
- Celery worker entry point
- Redis-ready async architecture

### AI/ML Pipeline

- Rule-based claim extraction MVP
- Claim classification logic
- Structured emissions lookup
- News/source retrieval
- Science-target grounding
- Heuristic NLI-style contradiction scoring
- Credibility scoring engine

### Infrastructure

- Docker Compose
- PostgreSQL with pgvector-ready design
- Redis
- GitHub Actions CI

---

## Architecture

```mermaid
flowchart TD
  A["PDF or TXT Sustainability Report"] --> B["Text Extraction"]
  B --> C["Climate Claim Extraction"]
  C --> D["Claim Classification"]
  D --> E["Evidence Retrieval"]
  E --> E1["CDP / Emissions Data"]
  E --> E2["SBTi / IPCC Benchmarks"]
  E --> E3["SEC EDGAR / Public Filings"]
  E --> E4["GDELT / News Lookup"]
  E1 --> F["Contradiction + Support Scoring"]
  E2 --> F
  E3 --> F
  E4 --> F
  F --> G["Credibility Score"]
  G --> H["FastAPI JSON Response"]
  H --> I["Next.js Dashboard"]
```

Detailed architecture notes are available in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

---

## How Verification Works

For every extracted claim, the system tries to attach evidence.

If the company exists in the bundled sample emissions dataset, Carbon Lens AI compares the claim against local CDP-style emissions rows.

If the company is not in the local dataset, the system still returns authoritative verification links so the user can inspect primary or public sources manually:

- CDP public data search for emissions disclosures
- SEC EDGAR search for regulatory filings
- SBTi registry for science-based target status
- IPCC report links for climate benchmark context
- GDELT links for news and controversy checks

This keeps the result honest. Unknown companies are marked as `unverified` unless there is local structured evidence to support or contradict the claim.

---

## Example Workflow

1. Open the dashboard.
2. Click **Analyze report**.
3. Upload a PDF/TXT report or paste report text.
4. Enter the company name and report year.
5. Run the audit.
6. Review extracted claims.
7. Click a claim to see evidence and source links.
8. Export the result as JSON.

---

## Quick Start

```bash
git clone https://github.com/chetanyaajain/CarbonlensAI.git
cd CarbonlensAI
```

Run backend smoke tests:

```bash
make test
```

Run the pipeline demo:

```bash
make demo
```

---

## Run Locally With Docker

```bash
cp .env.example .env
docker compose up --build
```

Open:

- Frontend: http://localhost:3000
- API docs: http://localhost:8000/docs
- Health check: http://localhost:8000/health

---

## Run Locally Without Docker

Backend:

```bash
python3.11 -m venv .venv311
source .venv311/bin/activate
pip install -r backend/requirements.txt
uvicorn backend.app.main:app --reload --port 8000
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

Then open:

```text
http://localhost:3000
```

---

## API Endpoints

### Health Check

```http
GET /health
```

### Analyze Text

```http
POST /api/analyze/text
```

Example:

```bash
curl -X POST http://localhost:8000/api/analyze/text \
  -H "Content-Type: application/json" \
  -d '{
    "company": "Acme Energy",
    "report_year": 2024,
    "text": "Acme Energy reduced Scope 1 and Scope 2 emissions by 30% between 2021 and 2023."
  }'
```

### Analyze PDF Or TXT Upload

```http
POST /api/analyze/pdf
```

Example:

```bash
curl -X POST http://localhost:8000/api/analyze/pdf \
  -F "company=Acme Energy" \
  -F "report_year=2024" \
  -F "file=@data/sample/acme_energy_report.txt;type=text/plain"
```

---

## Project Structure

```text
carbon-lens-ai/
  backend/
    app/
      api/              FastAPI routes
      core/             config, security, rate limiting
      models/           SQLAlchemy models
      schemas/          Pydantic schemas
    ml/
      extraction/       claim extraction and classification
      ingestion/        PDF/TXT parsing
      retrieval/        emissions, news, science, source links
      scoring/          credibility score logic
      verification/     NLI-style evidence scoring
    tasks/              Celery worker entry point
    tests/              backend smoke tests
  frontend/
    app/                Next.js app routes
    components/         dashboard components
    lib/                types and sample data mapping
  data/sample/          small local demo dataset
  docs/                 architecture, roadmap, interview guide
  docker/               Dockerfiles
  config/scoring.yaml   score weights and thresholds
```

---

## Data Sources

Current demo/source integrations:

- [CDP Open Data Portal](https://data.cdp.net/)
- [CDP Data](https://cdp.net/en/data)
- [Science Based Targets initiative](https://sciencebasedtargets.org/companies-taking-action)
- [SEC EDGAR Search](https://www.sec.gov/edgar/search/)
- [SEC EDGAR APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)
- [IPCC AR6 WGIII](https://www.ipcc.ch/report/ar6/wg3/)
- [GDELT Project](https://www.gdeltproject.org/)

---

## What Is Implemented Now

- Working PDF/TXT upload endpoint
- Working text analysis endpoint
- Working dashboard
- Evidence links in the UI
- JSON export
- Unknown-company fallback verification links
- Sample emissions dataset
- Sample news/source corpus
- Backend tests
- Frontend build and typecheck
- Docker-ready architecture

---

## Current Limitations

This is an MVP, not a legal or regulatory decision system.

Important limitations:

- The bundled emissions data is small sample data.
- Unknown companies are linked to public verification sources but are not automatically fully validated against live CDP/SEC databases yet.
- The current contradiction detector is a lightweight heuristic implementation.
- Production use should add live dataset ingestion, stronger entity matching, and model evaluation.

The project is designed so these upgrades can be added cleanly.

---

## Production Upgrade Plan

Planned improvements:

- Ingest real CDP/SBTi datasets into PostgreSQL.
- Add company alias matching using CIK, ticker, LEI, and fuzzy matching.
- Store report/news/science embeddings in pgvector.
- Add sentence-transformer retrieval.
- Add DeBERTa NLI contradiction detection.
- Add structured LLM explanations for uncertain cases.
- Add background job queue for long PDF reports.
- Add authenticated API keys and usage limits.
- Add historical company audit pages.
- Add benchmark dashboards by sector.

---

## Why This Is A Strong AI/ML Project

This project demonstrates:

- NLP pipeline design
- Claim extraction
- Claim classification
- Evidence retrieval
- RAG-style source grounding
- Contradiction detection
- Backend API design
- File upload handling
- Async system architecture
- Database schema thinking
- Frontend product design
- Deployment readiness

It is not a basic chatbot, image classifier, or CRUD app. It solves a real-world information verification problem with practical AI engineering.

---

## Resume Description

**Carbon Lens AI**  
Built an AI-powered sustainability report auditor that extracts climate claims from PDF/TXT reports, classifies claims by verification type, retrieves evidence from emissions/science/filing/news sources, and produces claim-level credibility scores with transparent source links. Implemented a FastAPI backend, modular NLP pipeline, PDF upload workflow, evidence scoring engine, and professional Next.js analyst dashboard with JSON export.

---

## Disclaimer

Carbon Lens AI is an analytical assistant. It does not make legal conclusions about whether a company is guilty of greenwashing. It surfaces claims, evidence signals, and verification links so analysts can review them more efficiently.

