from __future__ import annotations

import unittest
from pathlib import Path

from backend.ml.pipeline import default_pipeline


class PipelineTest(unittest.TestCase):
    def test_pipeline_flags_contradicted_claims(self) -> None:
        root = Path(__file__).resolve().parents[2]
        result = default_pipeline(root).analyze_file(
            root / "data" / "sample" / "acme_energy_report.txt",
            company="Acme Energy",
            report_year=2024,
        )

        self.assertGreaterEqual(result.summary["claim_count"], 4)
        self.assertGreaterEqual(result.summary["contradicted"], 2)
        self.assertLess(result.aggregate_score, 60)

    def test_pipeline_supports_cleaner_emissions_trend(self) -> None:
        root = Path(__file__).resolve().parents[2]
        report = (
            "Verdant Retail reduced Scope 1 and Scope 2 emissions by 35% between 2021 and 2023. "
            "Verdant Retail will achieve a science-based net zero target by 2040."
        )

        result = default_pipeline(root).analyze_text(report, company="Verdant Retail", report_year=2024)

        self.assertEqual(result.summary["claim_count"], 2)
        self.assertGreaterEqual(result.summary["supported"], 1)
        self.assertGreaterEqual(result.aggregate_score, 60)

    def test_pipeline_adds_authoritative_links_for_unknown_companies(self) -> None:
        root = Path(__file__).resolve().parents[2]
        report = (
            "BluePeak Climate reduced Scope 1 and Scope 2 emissions by 20% between 2022 and 2023. "
            "BluePeak Climate will achieve net zero emissions by 2040."
        )

        result = default_pipeline(root).analyze_text(report, company="BluePeak Climate", report_year=2024)
        urls = [
            scored.evidence.url
            for verdict in result.claims
            for scored in verdict.evidence
            if scored.evidence.url
        ]

        self.assertGreaterEqual(result.summary["claim_count"], 2)
        self.assertTrue(any("data.cdp.net" in url for url in urls))
        self.assertTrue(any("sciencebasedtargets.org" in url for url in urls))
        self.assertTrue(any("sec.gov" in url for url in urls))


if __name__ == "__main__":
    unittest.main()
