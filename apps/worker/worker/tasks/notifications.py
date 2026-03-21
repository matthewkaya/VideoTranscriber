from __future__ import annotations

from worker.celery_app import celery_app


@celery_app.task(name="worker.tasks.notifications.send_notification", autoretry_for=(Exception,), retry_backoff=True)
def send_notification(channel_type: str, destination: str, payload: dict) -> dict:
    return {
        "status": "queued",
        "channel_type": channel_type,
        "destination": destination,
        "payload": payload,
    }
