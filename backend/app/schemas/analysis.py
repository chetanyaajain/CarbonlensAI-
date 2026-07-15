from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class AnalyzeTextRequest(BaseModel):
    company: str = Field(min_length=2, examples=["Acme Energy"])
    report_year: int | None = Field(default=None, ge=1990, le=2050)
    text: str = Field(min_length=20)


class EvidenceResponse(BaseModel):
    source_type: str
    source_name: str
    excerpt: str
    url: str | None
    nli_label: str
    nli_confidence: float
    explanation: str
    metadata: dict[str, Any]


class ClaimResponse(BaseModel):
    id: str
    text: str
    claim_type: str
    entities: dict[str, Any]
    extraction_confidence: float
    specificity_score: float
    credibility_score: int
    verdict: str
    score_breakdown: dict[str, float]
    evidence: list[EvidenceResponse]


class AnalysisResponse(BaseModel):
    company: str
    report_year: int | None
    aggregate_score: int
    summary: dict[str, Any]
    claims: list[ClaimResponse]


class JobAcceptedResponse(BaseModel):
    job_id: str
    status: str

