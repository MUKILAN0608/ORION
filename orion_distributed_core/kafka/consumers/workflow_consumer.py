"""Workflow event consumer — registers handlers on semantic bus."""

from __future__ import annotations

import asyncio
import logging
from typing import Awaitable, Callable, List, Optional

from orion_distributed_core.kafka.event_routing.topics import WORKFLOW_EXECUTION
from orion_distributed_core.kafka.orchestration.event_bus import SemanticEventBus
from orion_distributed_core.mcp.protocol.schemas import SemanticEvent

logger = logging.getLogger("orion.kafka.workflow_consumer")

Handler = Callable[[SemanticEvent], Awaitable[None]]


class WorkflowEventConsumer:
    def __init__(self, bus: Optional[SemanticEventBus] = None):
        self._bus = bus or SemanticEventBus.get()
        self._handlers: List[Handler] = []
        self._running = False

    def register(self, handler: Handler) -> None:
        self._handlers.append(handler)

    async def start(self) -> None:
        self._running = True

        async def _dispatch(event: SemanticEvent) -> None:
            for h in self._handlers:
                try:
                    await h(event)
                except Exception as exc:
                    logger.error("workflow handler error: %s", exc)

        await self._bus.subscribe(WORKFLOW_EXECUTION, _dispatch)
        logger.info("WorkflowEventConsumer subscribed to %s", WORKFLOW_EXECUTION)

    async def run_forever(self) -> None:
        """Keep consumer alive (in-memory bus is push-based; Kafka uses worker process)."""
        await self.start()
        while self._running:
            await asyncio.sleep(1.0)

    def stop(self) -> None:
        self._running = False
