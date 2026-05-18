"""Async swarm task scheduler with optional Celery/Ray offload."""

from __future__ import annotations

import asyncio
import logging
from typing import Any, Awaitable, Callable, Dict, List, Optional

from orion_distributed_core.config import get_config
from orion_distributed_core.swarm.models import SwarmTask

logger = logging.getLogger("orion.swarm.scheduler")

TaskRunner = Callable[[SwarmTask], Awaitable[Dict[str, Any]]]


class AsyncSwarmScheduler:
    """
    Schedules swarm tasks with asyncio semaphores.
    Optionally delegates to Celery (sync) or Ray (distributed) when enabled.
    """

    def __init__(self, max_parallel: int = 8) -> None:
        cfg = get_config()
        self.max_parallel = max(
            1,
            min(max_parallel, getattr(cfg, "swarm_max_parallel", 8) or 8),
        )
        self._semaphore = asyncio.Semaphore(self.max_parallel)

    async def run_batch(
        self,
        tasks: List[SwarmTask],
        runner: TaskRunner,
        *,
        use_workers: bool = True,
    ) -> List[Dict[str, Any]]:
        cfg = get_config()
        if use_workers and getattr(cfg, "swarm_use_celery", False):
            return await self._run_via_celery(tasks, runner)
        if use_workers and getattr(cfg, "swarm_use_ray", False):
            return await self._run_via_ray(tasks, runner)

        async def _one(task: SwarmTask) -> Dict[str, Any]:
            async with self._semaphore:
                try:
                    return await runner(task)
                except Exception as exc:
                    logger.exception("swarm task %s failed", task.task_id)
                    return {"error": str(exc), "task_id": task.task_id}

        return await asyncio.gather(*[_one(t) for t in tasks])

    async def _run_via_celery(
        self,
        tasks: List[SwarmTask],
        runner: TaskRunner,
    ) -> List[Dict[str, Any]]:
        try:
            from orion_distributed_core.workers.tasks import run_swarm_task_sync

            loop = asyncio.get_event_loop()
            futures = [
                loop.run_in_executor(
                    None,
                    run_swarm_task_sync,
                    t.model_dump(mode="json"),
                )
                for t in tasks
            ]
            return await asyncio.gather(*futures)
        except ImportError:
            logger.warning("Celery worker unavailable; falling back to asyncio")
            return await self.run_batch(tasks, runner, use_workers=False)

    async def _run_via_ray(
        self,
        tasks: List[SwarmTask],
        runner: TaskRunner,
    ) -> List[Dict[str, Any]]:
        try:
            from orion_distributed_core.workers.ray_runtime import execute_swarm_tasks_ray

            return await execute_swarm_tasks_ray(tasks, runner)
        except ImportError:
            logger.warning("Ray runtime unavailable; falling back to asyncio")
            return await self.run_batch(tasks, runner, use_workers=False)
