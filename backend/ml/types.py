from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal


ClaimType = Literal[
    "quantitative_historical",
    "quantitative_target",
    "qualitative_vague",
    "process_claim",
]

EvidenceSource = Literal["cdp", "news", "science", "filing", "registry", "report"]
NliLabel = Literal["entailment", "neutral", "contradiction"]
Verdict = Literal["supported", "unverified", "contradicted", "vague"]


@dataclass(frozen=True)
class Claim:
    id: str
    text: str
    company: str
    report_year: int | None
    claim_type: ClaimType
    entities: dict[str, Any]
    page_number: int | None = None
    extraction_confidence: float = 0.75
    specificity_score: float = 0.0


@dataclass(frozen=True)
class EvidenceItem:
    source_type: EvidenceSource
    source_name: str
    excerpt: str
    url: str | None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ScoredEvidence:
    evidence: EvidenceItem
    nli_label: NliLabel
    nli_confidence: float
    explanation: str


@dataclass(frozen=True)
class ClaimVerdict:
    claim: Claim
    evidence: list[ScoredEvidence]
    credibility_score: int
    verdict: Verdict
    score_breakdown: dict[str, float]


@dataclass(frozen=True)
class AnalysisResult:
    company: str
    report_year: int | None
    claims: list[ClaimVerdict]
    aggregate_score: int
    summary: dict[str, Any]
