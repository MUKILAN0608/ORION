"""Semantic memory ↔ distributed memory update events."""

from __future__ import annotations

from typing import Any, Dict

from orion_distributed_core.kafka.event_routing.topics import MEMORY_UPDATES
from orion_distributed_core.kafka.orchestration.event_bus import SemanticEventBus


async def emit_memory_update(
    workflow_id: str,
    *,
    user_id: str = "",
    memory_excerpt: str = "",
    metadata: Optional[Dict[str, Any]] = None,
) -> None:
    bus = SemanticEventBus.get()
    await bus.emit(
        "memory.update",
        workflow_id,
        semantic_context={"user_id": user_id, "excerpt_len": len(memory_excerpt)},
        payload={"metadata": metadata or {}, "preview": memory_excerpt[:400]},
        topic=MEMORY_UPDATES,
    )
