from __future__ import annotations

from urllib.parse import quote_plus

from backend.ml.types import Claim, EvidenceItem


def cdp_search_url(company: str) -> str:
    return f"https://data.cdp.net/browse?q={quote_plus(company)}"


def sbti_search_url(company: str) -> str:
    return f"https://sciencebasedtargets.org/companies-taking-action?query={quote_plus(company)}"


def sec_edgar_search_url(company: str) -> str:
    return f"https://www.sec.gov/edgar/search/#/q={quote_plus(company)}"


def gdelt_search_url(company: str, claim_text: str) -> str:
    query = f'"{company}" climate emissions sustainability'
    if "net zero" in claim_text.lower() or "net-zero" in claim_text.lower():
        query = f'"{company}" net zero emissions'
    return f"https://api.gdeltproject.org/api/v2/doc/doc?query={quote_plus(query)}&mode=artlist&format=html"


def source_link_evidence(claim: Claim, missing_sources: set[str] | None = None) -> list[EvidenceItem]:
    missing = missing_sources or {"cdp", "news", "filing", "registry"}
    evidence: list[EvidenceItem] = []
    lowered = claim.text.lower()

    if "cdp" in missing:
        evidence.append(
            EvidenceItem(
                source_type="cdp",
                source_name="CDP public data search",
                excerpt=(
                    f"No normalized CDP row is bundled locally for {claim.company}. "
                    "Use this source link to verify public emissions disclosures and methodology."
                ),
                url=cdp_search_url(claim.company),
                metadata={"verification_link": True, "source_role": "emissions_disclosure"},
            )
        )

    if "registry" in missing and (
        "net zero" in lowered or "net-zero" in lowered or "science-based" in lowered or "target" in lowered
    ):
        evidence.append(
            EvidenceItem(
                source_type="registry",
                source_name="SBTi target registry lookup",
                excerpt=(
                    f"Check whether {claim.company} has an approved, committed, removed, or net-zero target "
                    "in the Science Based Targets initiative registry."
                ),
                url=sbti_search_url(claim.company),
                metadata={"verification_link": True, "source_role": "target_registry"},
            )
        )

    if "filing" in missing:
        evidence.append(
            EvidenceItem(
                source_type="filing",
                source_name="SEC EDGAR filing search",
                excerpt=(
                    f"Search {claim.company} filings for climate-risk, emissions, and sustainability disclosures "
                    "that can corroborate or challenge the report claim."
                ),
                url=sec_edgar_search_url(claim.company),
                metadata={"verification_link": True, "source_role": "regulatory_filing"},
            )
        )

    if "news" in missing:
        evidence.append(
            EvidenceItem(
                source_type="news",
                source_name="GDELT climate news lookup",
                excerpt=(
                    f"Search global news coverage for {claim.company} climate, emissions, target, litigation, "
                    "or controversy signals related to this claim."
                ),
                url=gdelt_search_url(claim.company, claim.text),
                metadata={"verification_link": True, "source_role": "external_news"},
            )
        )

    return evidence
