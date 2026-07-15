from __future__ import annotations

from fastapi import APIRouter, HTTPException

from backend.app.api.routes.analysis import serialize_analysis
from backend.app.core.config import settings
from backend.ml.pipeline import default_pipeline


router = APIRouter(prefix="/companies", tags=["companies"])


@router.get("/{company_slug}/sample")
def sample_company(company_slug: str) -> dict:
    company = company_slug.replace("-", " ").title()
    if company_slug == "acme-energy":
        company = "Acme Energy"
    if company_slug == "verdant-retail":
        company = "Verdant Retail"

    sample_text_path = settings.project_root / "data" / "sample" / "acme_energy_report.txt"
    if company != "Acme Energy":
        raise HTTPException(status_code=404, detail="Only Acme Energy sample is bundled in the MVP.")
    result = default_pipeline(settings.project_root).analyze_file(sample_text_path, company=company, report_year=2024)
    return serialize_analysis(result)

