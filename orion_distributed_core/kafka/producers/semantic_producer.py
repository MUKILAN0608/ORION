"""Async semantic event producer facade."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from orion_distributed_core.kafka.orchestration.event_bus import SemanticEventBus
from orion_distributed_core.mcp.protocol.schemas import SemanticEvent


class SemanticEventProducer:
    def __init__(self, bus: Optional[SemanticEventBus] = None):
        self._bus = bus or SemanticEventBus.get()

    async def send(
        self,
        event_type: str,
        workflow_id: str,
        *,
        semantic_context: Optional[Dict[str, Any]] = None,
        uncertainty: float = 0.0,
        payload: Optional[Dict[str, Any]] = None,
        topic: Optional[str] = None,
        execution_trace: Optional[List[str]] = None,
    ) -> SemanticEvent:
        return await self._bus.emit(
            event_type,
            workflow_id,
            semantic_context=semantic_context,
            uncertainty=uncertainty,
            payload=payload,
            topic=topic,
            execution_trace=execution_trace,
        )
