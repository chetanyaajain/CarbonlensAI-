# Development Roadmap

## Weeks 1-2: Data Foundation

- Collect 50 target companies with sustainability reports and emissions disclosures.
- Build company alias normalization.
- Label 300 report sentences as claim/non-claim.
- Label 100 claim-evidence pairs as entailment/neutral/contradiction.
- Write the first methodology page in the README.

## Weeks 3-4: NLP Pipeline

- Improve PDF parsing and add OCR fallback for scanned reports.
- Add spaCy entity extraction.
- Fine-tune a DistilBERT claim classifier.
- Add extraction precision/recall reporting.
- Keep the deterministic extractor as fallback.

## Weeks 5-6: Evidence Retrieval

- Load CDP/SBTi data into PostgreSQL.
- Add pgvector and embed report/news/IPCC chunks.
- Implement retrieval evaluation with top-k recall.
- Add company disambiguation tests.

## Weeks 7-8: NLI And Scoring

- Integrate DeBERTa NLI.
- Tune contradiction thresholds.
- Add structured LLM explanations only for uncertain cases.
- Publish before/after metrics for heuristic vs NLI.

## Weeks 9-10: API And UI

- Persist analysis jobs and statuses.
- Add authenticated API keys and Redis-backed rate limiting.
- Connect the Next.js UI to live API responses.
- Add report upload progress and job polling.

## Weeks 11-12: Deployment And Public Proof

- Deploy frontend, API, worker, Redis, Postgres, and object storage.
- Run 10-20 real company reports.
- Publish a short methodology blog post.
- Record a 3-minute demo video.
- Add a portfolio case study with architecture diagram and evaluation metrics.

## Phase 2

- Browser extension for live sustainability-page audits.
- Sector leaderboard.
- Year-over-year report diffing.
- Alerts when a company publishes a new report.
- Public research API with downloadable claim dataset.

