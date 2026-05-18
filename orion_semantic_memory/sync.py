"""Subscribe to Kafka / in-memory bus for semantic memory telemetry (optional)."""

from __future__ import annotations

import logging

logger = logging.getLogger("orion.semmem.sync")

_registered = False


async def register_semantic_memory_subscriber() -> None:
    """Idempotent: log semantic.memory.* events for downstream observability."""
    global _registered
    from orion_semantic_memory.config import get_semantic_memory_config

    cfg = get_semantic_memory_config()
    if not cfg.enabled or not cfg.sync_subscribe or _registered:
        return

    from orion_distributed_core.kafka.event_routing.topics import SEMANTIC_MEMORY_EVENTS
    from orion_distributed_core.kafka.orchestration.event_bus import SemanticEventBus

    bus = SemanticEventBus.get()

    async def _sink(event) -> None:
        logger.info(
            "semantic_memory_bus wf=%s type=%s u=%s",
            getattr(event, "workflow_id", ""),
            getattr(event, "event_type", ""),
            getattr(event, "uncertainty", 0.0),
        )

    try:
        await bus.subscribe(SEMANTIC_MEMORY_EVENTS, _sink)
        _registered = True
    except Exception as exc:
        logger.warning("semantic memory bus subscribe failed: %s", exc)
