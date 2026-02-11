import os
import uuid
import time
import asyncio
import tempfile

from fastapi import APIRouter, UploadFile, File, HTTPException

from core.config import settings
from core.logger import get_logger
from core.security import validate_mime_type, validate_filename
from schemas.upload_schema import UploadResponse, JobStatus
from routers.status import get_job_store
from services.zip_extractor import extract_zip, cleanup_temp_dir, ZipExtractionError
from services.file_scanner import scan_files
from services.static_analyzer import run_static_analysis
from services.ai_reviewer import review_files
from services.report_generator import generate_report

logger = get_logger(__name__)
router = APIRouter(tags=["Upload"])


async def _process_job(job_id: str, zip_path: str):
    store = get_job_store()
    store[job_id]["status"] = JobStatus.PROCESSING
    store[job_id]["message"] = "Processing started"
    temp_dir = None

    try:
        start_time = time.time()

        logger.info("Extracting ZIP", extra={"extra_data": {"job_id": job_id}})
        store[job_id]["message"] = "Extracting archive"
        temp_dir = extract_zip(zip_path)

        logger.info("Scanning files", extra={"extra_data": {"job_id": job_id}})
        store[job_id]["message"] = "Scanning files"
        files = scan_files(temp_dir)

        if not files:
            store[job_id]["status"] = JobStatus.COMPLETED
            store[job_id]["message"] = "No analyzable files found"
            store[job_id]["report"] = {
                "summary": {
                    "total_files_analyzed": 0,
                    "total_issues": 0,
                    "project_score": 100.0,
                },
                "issues": [],
                "analysis_time_seconds": round(time.time() - start_time, 2),
            }
            return

        logger.info(
            "Running static analysis",
            extra={"extra_data": {"job_id": job_id, "file_count": len(files)}},
        )
        store[job_id]["message"] = "Running static analysis"
        static_issues = await run_static_analysis(files)

        logger.info(
            "Running AI review",
            extra={"extra_data": {"job_id": job_id, "file_count": len(files)}},
        )
        store[job_id]["message"] = "Running AI review"
        ai_issues = await review_files(files)

        logger.info("Generating report", extra={"extra_data": {"job_id": job_id}})
        store[job_id]["message"] = "Generating report"
        report = generate_report(
            total_files=len(files),
            static_issues=static_issues,
            ai_issues=ai_issues,
            analysis_time=time.time() - start_time,
        )

        store[job_id]["status"] = JobStatus.COMPLETED
        store[job_id]["message"] = "Analysis complete"
        store[job_id]["report"] = report

        logger.info(
            "Job completed",
            extra={"extra_data": {
                "job_id": job_id,
                "total_issues": report["summary"]["total_issues"],
                "project_score": report["summary"]["project_score"],
            }},
        )

    except ZipExtractionError as e:
        logger.error(
            "ZIP extraction failed",
            extra={"extra_data": {"job_id": job_id, "error": str(e)}},
        )
        store[job_id]["status"] = JobStatus.FAILED
        store[job_id]["message"] = f"Extraction error: {str(e)}"
    except Exception as e:
        logger.error(
            "Job processing failed",
            extra={"extra_data": {"job_id": job_id, "error": str(e)}},
        )
        store[job_id]["status"] = JobStatus.FAILED
        store[job_id]["message"] = f"Processing error: {str(e)}"
    finally:
        if temp_dir:
            cleanup_temp_dir(temp_dir)
        if os.path.exists(zip_path):
            try:
                os.remove(zip_path)
            except OSError:
                pass


@router.post("/analyze", response_model=UploadResponse)
async def analyze_upload(file: UploadFile = File(...)):
    if not file.filename or not validate_filename(file.filename):
        raise HTTPException(status_code=400, detail="Only .zip files are accepted")

    content_type = file.content_type or ""
    if content_type and not validate_mime_type(content_type):
        if not file.filename.lower().endswith(".zip"):
            raise HTTPException(status_code=400, detail="Invalid file type. Only ZIP files are accepted")

    logger.info(
        "Upload received",
        extra={"extra_data": {"filename": file.filename, "content_type": content_type}},
    )

    tmp_fd, tmp_path = tempfile.mkstemp(suffix=".zip", prefix="upload_")
    total_size = 0

    try:
        with os.fdopen(tmp_fd, "wb") as tmp_file:
            while True:
                chunk = await file.read(8192)
                if not chunk:
                    break
                total_size += len(chunk)
                if total_size > settings.MAX_UPLOAD_SIZE_BYTES:
                    os.remove(tmp_path)
                    raise HTTPException(
                        status_code=413,
                        detail=f"File too large. Maximum size is {settings.MAX_UPLOAD_SIZE_BYTES // (1024 * 1024)}MB",
                    )
                tmp_file.write(chunk)
    except HTTPException:
        raise
    except Exception as e:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

    job_id = str(uuid.uuid4())
    store = get_job_store()
    store[job_id] = {
        "status": JobStatus.PENDING,
        "message": "Job queued",
        "report": None,
    }

    asyncio.create_task(_process_job(job_id, tmp_path))

    logger.info(
        "Job created",
        extra={"extra_data": {"job_id": job_id, "file_size": total_size}},
    )

    return UploadResponse(
        job_id=job_id,
        status=JobStatus.PENDING,
        message="Upload accepted. Processing started.",
    )
