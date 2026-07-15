from __future__ import annotations

from backend.ml.types import Claim, EvidenceItem


SBTI_STATUS = {
    "Acme Energy": "not_approved",
    "Verdant Retail": "approved",
    "NorthStar Cement": "committed",
}


def retrieve_science_evidence(claim: Claim) -> list[EvidenceItem]:
    lowered = claim.text.lower()
    evidence: list[EvidenceItem] = []
    if "net zero" in lowered or "net-zero" in lowered or "science-based" in lowered:
        status = SBTI_STATUS.get(claim.company, "unknown")
        evidence.append(
            EvidenceItem(
                source_type="science",
                source_name="SBTi target registry",
                excerpt=f"{claim.company} SBTi status in the sample registry is '{status}'.",
                url="https://sciencebasedtargets.org/companies-taking-action",
                metadata={"sbti_status": status},
            )
        )
    if "net zero" in lowered or "1.5" in lowered:
        evidence.append(
            EvidenceItem(
                source_type="science",
                source_name="IPCC AR6 mitigation pathway benchmark",
                excerpt=(
                    "IPCC AR6 1.5C pathways require rapid absolute emissions reductions this decade, "
                    "not only long-dated offset-dependent net-zero targets."
                ),
                url="https://www.ipcc.ch/report/ar6/wg3/",
                metadata={"benchmark": "absolute reductions before 2030"},
            )
        )
    return evidence

