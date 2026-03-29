import os
from uuid import uuid4
from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from app.core.database import SessionLocal
from app.core.config import settings
from app.models.document import Document
from app.models.job import Job

router = APIRouter()


@router.get("/upload")
async def upload_info():
    return {
        "detail": "Use POST /upload with multipart/form-data and a 'file' field.",
        "docs": "/docs",
    }

@router.post("/upload")
async def upload(file: UploadFile = File(...), background_tasks: BackgroundTasks = None):
    try:
        if not file.filename:
            raise HTTPException(status_code=400, detail="Filename is required")

        # Create upload directory
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
        safe_name = f"{uuid4()}_{file.filename}"
        file_path = os.path.join(settings.UPLOAD_DIR, safe_name)

        # Write file to disk
        contents = await file.read()
        with open(file_path, "wb") as output_file:
            output_file.write(contents)

        # Save to database
        db = SessionLocal()
        try:
            doc = Document(filename=file.filename, file_path=file_path, status="uploaded")
            db.add(doc)
            db.commit()
            db.refresh(doc)

            job = Job(document_id=doc.id, status="queued", progress=0)
            db.add(job)
            db.commit()
            db.refresh(job)

            # Use BackgroundTasks instead of Celery (no extra services needed)
            if background_tasks:
                try:
                    from app.workers.tasks import process_document_sync
                    background_tasks.add_task(process_document_sync, job.id, doc.id)
                except Exception as bg_err:
                    print(f"Background task warning (non-blocking): {bg_err}")
            
            # CELERY COMMENTED OUT - Uncomment to use with Celery worker service
            # try:
            #     from app.workers.tasks import process_document
            #     process_document.delay(job.id, doc.id)
            # except Exception as celery_err:
            #     print(f"Celery task queue warning (non-blocking): {celery_err}")

            return {
                "message": "uploaded",
                "document_id": doc.id,
                "job_id": job.id,
                "filename": doc.filename,
            }
        finally:
            db.close()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")