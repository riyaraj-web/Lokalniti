from celery import Celery
from celery.schedules import crontab
from app.config import settings

# Create Celery app
celery_app = Celery(
    "lokalniti",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND
)

# Celery configuration
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Kolkata",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=300,  # 5 minutes
    worker_prefetch_multiplier=1,
)

# Import tasks
from app.tasks import check_alerts

# Celery beat schedule
celery_app.conf.beat_schedule = {
    "check-alerts-every-30-minutes": {
        "task": "backend.app.tasks.check_alerts",
        "schedule": crontab(minute=f"*/{settings.CELERY_ALERT_CHECK_INTERVAL_MINUTES}"),
    },
}

if __name__ == "__main__":
    celery_app.start()
