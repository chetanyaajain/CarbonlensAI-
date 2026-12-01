<div align="center">

<img src="docs/assets/banner.svg" alt="Carbon Lens AI: claim-by-claim credibility for climate reports" width="100%">

<p>
  <a href="https://github.com/chetanyaajain/CarbonlensAI-/actions/workflows/ci.yml"><img src="https://github.com/chetanyaajain/CarbonlensAI-/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <img src="https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.11">
  <img src="https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI">
  <img src="https://img.shields.io/badge/Next.js-000000?style=flat-square&logo=nextdotjs&logoColor=white" alt="Next.js">
  <img src="https://img.shields.io/badge/TypeScript-3178C6?style=flat-square&logo=typescript&logoColor=white" alt="TypeScript">
  <img src="https://img.shields.io/badge/PostgreSQL-pgvector-4169E1?style=flat-square&logo=postgresql&logoColor=white" alt="PostgreSQL">
  <img src="https://img.shields.io/badge/Docker_Compose-2496ED?style=flat-square&logo=docker&logoColor=white" alt="Docker Compose">
</p>

<p>
  <a href="#how-a-claim-is-scored">Scoring</a> ·
  <a href="#architecture">Architecture</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#api">API</a> ·
  <a href="#what-is-real-today">What is real today</a>
</p>

</div>

---

Companies publish climate claims every year: *"We reduced Scope 3 emissions by 18%."* *"Net zero by 2040."* *"Committed to a greener future."* Some can be checked and some can't, and telling them apart is still mostly manual work for analysts, journalists and researchers.

**Carbon Lens AI reads a sustainability report and returns a claim-by-claim audit.** It pulls out every climate claim and labels its type. It checks the claim against emissions data and public sources, then gives it a 0–100 credibility score, a verdict, and the links an analyst needs to check it themselves.

## What you get

| | |
|---|---|
| **Claim extraction** | Climate sentences pulled from PDF or TXT reports: emissions, net zero, renewables, Scope 1/2/3 |
| **Claim types** | `quantitative_historical` · `quantitative_target` · `qualitative_vague` · `process_claim` |
| **Evidence** | CDP-style emissions rows for known companies, and CDP, SBTi, SEC EDGAR, IPCC AR6 and GDELT links for every claim |
| **Verdicts** | `supported` · `unverified` · `contradicted` · `vague`, each with its evidence excerpts |
| **Analyst dashboard** | Credibility ring, claim cards, evidence side panel, search and filter, company comparison, JSON export |

## How a claim is scored

```text
score = 0.30 · specificity          # metric, year, scope, methodology present?
      + 0.40 · evidence alignment   # does evidence support or contradict it?
      + 0.20 · trend consistency    # does the emissions trend agree?
      + 0.10 · science alignment    # consistent with IPCC / SBTi benchmarks?
```

| Verdict | Rule (from [`credibility.py`](backend/ml/scoring/credibility.py)) |
|---|---|
| `contradicted` | Any evidence contradicts the claim with confidence ≥ 0.70 |
| `vague` | Claim classified `qualitative_vague` (its specificity is capped at 0.25) |
| `supported` | Evidence supports it with confidence ≥ 0.70 **and** score ≥ 65 |
| `unverified` | Everything else, including any company not in the local dataset |

**An unknown company is never marked "supported".** With no structured evidence, a claim stays `unverified` and gets authoritative links for a human to follow. The weights also appear in [`config/scoring.yaml`](config/scoring.yaml), but the engine currently hard-codes the same values.

## Architecture

```mermaid
flowchart TD
  A["PDF / TXT report"] --> B["pdf_parser<br/>text extraction"]
  B --> C["claim_extractor<br/>climate sentences"]
  C --> D["claim_classifier<br/>type + specificity"]
  D --> E{"Evidence retrieval"}
  E --> E1["cdp_lookup<br/>sample emissions rows"]
  E --> E2["science_grounding<br/>IPCC / SBTi"]
  E --> E3["public_sources<br/>CDP · EDGAR · SBTi links"]
  E --> E4["news_retrieval<br/>GDELT · sample corpus"]
  E1 & E2 & E3 & E4 --> F["nli_scorer<br/>support / contradiction"]
  F --> G["credibility<br/>score + verdict"]
  G --> H["FastAPI JSON"] --> I["Next.js dashboard"]
```

