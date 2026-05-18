"""Celery application for ORION swarm task offload (optional)."""

from __future__ import annotations

import os

try:
    from celery import Celery
except ImportError:
    Celery = None  # type: ignore

_broker = os.getenv("ORION_CELERY_BROKER", os.getenv("ORION_REDIS_URL", "redis://localhost:6379/0"))
_backend = os.getenv("ORION_CELERY_BACKEND", _broker)

celery_app = None
if Celery is not None:
    celery_app = Celery(
        "orion_swarm",
        broker=_broker,
        backend=_backend,
        include=["orion_distributed_core.workers.tasks"],
    )
    celery_app.conf.update(
        task_serializer="json",
        accept_content=["json"],
        result_serializer="json",
        timezone="UTC",
        enable_utc=True,
        task_track_started=True,
        worker_prefetch_multiplier=1,
    )
