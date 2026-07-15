from __future__ import annotations

from pathlib import Path

from backend.ml.extraction.claim_extractor import extract_claims
from backend.ml.ingestion.pdf_parser import extract_text_from_path
from backend.ml.retrieval.cdp_lookup import CDPLookup
from backend.ml.retrieval.news_retrieval import NewsRetriever
from backend.ml.retrieval.public_sources import source_link_evidence
from backend.ml.retrieval.science_grounding import retrieve_science_evidence
from backend.ml.scoring.credibility import compute_score
from backend.ml.types import AnalysisResult, ClaimVerdict
from backend.ml.verification.nli_scorer import score_evidence


class CarbonLensPipeline:
    def __init__(
        self,
        cdp_csv_path: str | Path,
        news_jsonl_path: str | Path,
    ) -> None:
        self.cdp = CDPLookup(cdp_csv_path)
        self.news = NewsRetriever(news_jsonl_path)

    def analyze_text(self, text: str, company: str, report_year: int | None = None) -> AnalysisResult:
        claims = extract_claims(text, company=company, report_year=report_year)
        verdicts: list[ClaimVerdict] = []
        trend_consistency = self.cdp.trend_consistency(company)

        for claim in claims:
            cdp_evidence = self.cdp.retrieve(claim)
            news_evidence = self.news.retrieve(claim)
            science_evidence = retrieve_science_evidence(claim)
            missing_sources: set[str] = set()
            if not cdp_evidence:
                missing_sources.add("cdp")
            if not news_evidence:
                missing_sources.add("news")
            if not science_evidence:
                missing_sources.add("registry")
            if not cdp_evidence:
                missing_sources.add("filing")
            evidence_items = [
                *cdp_evidence,
                *news_evidence,
                *science_evidence,
                *source_link_evidence(claim, missing_sources),
            ]
            scored_evidence = [score_evidence(claim, item) for item in evidence_items]
            science_alignment = self._science_alignment(scored_evidence)
            score, breakdown, verdict = compute_score(
                claim=claim,
                scored_evidence=scored_evidence,
                trend_consistency=trend_consistency,
                science_alignment=science_alignment,
            )
            verdicts.append(
                ClaimVerdict(
                    claim=claim,
                    evidence=scored_evidence,
                    credibility_score=score,
                    verdict=verdict,
                    score_breakdown=breakdown,
                )
            )

        aggregate_score = round(sum(item.credibility_score for item in verdicts) / len(verdicts)) if verdicts else 0
        summary = {
            "claim_count": len(verdicts),
            "supported": sum(1 for item in verdicts if item.verdict == "supported"),
            "contradicted": sum(1 for item in verdicts if item.verdict == "contradicted"),
            "unverified": sum(1 for item in verdicts if item.verdict == "unverified"),
            "vague": sum(1 for item in verdicts if item.verdict == "vague"),
        }
        return AnalysisResult(
            company=company,
            report_year=report_year,
            claims=verdicts,
            aggregate_score=aggregate_score,
            summary=summary,
        )

    def analyze_file(self, path: str | Path, company: str, report_year: int | None = None) -> AnalysisResult:
        return self.analyze_text(extract_text_from_path(path), company=company, report_year=report_year)

    @staticmethod
    def _science_alignment(scored_evidence: list) -> float:
        science_items = [item for item in scored_evidence if item.evidence.source_type == "science"]
        if not science_items:
            return 0.5
        if any(item.nli_label == "entailment" for item in science_items):
            return 0.9
        if any(item.nli_label == "contradiction" for item in science_items):
            return 0.2
        return 0.5


def default_pipeline(project_root: str | Path | None = None) -> CarbonLensPipeline:
    root = Path(project_root) if project_root else Path(__file__).resolve().parents[2]
    data_dir = root / "data" / "sample"
    return CarbonLensPipeline(
        cdp_csv_path=data_dir / "cdp_emissions.csv",
        news_jsonl_path=data_dir / "news_corpus.jsonl",
    )
