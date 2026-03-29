import time
import json
import os
from celery_worker import celery
from app.core.redis import redis_client
from app.core.database import SessionLocal
from app.models.document import Document
from app.models.job import Job
from app.models.result import Result
from app.services.extraction_service import process_document as extract_document_data


def publish(job_id, status, progress):
    redis_client.publish(f"job_{job_id}", json.dumps({
        "status": status,
        "progress": progress
    }))

@celery.task(bind=True)
def process_document(self, job_id, document_id):
    db = SessionLocal()
    try:
        job = db.get(Job, job_id)
        doc = db.get(Document, document_id)
        if not job or not doc:
            return

        job.status = "processing"
        job.progress = 5
        doc.status = "processing"
        db.commit()

        publish(job_id, "parsing_started", 10)
        job.progress = 10
        db.commit()
        time.sleep(2)

        publish(job_id, "parsing_completed", 30)
        job.progress = 30
        db.commit()
        time.sleep(2)

        publish(job_id, "extraction_started", 50)
        job.progress = 50
        db.commit()

        # Process document and extract data
        extraction_result = extract_document_data(doc.file_path, doc.filename)
        
        if not extraction_result['extraction_success']:
            raise Exception(f"Extraction failed: {extraction_result['error']}")

        time.sleep(1)
        publish(job_id, "extraction_completed", 80)
        job.progress = 80
        db.commit()

        # Create/update result with extracted data
        result = db.query(Result).filter(Result.document_id == document_id).first()
        
        if not result:
            result = Result(
                document_id=document_id,
                title=extraction_result['title'],
                category=extraction_result['category'],
                summary=extraction_result['summary'],
                keywords=extraction_result['keywords'],
                finalized=False,
            )
            db.add(result)
        else:
            result.title = extraction_result['title']
            result.category = extraction_result['category']
            result.summary = extraction_result['summary']
            result.keywords = extraction_result['keywords']
            result.finalized = False

        job.status = "completed"
        job.progress = 100
        doc.status = "completed"

        db.commit()

        publish(job_id, "job_completed", 100)

    except Exception as e:
        job = db.get(Job, job_id)
        doc = db.get(Document, document_id)
        if job:
            job.status = "failed"
            job.error = str(e)
        if doc:
            doc.status = "failed"
        db.commit()
        publish(job_id, "job_failed", 0)
    finally:
        db.close()
