from __future__ import annotations

from backend.ml.types import Claim, ScoredEvidence, Verdict


def evidence_alignment(scored_evidence: list[ScoredEvidence]) -> float:
    if not scored_evidence:
        return 0.25
    if all(item.evidence.metadata.get("verification_link") for item in scored_evidence):
        return 0.25
    strongest_contradiction = max(
        (item.nli_confidence for item in scored_evidence if item.nli_label == "contradiction"),
        default=0.0,
    )
    strongest_support = max(
        (item.nli_confidence for item in scored_evidence if item.nli_label == "entailment"),
        default=0.0,
    )
    if strongest_contradiction:
        return max(0.0, 0.45 - strongest_contradiction * 0.45)
    if strongest_support:
        return min(1.0, 0.45 + strongest_support * 0.55)
    return 0.45


def compute_score(
    claim: Claim,
    scored_evidence: list[ScoredEvidence],
    trend_consistency: float,
    science_alignment: float,
) -> tuple[int, dict[str, float], Verdict]:
    specificity = claim.specificity_score
    evidence = evidence_alignment(scored_evidence)

    if claim.claim_type == "qualitative_vague":
        specificity = min(specificity, 0.25)

    score = (
        specificity * 0.30
        + evidence * 0.40
        + trend_consistency * 0.20
        + science_alignment * 0.10
    )
    score_int = max(0, min(100, round(score * 100)))

    has_contradiction = any(
        item.nli_label == "contradiction" and item.nli_confidence >= 0.7 for item in scored_evidence
    )
    has_support = any(item.nli_label == "entailment" and item.nli_confidence >= 0.7 for item in scored_evidence)
    if has_contradiction:
        verdict: Verdict = "contradicted"
    elif claim.claim_type == "qualitative_vague":
        verdict = "vague"
    elif has_support and score_int >= 65:
        verdict = "supported"
    else:
        verdict = "unverified"

    return (
        score_int,
        {
            "specificity": round(specificity, 3),
            "evidence_alignment": round(evidence, 3),
            "trend_consistency": round(trend_consistency, 3),
            "science_alignment": round(science_alignment, 3),
        },
        verdict,
    )
