from __future__ import annotations

import hashlib
import re

from backend.ml.extraction.claim_classifier import (
    classify_claim,
    extract_entities,
    specificity_score,
)
from backend.ml.types import Claim


SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9])")

CLIMATE_TERMS = (
    "emission",
    "scope 1",
    "scope 2",
    "scope 3",
    "greenhouse",
    "ghg",
    "carbon",
    "climate",
    "net zero",
    "net-zero",
    "renewable",
    "decarbon",
    "sustainab",
    "green",
    "methane",
    "science-based",
    "sbti",
)


def split_sentences(text: str) -> list[str]:
    normalized = re.sub(r"\s+", " ", text).strip()
    if not normalized:
        return []
    return [sentence.strip() for sentence in SENTENCE_SPLIT_RE.split(normalized) if sentence.strip()]


def is_climate_claim(sentence: str) -> bool:
    lowered = sentence.lower()
    if len(sentence.split()) < 6:
        return False
    if not any(term in lowered for term in CLIMATE_TERMS):
        return False
    return any(
        signal in lowered
        for signal in (
            "reduced",
            "decreased",
            "increased",
            "achieved",
            "will",
            "target",
            "commit",
            "pledge",
            "installed",
            "source",
            "reported",
            "verified",
        )
    )


def claim_id(company: str, text: str) -> str:
    digest = hashlib.sha256(f"{company}:{text}".encode("utf-8")).hexdigest()
    return digest[:16]


def extract_claims(text: str, company: str, report_year: int | None = None) -> list[Claim]:
    claims: list[Claim] = []
    seen: set[str] = set()
    for sentence in split_sentences(text):
        if not is_climate_claim(sentence):
            continue
        fingerprint = sentence.lower()
        if fingerprint in seen:
            continue
        seen.add(fingerprint)
        entities = extract_entities(sentence)
        claim_type = classify_claim(sentence)
        specificity = specificity_score(sentence, entities)
        confidence = 0.95 if entities["percentages"] or entities["scopes"] else 0.78
        claims.append(
            Claim(
                id=claim_id(company, sentence),
                text=sentence,
                company=company,
                report_year=report_year,
                claim_type=claim_type,
                entities=entities,
                extraction_confidence=confidence,
                specificity_score=specificity,
            )
        )
    return claims
