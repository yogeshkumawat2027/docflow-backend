import asyncio
import json
import threading
from fastapi import APIRouter, HTTPException
from sse_starlette.sse import EventSourceResponse
from app.core.redis import redis_client
from app.core.database import SessionLocal
from app.models.job import Job

router = APIRouter()


@router.get("/jobs/{job_id}")
def get_job(job_id: int):
    db = SessionLocal()
    try:
        job = db.get(Job, job_id)
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        return {
            "job_id": job.id,
            "document_id": job.document_id,
            "status": job.status,
            "progress": job.progress,
            "error": job.error,
        }
    finally:
        db.close()


@router.get("/jobs/by-document/{document_id}")
def get_job_by_document(document_id: int):
    """Get the latest job for a document."""
    db = SessionLocal()
    try:
        job = db.query(Job).filter(Job.document_id == document_id).order_by(Job.id.desc()).first()
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        return {
            "job_id": job.id,
            "document_id": job.document_id,
            "status": job.status,
            "progress": job.progress,
            "error": job.error,
        }
    finally:
        db.close()


@router.get("/progress/{job_id}")
async def progress(job_id: int):
    """SSE endpoint for real-time progress updates."""
    
    async def event_stream():
        # Use a queue to pass messages from Redis listener thread to async generator
        queue = asyncio.Queue()
        stop_event = threading.Event()
        
        def listen_to_redis():
            """Run in background thread to listen to Redis."""
            try:
                pubsub = redis_client.pubsub()
                pubsub.subscribe(f"job_{job_id}")
                
                # Use listen() which is blocking but we're in a thread
                for message in pubsub.listen():
                    if stop_event.is_set():
                        break
                    
                    # Only yield actual messages, skip pings and subscribe notifications
                    if message["type"] == "message":
                        try:
                            payload = message["data"]
                            if isinstance(payload, str):
                                payload = json.loads(payload)
                            
                            # Put message in queue (non-blocking in thread)
                            asyncio.run_coroutine_threadsafe(
                                queue.put(payload), 
                                asyncio.get_event_loop()
                            )
                        except (json.JSONDecodeError, Exception):
                            pass
            finally:
                pubsub.unsubscribe(f"job_{job_id}")
                pubsub.close()
        
        # Start Redis listener thread
        listener_thread = threading.Thread(target=listen_to_redis, daemon=True)
        listener_thread.start()
        
        try:
            # Yield messages from queue
            while not stop_event.is_set():
                try:
                    # Wait for message with timeout
                    payload = await asyncio.wait_for(queue.get(), timeout=30)
                    yield payload
                except asyncio.TimeoutError:
                    # No messages for 30s, close stream
                    break
        finally:
            stop_event.set()
            listener_thread.join(timeout=2)
    
    return EventSourceResponse(event_stream())
