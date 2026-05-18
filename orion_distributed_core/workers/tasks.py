"""Celery tasks for swarm execution."""

from __future__ import annotations

from typing import Any, Dict


def run_swarm_task_sync(task_payload: Dict[str, Any]) -> Dict[str, Any]:
    """Synchronous swarm task stub for Celery executor pool."""
    return {
        "task_id": task_payload.get("task_id"),
        "summary": f"Celery-processed: {task_payload.get('objective', '')[:200]}",
        "confidence": 0.55,
        "worker": "celery",
    }


if __name__ == "__main__":
    print(run_swarm_task_sync({"task_id": "test", "objective": "demo"}))


try:
    from orion_distributed_core.workers.celery_app import celery_app

    if celery_app is not None:

        @celery_app.task(name="orion.swarm.run_task", bind=True, max_retries=2)
        def run_swarm_task_celery(self, task_payload: Dict[str, Any]) -> Dict[str, Any]:
            try:
                return run_swarm_task_sync(task_payload)
            except Exception as exc:
                raise self.retry(exc=exc, countdown=5)
except ImportError:
    pass
