from __future__ import annotations

from backend.ml.types import Claim, EvidenceItem, NliLabel, ScoredEvidence


def score_evidence(claim: Claim, evidence: EvidenceItem) -> ScoredEvidence:
    label, confidence, explanation = _heuristic_nli(claim, evidence)
    return ScoredEvidence(
        evidence=evidence,
        nli_label=label,
        nli_confidence=confidence,
        explanation=explanation,
    )


def _heuristic_nli(claim: Claim, evidence: EvidenceItem) -> tuple[NliLabel, float, str]:
    if evidence.metadata.get("verification_link"):
        return (
            "neutral",
            0.5,
            "This is an authoritative verification link, not a local evidence row. Open the source to review the claim against the primary record.",
        )

    direction = claim.entities.get("direction")
    change_pct = evidence.metadata.get("change_pct")
    lowered_claim = claim.text.lower()

    if evidence.source_type == "cdp" and isinstance(change_pct, (float, int)):
        claimed_pct = (claim.entities.get("percentages") or [None])[0]
        if direction == "decrease" and change_pct > 2:
            return (
                "contradiction",
                0.88,
                f"The claim says emissions decreased, but the matched CDP series increased by {change_pct:.1f}%.",
            )
        if direction == "decrease" and change_pct <= 0:
            return (
                "entailment",
                0.82 if claimed_pct is None else 0.76,
                f"The CDP series moves in the claimed direction, changing by {change_pct:.1f}%.",
            )
        if direction == "increase" and change_pct > 0:
            return (
                "entailment",
                0.8,
                f"The CDP series supports an increase, changing by {change_pct:.1f}%.",
            )

    if evidence.source_type == "science" and ("net zero" in lowered_claim or "net-zero" in lowered_claim):
        sbti_status = evidence.metadata.get("sbti_status")
        if sbti_status == "not_approved":
            return (
                "contradiction",
                0.73,
                "The company states a net-zero target, but the sample SBTi registry does not show an approved target.",
            )
        if sbti_status == "approved":
            return (
                "entailment",
                0.72,
                "The science-target registry supports the existence of an approved climate target.",
            )

    if claim.claim_type == "qualitative_vague":
        return (
            "neutral",
            0.68,
            "The claim is aspirational and does not provide enough measurable detail for direct verification.",
        )

    return (
        "neutral",
        0.55,
        "The evidence is relevant but does not directly prove or disprove the claim.",
    )
