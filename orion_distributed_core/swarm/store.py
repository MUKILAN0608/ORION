"""Swarm workflow state — in-memory with optional Redis persistence."""

from __future__ import annotations

import json
import logging
from typing import Any, Dict, List, Optional

from orion_distributed_core.config import get_config
from orion_distributed_core.swarm.models import (
    SwarmConsensusResult,
    SwarmTask,
    SwarmVote,
    SwarmWorkflow,
)

logger = logging.getLogger("orion.swarm.store")


class SwarmStateStore:
    def __init__(self) -> None:
        self._workflows: Dict[str, SwarmWorkflow] = {}
        self._tasks: Dict[str, SwarmTask] = {}
        self._votes: Dict[str, List[SwarmVote]] = {}
        self._consensus: Dict[str, SwarmConsensusResult] = {}
        self._event_log: Dict[str, List[Dict[str, Any]]] = {}

    def save_workflow(self, wf: SwarmWorkflow) -> None:
        self._workflows[wf.workflow_id] = wf
        self._append_event(wf.workflow_id, {"type": "workflow_saved", "phase": wf.phase})

    def get_workflow(self, workflow_id: str) -> Optional[SwarmWorkflow]:
        return self._workflows.get(workflow_id)

    def save_task(self, task: SwarmTask) -> None:
        self._tasks[task.task_id] = task
        wf = self._workflows.get(task.workflow_id)
        if wf and task.task_id not in wf.task_ids:
            wf.task_ids.append(task.task_id)
        self._append_event(task.workflow_id, {"type": "task", "task_id": task.task_id, "status": task.status.value})

    def get_task(self, task_id: str) -> Optional[SwarmTask]:
        return self._tasks.get(task_id)

    def list_tasks(self, workflow_id: str) -> List[SwarmTask]:
        return [t for t in self._tasks.values() if t.workflow_id == workflow_id]

    def add_vote(self, vote: SwarmVote) -> None:
        self._votes.setdefault(vote.task_id, []).append(vote)
        self._append_event(vote.workflow_id, {"type": "vote", "agent_id": vote.agent_id, "weight": vote.weight})

    def get_votes(self, task_id: str) -> List[SwarmVote]:
        return list(self._votes.get(task_id, []))

    def save_consensus(self, result: SwarmConsensusResult) -> None:
        self._consensus[result.task_id] = result
        self._append_event(result.workflow_id, {"type": "consensus", "confidence": result.consensus_confidence})

    def get_consensus(self, task_id: str) -> Optional[SwarmConsensusResult]:
        return self._consensus.get(task_id)

    def replay_events(self, workflow_id: str, limit: int = 200) -> List[Dict[str, Any]]:
        return list(self._event_log.get(workflow_id, [])[-limit:])

    def _append_event(self, workflow_id: str, event: Dict[str, Any]) -> None:
        self._event_log.setdefault(workflow_id, []).append(event)

    async def persist_redis(self, workflow_id: str) -> bool:
        cfg = get_config()
        if not cfg.redis_url:
            return False
        try:
            import redis.asyncio as aioredis

            client = aioredis.from_url(cfg.redis_url)
            wf = self._workflows.get(workflow_id)
            if wf:
                await client.set(
                    f"orion:swarm:wf:{workflow_id}",
                    wf.model_dump_json(),
                    ex=86400 * 7,
                )
            tasks = [t.model_dump(mode="json") for t in self.list_tasks(workflow_id)]
            await client.set(
                f"orion:swarm:tasks:{workflow_id}",
                json.dumps(tasks, default=str),
                ex=86400 * 7,
            )
            await client.aclose()
            return True
        except Exception as exc:
            logger.warning("Redis swarm persist failed: %s", exc)
            return False


_store: Optional[SwarmStateStore] = None


def get_swarm_store() -> SwarmStateStore:
    global _store
    if _store is None:
        _store = SwarmStateStore()
    return _store
