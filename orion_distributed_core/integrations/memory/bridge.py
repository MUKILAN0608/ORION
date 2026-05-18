"""Semantic memory ↔ distributed memory update events."""

from __future__ import annotations

from typing import Any, Dict, Optional

from orion_distributed_core.kafka.event_routing.topics import MEMORY_UPDATES, SEMANTIC_MEMORY_EVENTS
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


async def emit_semantic_memory_event(
    workflow_id: str,
    event_type: str,
    *,
    user_id: str = "",
    payload: Optional[Dict[str, Any]] = None,
) -> None:
    """Kafka/MCP-aligned semantic memory episode / graph / replay signals."""
    bus = SemanticEventBus.get()
    await bus.emit(
        event_type,
        workflow_id,
        semantic_context={"user_id": user_id},
        payload=payload or {},
        topic=SEMANTIC_MEMORY_EVENTS,
    )
