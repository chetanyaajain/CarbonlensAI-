from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import uuid4

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from backend.app.core.config import settings
from backend.app.schemas.analysis import AnalyzeTextRequest, AnalysisResponse, JobAcceptedResponse
from backend.ml.pipeline import default_pipeline


router = APIRouter(prefix="/analyze", tags=["analysis"])


def serialize_analysis(result) -> dict:
    payload = asdict(result)
    serialized_claims = []
    for verdict in payload["claims"]:
        claim = verdict["claim"]
        evidence = []
        for scored in verdict["evidence"]:
            item = scored["evidence"]
            evidence.append(
                {
                    **item,
                    "nli_label": scored["nli_label"],
                    "nli_confidence": scored["nli_confidence"],
                    "explanation": scored["explanation"],
                }
            )
        serialized_claims.append(
            {
                **claim,
                "credibility_score": verdict["credibility_score"],
                "verdict": verdict["verdict"],
                "score_breakdown": verdict["score_breakdown"],
                "evidence": evidence,
            }
        )
    return {
        "company": payload["company"],
        "report_year": payload["report_year"],
        "aggregate_score": payload["aggregate_score"],
        "summary": payload["summary"],
        "claims": serialized_claims,
    }


@router.post("/text", response_model=AnalysisResponse)
def analyze_text(request: AnalyzeTextRequest) -> dict:
    pipeline = default_pipeline(settings.project_root)
    result = pipeline.analyze_text(
        text=request.text,
        company=request.company,
        report_year=request.report_year,
    )
    return serialize_analysis(result)


@router.post("/pdf", response_model=AnalysisResponse)
async def analyze_pdf(
    company: str = Form(...),
    report_year: int | None = Form(default=None),
    file: UploadFile = File(...),
) -> dict:
    if not file.filename or not file.filename.lower().endswith((".pdf", ".txt")):
        raise HTTPException(status_code=400, detail="Upload a PDF or TXT report.")

    suffix = Path(file.filename).suffix
    with NamedTemporaryFile(suffix=suffix) as temp:
        temp.write(await file.read())
        temp.flush()
        pipeline = default_pipeline(settings.project_root)
        result = pipeline.analyze_file(temp.name, company=company, report_year=report_year)
    return serialize_analysis(result)


@router.post("/jobs", response_model=JobAcceptedResponse)
def create_analysis_job(request: AnalyzeTextRequest) -> dict[str, str]:
    # MVP placeholder. In production this dispatches backend.tasks.analyze_report.analyze_report_job.
    return {"job_id": str(uuid4()), "status": "accepted"}

