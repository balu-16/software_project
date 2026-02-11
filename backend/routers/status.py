from fastapi import APIRouter, HTTPException

from schemas.upload_schema import JobStatusResponse, JobStatus

router = APIRouter(tags=["Status"])

job_store: dict = {}


def get_job_store() -> dict:
    return job_store


def set_job_store(store: dict):
    global job_store
    job_store = store


@router.get("/status/{job_id}", response_model=JobStatusResponse)
async def get_job_status(job_id: str):
    if job_id not in job_store:
        raise HTTPException(status_code=404, detail="Job not found")

    job = job_store[job_id]
    status = job.get("status", JobStatus.PENDING)
    message = job.get("message", "")
    report = job.get("report", None)

    return JobStatusResponse(
        job_id=job_id,
        status=status,
        message=message,
        report=report,
    )