Each stage is a separate module under [`backend/ml/`](backend/ml), wired together by [`pipeline.py`](backend/ml/pipeline.py). More detail is in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), and the source catalogue is in [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md).

## Quick start

```bash
git clone https://github.com/chetanyaajain/CarbonlensAI-.git
cd CarbonlensAI-
make test    # pipeline tests, standard library only
make demo    # runs the pipeline on the bundled Acme Energy sample report
```

<details>
<summary><b>Run the full stack with Docker</b></summary>

```bash
cp .env.example .env
docker compose up --build
```

| Service | URL |
|---|---|
| Dashboard | http://localhost:3000 |
| API docs | http://localhost:8000/docs |
| Health | http://localhost:8000/health |

Compose starts PostgreSQL (pgvector image), Redis, the API, a Celery worker and the frontend.

</details>

<details>
<summary><b>Run without Docker</b></summary>

```bash
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r backend/requirements.txt
make api                       # uvicorn on :8000

cd frontend && npm install
npm run dev                    # Next.js on :3000
```

</details>

## API

<details>
<summary><b>Endpoints and examples</b></summary>

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/health` | Liveness |
| `POST` | `/api/analyze/text` | Analyse pasted report text |
| `POST` | `/api/analyze/pdf` | Analyse an uploaded PDF or TXT (multipart) |
| `POST` | `/api/analyze/jobs` | **Placeholder:** returns a job id but does not run anything yet |
| `GET` | `/api/companies/{slug}/sample` | Sample analysis for a bundled company |
| `POST` | `/api/api-keys/dev` | Issue a development API key |

```bash
curl -X POST http://localhost:8000/api/analyze/text \
  -H "Content-Type: application/json" \
  -d '{"company": "Acme Energy", "report_year": 2024,
       "text": "Acme Energy reduced Scope 1 and Scope 2 emissions by 30% between 2021 and 2023."}'

curl -X POST http://localhost:8000/api/analyze/pdf \
  -F "company=Acme Energy" -F "report_year=2024" \
  -F "file=@data/sample/acme_energy_report.txt;type=text/plain"
```

Public requests are rate-limited per hour (`PUBLIC_RATE_LIMIT_PER_HOUR`, `AUTH_RATE_LIMIT_PER_HOUR`).

</details>

## Project structure

```text
backend/app/        FastAPI: routes, config, security, rate limiting, models, schemas
backend/ml/         ingestion · extraction · retrieval · verification · scoring · pipeline.py
backend/tasks/      Celery task (defined, not yet dispatched by the API)
backend/tests/      pipeline tests
frontend/           Next.js: overview, company/[slug], compare; claim, evidence and ring components
config/scoring.yaml score weights and thresholds (mirrors the code)
data/sample/        sample report, CDP-style emissions CSV, news corpus
docs/               architecture, data sources, roadmap
```

## What is real today

| Working | Not yet |
|---|---|
| Text and PDF/TXT analysis endpoints | Live CDP / SBTi / EDGAR ingestion (sample data plus verification links for now) |
| Rule-based claim extraction and classification | Transformer NLI: contradiction detection is a heuristic in `nli_scorer.py` |
| Evidence links for every claim, any company | Embeddings in pgvector: the database image is ready, but nothing is stored yet |
| Scoring and verdicts with tests (CI runs them) | Background jobs: `/api/analyze/jobs` is a placeholder |
| Dashboard with comparison and JSON export | Entity matching by CIK / ticker / LEI |

Carbon Lens AI is an analytical assistant. It surfaces claims, evidence signals and sources for a human to review. It does not make legal findings of greenwashing.

## Roadmap

- [ ] Load scoring weights from `config/scoring.yaml` so tuning doesn't need a code change
- [ ] Wire `/api/analyze/jobs` to the existing Celery task and add a status endpoint
- [ ] Replace the heuristic NLI with a DeBERTa NLI model, and evaluate it on labelled claims
- [ ] Ingest real CDP and SBTi datasets into PostgreSQL with company alias matching
- [ ] Sentence-transformer retrieval over report, news and science passages in pgvector

See [docs/ROADMAP.md](docs/ROADMAP.md).
