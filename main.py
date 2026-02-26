import os
import uuid
import re
from datetime import timezone

from fastapi import FastAPI, File, Form, HTTPException, UploadFile

from db import AnalysisJob, db_session, init_db
from worker import process_job

app = FastAPI(title="Financial Document Analyzer")
init_db()

DEFAULT_QUERY = "Analyze this financial document for investment insights"


def _map_upstream_error(exc: Exception) -> HTTPException:
    """Convert common LLM/provider failures into user-facing HTTP errors."""
    message = str(exc)
    lower = message.lower()

    if "insufficient_quota" in lower:
        return HTTPException(
            status_code=429,
            detail=(
                "Upstream model quota exceeded. Check OpenAI billing/quota and retry."
            ),
        )
    if "redis" in lower or "connection refused" in lower or "kombu" in lower:
        return HTTPException(
            status_code=503,
            detail="Queue broker is unavailable. Ensure Redis is running and retry.",
        )

    code_match = re.search(r"Error code:\s*(\d{3})", message)
    if code_match:
        status = int(code_match.group(1))
        if status in (401, 403):
            return HTTPException(
                status_code=502,
                detail="Upstream authentication/authorization failed. Verify API credentials.",
            )
        if status == 429:
            return HTTPException(
                status_code=429,
                detail="Upstream rate limit/quota exceeded. Please retry later.",
            )
        if 500 <= status <= 599:
            return HTTPException(
                status_code=503,
                detail="Upstream model provider is currently unavailable. Please retry later.",
            )

    return HTTPException(status_code=500, detail=f"Error processing financial document: {message}")


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.get("/")
async def root() -> dict:
    return {"message": "Financial Document Analyzer API is running"}


@app.post("/analyze")
async def analyze_document_endpoint(
    file: UploadFile = File(...),
    query: str = Form(default=DEFAULT_QUERY),
    user_id: str | None = Form(default=None),
) -> dict:
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    job_id = str(uuid.uuid4())
    file_path = f"data/financial_document_{job_id}.pdf"

    try:
        os.makedirs("data", exist_ok=True)

        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)

        clean_query = (query or DEFAULT_QUERY).strip() or DEFAULT_QUERY

        with db_session() as session:
            job = AnalysisJob(
                id=job_id,
                user_id=(user_id or "").strip() or None,
                query=clean_query,
                file_name=file.filename,
                file_path=file_path,
                status="queued",
            )
            session.add(job)
            session.commit()

        # Enqueue background processing through Celery worker.
        process_job.delay(job_id)

        return {"status": "queued", "job_id": job_id, "query": clean_query, "user_id": user_id}
    except HTTPException:
        raise
    except Exception as exc:
        # If enqueue fails before the worker starts, cleanup file and convert error.
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except OSError:
                pass
        raise _map_upstream_error(exc)


@app.get("/jobs/{job_id}")
async def get_job(job_id: str) -> dict:
    with db_session() as session:
        job = session.get(AnalysisJob, job_id)
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")

        created_at = (
            job.created_at.astimezone(timezone.utc).isoformat() if job.created_at else None
        )
        updated_at = (
            job.updated_at.astimezone(timezone.utc).isoformat() if job.updated_at else None
        )

        return {
            "job_id": job.id,
            "user_id": job.user_id,
            "query": job.query,
            "file_name": job.file_name,
            "status": job.status,
            "analysis": job.analysis,
            "error": job.error,
            "created_at": created_at,
            "updated_at": updated_at,
        }


@app.get("/users/{user_id}/jobs")
async def list_user_jobs(user_id: str) -> dict:
    with db_session() as session:
        rows = (
            session.query(AnalysisJob)
            .filter(AnalysisJob.user_id == user_id)
            .order_by(AnalysisJob.created_at.desc())
            .all()
        )

        jobs = [
            {
                "job_id": row.id,
                "query": row.query,
                "status": row.status,
                "file_name": row.file_name,
                "created_at": row.created_at.astimezone(timezone.utc).isoformat()
                if row.created_at
                else None,
                "updated_at": row.updated_at.astimezone(timezone.utc).isoformat()
                if row.updated_at
                else None,
            }
            for row in rows
        ]
        return {"user_id": user_id, "jobs": jobs}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
