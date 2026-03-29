from celery import Celery
import os
import sys

# Add app dir to path to avoid import issues
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

broker_url = os.getenv("CELERY_BROKER", "redis://localhost:6379/0")
backend_url = os.getenv("CELERY_BACKEND", "redis://localhost:6379/0")

celery = Celery(
    "worker",
    broker=broker_url,
    backend=backend_url,
)

celery.conf.update(
    task_track_started=True,
    broker_connection_retry_on_startup=False,
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
)

# Explicitly import ALL task modules to register them
# This must happen after celery app is created
from app.workers import tasks  # noqa: F401

