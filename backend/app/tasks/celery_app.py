"""CLEARPATH CDP — Celery App Configuration."""
from celery import Celery

from app.core.config import settings

# Initialize Celery app
celery_app = Celery(
    "clearpath_cdp",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["app.tasks.ocr_tasks", "app.tasks.ceisa_tasks"],
)

# Optional configuration
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Jakarta",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=300,  # 5 minutes
    worker_prefetch_multiplier=1,  # Better for long-running OCR tasks
)
