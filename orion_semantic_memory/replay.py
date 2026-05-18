"""Semantic replay — persist and load workflow reasoning snapshots."""

from __future__ import annotations

import json
import time
import uuid
from typing import Any, Dict, List, Optional

from orion_semantic_memory.models import ReplaySnapshot
from orion_semantic_memory.backends.redis_store import RedisSemanticIndex
from orion_semantic_memory.config import SemanticMemoryConfig


def build_snapshot(
    *,
    workflow_id: str,
    topic: str,
    stages: List[Dict[str, Any]],
    final_episode_id: str,
    compressed_bundle: str,
    uncertainty_trace: List[float],
) -> ReplaySnapshot:
    return ReplaySnapshot(
        snapshot_id=f"rpl-{uuid.uuid4().hex[:12]}",
        workflow_id=workflow_id,
        topic=topic,
        stages=stages[-32:],
        final_episode_id=final_episode_id,
        compressed_bundle=compressed_bundle[:24_000],
        uncertainty_trace=uncertainty_trace[-128:],
    )


async def persist_replay(
    snapshot: ReplaySnapshot,
    redis_index: Optional[RedisSemanticIndex],
    cfg: SemanticMemoryConfig,
) -> str:
    if redis_index is None or not cfg.use_redis_shared or not cfg.redis_url:
        return snapshot.snapshot_id
    raw = json.dumps(snapshot.to_dict(), default=str)
    await redis_index.set_replay_snapshot(snapshot.snapshot_id, raw)
    await redis_index.set_replay_snapshot(f"wf:{snapshot.workflow_id}:latest", raw)
    return snapshot.snapshot_id


async def load_replay(snapshot_id: str, redis_index: Optional[RedisSemanticIndex]) -> Optional[Dict[str, Any]]:
    if redis_index is None:
        return None
    raw = await redis_index.get_replay_snapshot(snapshot_id)
    if not raw:
        return None
    try:
        return json.loads(raw)
    except Exception:
        return None
