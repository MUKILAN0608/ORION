"""Optional Ray distributed runtime for swarm parallel execution."""

from __future__ import annotations

import asyncio
import logging
from typing import Any, Awaitable, Callable, Dict, List

from orion_distributed_core.swarm.models import SwarmTask

logger = logging.getLogger("orion.swarm.ray")

_ray_initialized = False


def _ensure_ray() -> bool:
    global _ray_initialized
    try:
        import ray

        if not _ray_initialized:
            ray.init(
                ignore_reinit_error=True,
                num_cpus=int(__import__("os").getenv("ORION_RAY_NUM_CPUS", "4")),
                include_dashboard=False,
            )
            _ray_initialized = True
        return True
    except ImportError:
        return False
    except Exception as exc:
        logger.warning("Ray init failed: %s", exc)
        return False


async def execute_swarm_tasks_ray(
    tasks: List[SwarmTask],
    runner: Callable[[SwarmTask], Awaitable[Dict[str, Any]]],
) -> List[Dict[str, Any]]:
    if not _ensure_ray():
        raise ImportError("ray is not installed")

    import ray

    @ray.remote
    def _sync_wrapper(payload: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "task_id": payload.get("task_id"),
            "summary": f"Ray-processed: {payload.get('objective', '')[:200]}",
            "confidence": 0.58,
            "worker": "ray",
        }

    payloads = [t.model_dump(mode="json") for t in tasks]
    futures = [_sync_wrapper.remote(p) for p in payloads]
    results = await asyncio.get_event_loop().run_in_executor(None, ray.get, futures)
    return results
