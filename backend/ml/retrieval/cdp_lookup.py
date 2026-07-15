from __future__ import annotations

import csv
from pathlib import Path
from statistics import mean
from typing import Any

from backend.ml.types import Claim, EvidenceItem


def normalize_company_name(name: str) -> str:
    return (
        name.lower()
        .replace("plc", "")
        .replace("inc.", "")
        .replace("inc", "")
        .replace("corp.", "")
        .replace("corp", "")
        .replace(",", "")
        .strip()
    )


class CDPLookup:
    def __init__(self, csv_path: str | Path) -> None:
        self.csv_path = Path(csv_path)
        self.rows = self._load_rows()

    def _load_rows(self) -> list[dict[str, Any]]:
        rows: list[dict[str, Any]] = []
        with self.csv_path.open(newline="", encoding="utf-8") as handle:
            for row in csv.DictReader(handle):
                row["year"] = int(row["year"])
                for key in ("scope1", "scope2", "scope3", "revenue_usd_m"):
                    row[key] = float(row[key])
                row["_normalized_company"] = normalize_company_name(row["company"])
                rows.append(row)
        return rows

    def company_rows(self, company: str) -> list[dict[str, Any]]:
        normalized = normalize_company_name(company)
        return sorted(
            [row for row in self.rows if row["_normalized_company"] == normalized],
            key=lambda row: row["year"],
        )

    def retrieve(self, claim: Claim) -> list[EvidenceItem]:
        rows = self.company_rows(claim.company)
        if not rows:
            return []

        evidence: list[EvidenceItem] = []
        row_years = {row["year"] for row in rows}
        years = [year for year in (claim.entities.get("years") or []) if year in row_years]
        if len(years) >= 2:
            start_year, end_year = min(years), max(years)
        elif len(years) == 1:
            end_year = years[0]
            prior_years = [row["year"] for row in rows if row["year"] < end_year]
            start_year = max(prior_years) if prior_years else end_year - 1
        elif claim.report_year:
            end_year = claim.report_year
            start_year = end_year - 1
        else:
            end_year = max(row["year"] for row in rows)
            start_year = end_year - 1

        start = self._row_for_year(rows, start_year)
        end = self._row_for_year(rows, end_year)
        if start and end:
            scopes = claim.entities.get("scopes") or [1, 2, 3]
            start_total = self._scope_total(start, scopes)
            end_total = self._scope_total(end, scopes)
            change_pct = ((end_total - start_total) / start_total) * 100 if start_total else 0.0
            scope_label = "+".join(f"Scope {scope}" for scope in scopes)
            evidence.append(
                EvidenceItem(
                    source_type="cdp",
                    source_name=f"CDP emissions disclosure {start_year}-{end_year}",
                    excerpt=(
                        f"{claim.company} reported {scope_label} emissions changing from "
                        f"{start_total:,.0f} tCO2e in {start_year} to {end_total:,.0f} tCO2e in {end_year} "
                        f"({change_pct:+.1f}%)."
                    ),
                    url="https://www.cdp.net/en/data",
                    metadata={
                        "start_year": start_year,
                        "end_year": end_year,
                        "start_total": start_total,
                        "end_total": end_total,
                        "change_pct": change_pct,
                        "scopes": scopes,
                    },
                )
            )

        latest = rows[-1]
        evidence.append(
            EvidenceItem(
                source_type="cdp",
                source_name=f"CDP latest disclosure {latest['year']}",
                excerpt=(
                    f"Latest CDP row: Scope 1={latest['scope1']:,.0f}, Scope 2={latest['scope2']:,.0f}, "
                    f"Scope 3={latest['scope3']:,.0f} tCO2e; methodology={latest['methodology']}."
                ),
                url="https://www.cdp.net/en/data",
                metadata={"year": latest["year"], "methodology": latest["methodology"]},
            )
        )
        return evidence

    def trend_consistency(self, company: str) -> float:
        rows = self.company_rows(company)
        if len(rows) < 2:
            return 0.5
        changes = []
        for left, right in zip(rows, rows[1:]):
            left_total = self._scope_total(left, [1, 2, 3])
            right_total = self._scope_total(right, [1, 2, 3])
            if left_total:
                changes.append((right_total - left_total) / left_total)
        if not changes:
            return 0.5
        average_change = mean(changes)
        if average_change <= -0.05:
            return 1.0
        if average_change <= 0:
            return 0.75
        if average_change <= 0.05:
            return 0.45
        return 0.2

    @staticmethod
    def _row_for_year(rows: list[dict[str, Any]], year: int) -> dict[str, Any] | None:
        return next((row for row in rows if row["year"] == year), None)

    @staticmethod
    def _scope_total(row: dict[str, Any], scopes: list[int]) -> float:
        return sum(float(row[f"scope{scope}"]) for scope in scopes)
