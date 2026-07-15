from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from backend.ml.pipeline import default_pipeline


def main() -> None:
    root = Path(__file__).resolve().parents[2]
    report_path = root / "data" / "sample" / "acme_energy_report.txt"
    result = default_pipeline(root).analyze_file(report_path, company="Acme Energy", report_year=2024)
    print(json.dumps(asdict(result), indent=2))


if __name__ == "__main__":
    main()

