from fastapi import APIRouter, HTTPException
from app.core.database import SessionLocal
from app.models.job import Job
from app.models.document import Document

router = APIRouter()


@router.post("/retry/{job_id}")
def retry(job_id: int):
    db = SessionLocal()
    try:
        job = db.get(Job, job_id)
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")

        doc = db.get(Document, job.document_id)
        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")

        job.status = "queued"
        job.progress = 0
        job.error = None
        db.commit()

        # Lazy-import to avoid Celery hang at app startup
        from app.workers.tasks import process_document
        process_document.delay(job.id, doc.id)
        return {"message": "retry started", "job_id": job.id, "document_id": doc.id}
    finally:
        db.close()