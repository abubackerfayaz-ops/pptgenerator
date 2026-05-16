from fastapi import APIRouter, Request

from app.core.config import get_settings
from app.core.rate_limit import limiter
from app.models.schemas import JobResponse, JobStatus, ResearchRequest
from app.services import job_store
from app.services.task_queue import enqueue_pipeline

router = APIRouter(prefix="/api/v1", tags=["research"])

_rate = f"{get_settings().rate_limit_per_minute}/minute"


@router.post("/research", response_model=JobResponse)
@limiter.limit(_rate)
async def start_research(request: Request, body: ResearchRequest):
    job_id = job_store.create_job(body)
    enqueue_pipeline(job_id)
    job = job_store.get_job(job_id)
    return JobResponse(
        job_id=job_id,
        status=JobStatus.PENDING,
        progress=0,
        message="Pipeline queued",
        presentation_id=job["presentation_id"] if job else None,
    )


@router.get("/jobs/{job_id}", response_model=JobResponse)
def get_job(job_id: str):
    job = job_store.get_job(job_id)
    if not job:
        from fastapi import HTTPException

        raise HTTPException(status_code=404, detail="Job not found")
    return JobResponse(
        job_id=job_id,
        status=job["status"],
        current_step=job.get("current_step"),
        progress=job.get("progress", 0),
        message=job.get("message", ""),
        presentation_id=job.get("presentation_id"),
        error=job.get("error"),
    )
