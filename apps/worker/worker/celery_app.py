from __future__ import annotations

from celery import Celery

from worker.config import get_worker_settings

settings = get_worker_settings()

celery_app = Celery(
    "coursemigrate_worker",
    broker=settings.worker_redis_url,
    backend=settings.worker_redis_url,
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    task_routes={
        "worker.tasks.sync.*": {"queue": "sync"},
        "worker.tasks.notifications.*": {"queue": "notifications"},
    },
)

celery_app.autodiscover_tasks(["worker.tasks"])
