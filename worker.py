import os

from analysis_service import run_crew
from db import AnalysisJob, db_session, init_db
from queue_app import celery_app


@celery_app.task(name="analysis.process_job")
def process_job(job_id: str) -> str:
    init_db()

    with db_session() as session:
        job = session.get(AnalysisJob, job_id)
        if not job:
            return f"missing_job:{job_id}"
        job.status = "processing"
        session.commit()

    try:
        with db_session() as session:
            job = session.get(AnalysisJob, job_id)
            if not job:
                return f"missing_job:{job_id}"
            result = run_crew(query=job.query, file_path=job.file_path)
            job.status = "completed"
            job.analysis = result
            job.error = None
            session.commit()
    except Exception as exc:
        with db_session() as session:
            job = session.get(AnalysisJob, job_id)
            if job:
                job.status = "failed"
                job.error = str(exc)
                session.commit()
    finally:
        with db_session() as session:
            job = session.get(AnalysisJob, job_id)
            if job and os.path.exists(job.file_path):
                try:
                    os.remove(job.file_path)
                except OSError:
                    pass

    return job_id
