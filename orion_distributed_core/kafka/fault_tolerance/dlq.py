"""Dead-letter queue handling for failed semantic events."""

from __future__ import annotations

import logging
from typing import List, Optional

from orion_distributed_core.config import get_config
from orion_distributed_core.kafka.orchestration.event_bus import SemanticEventBus
from orion_distributed_core.mcp.protocol.schemas import SemanticEvent

logger = logging.getLogger("orion.kafka.dlq")


class DeadLetterQueue:
    def __init__(self, bus: Optional[SemanticEventBus] = None):
        self._bus = bus or SemanticEventBus.get()
        self._config = get_config()

    def record(self, event: SemanticEvent, error: str) -> None:
        event.routing_metadata = {**event.routing_metadata, "dlq": True, "error": error[:300]}
        self._bus._dlq.append(event)
        logger.error("DLQ recorded event_id=%s type=%s: %s", event.event_id, event.event_type, error[:200])

    def snapshot(self) -> List[SemanticEvent]:
        return self._bus.dlq_snapshot()

    async def replay_to_topic(self, event: SemanticEvent, topic: Optional[str] = None) -> None:
        event.routing_metadata.pop("dlq", None)
        event.topic = topic or event.topic
        await self._bus._backend.publish(event)
