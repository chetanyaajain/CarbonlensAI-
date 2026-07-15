from __future__ import annotations

import re
from typing import Any

from backend.ml.types import ClaimType


PERCENT_RE = re.compile(r"(?P<value>\d+(?:\.\d+)?)\s?%")
YEAR_RE = re.compile(r"\b(20[0-4]\d|19[8-9]\d)\b")
SCOPE_RE = re.compile(r"\bScope\s*(?P<scope>[123])\b", re.IGNORECASE)

TARGET_TERMS = (
    "will",
    "target",
    "pledge",
    "commit",
    "net zero",
    "net-zero",
    "science-based",
)

PROCESS_TERMS = (
    "installed",
    "launched",
    "purchased",
    "adopted",
    "implemented",
    "joined",
    "submitted",
    "verified",
)

VAGUE_TERMS = (
    "committed to",
    "dedicated to",
    "greener future",
    "sustainable future",
    "responsible business",
    "environmental stewardship",
    "eco-friendly",
)


def classify_claim(text: str) -> ClaimType:
    lowered = text.lower()
    has_number = bool(PERCENT_RE.search(text)) or bool(SCOPE_RE.search(text))
    years = [int(match.group(0)) for match in YEAR_RE.finditer(text)]
    has_future_year = any(year >= 2025 for year in years)
    has_target_language = any(term in lowered for term in TARGET_TERMS)
    has_process_language = any(term in lowered for term in PROCESS_TERMS)
    has_vague_language = any(term in lowered for term in VAGUE_TERMS)

    if has_target_language and (has_number or has_future_year):
        return "quantitative_target"
    if has_number:
        return "quantitative_historical"
    if has_process_language:
        return "process_claim"
    if has_vague_language or has_target_language:
        return "qualitative_vague"
    return "process_claim"


def extract_entities(text: str) -> dict[str, Any]:
    percentages = [float(match.group("value")) for match in PERCENT_RE.finditer(text)]
    years = [int(match.group(0)) for match in YEAR_RE.finditer(text)]
    scopes = sorted({int(match.group("scope")) for match in SCOPE_RE.finditer(text)})
    lowered = text.lower()

    direction = "unknown"
    if any(term in lowered for term in ("reduced", "reduction", "fell", "decreased", "lowered")):
        direction = "decrease"
    elif any(term in lowered for term in ("increased", "rose", "grew", "growth")):
        direction = "increase"

    target_year = None
    if "net zero" in lowered or "net-zero" in lowered or "target" in lowered:
        future_years = [year for year in years if year >= 2025]
        target_year = min(future_years) if future_years else None

    return {
        "percentages": percentages,
        "years": years,
        "scopes": scopes,
        "direction": direction,
        "target_year": target_year,
        "mentions_net_zero": "net zero" in lowered or "net-zero" in lowered,
    }


def specificity_score(text: str, entities: dict[str, Any]) -> float:
    score = 0.0
    if entities["percentages"]:
        score += 0.3
    if entities["years"]:
        score += 0.25
    if entities["scopes"]:
        score += 0.25
    if any(term in text.lower() for term in ("methodology", "market-based", "location-based", "audited", "verified")):
        score += 0.2
    return min(score, 1.0)
