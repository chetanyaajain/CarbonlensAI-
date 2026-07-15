from __future__ import annotations

from dataclasses import asdict

from celery import Celery

from backend.app.core.config import settings
from backend.ml.pipeline import default_pipeline


celery_app = Celery("carbon_lens_ai", broker=settings.redis_url, backend=settings.redis_url)


@celery_app.task(name="analyze_report")
def analyze_report_job(text: str, company: str, report_year: int | None = None) -> dict:
    result = default_pipeline(settings.project_root).analyze_text(text, company=company, report_year=report_year)
    return asdict(result)

