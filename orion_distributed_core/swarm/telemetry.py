"""Distributed swarm telemetry."""

from __future__ import annotations

import logging
import time
from typing import Any, Dict, Optional

from orion_distributed_core.kafka.event_routing.topics import TELEMETRY
from orion_distributed_core.kafka.orchestration.event_bus import SemanticEventBus

logger = logging.getLogger("orion.swarm.telemetry")


class SwarmTelemetry:
    def __init__(self, bus: Optional[SemanticEventBus] = None) -> None:
        self.bus = bus or SemanticEventBus.get()
        self._counters: Dict[str, int] = {}

    def inc(self, metric: str, delta: int = 1) -> None:
        self._counters[metric] = self._counters.get(metric, 0) + delta

    async def record(
        self,
        workflow_id: str,
        event: str,
        payload: Optional[Dict[str, Any]] = None,
        *,
        uncertainty: float = 0.0,
    ) -> None:
        self.inc(event)
        await self.bus.emit(
            "telemetry",
            workflow_id,
            payload={"swarm_metric": event, **(payload or {}), "counters": dict(self._counters)},
            uncertainty=uncertainty,
            topic=TELEMETRY,
            execution_trace=[f"swarm_telemetry:{event}"],
        )

    async def timing(
        self,
        workflow_id: str,
        stage: str,
        started: float,
        extra: Optional[Dict[str, Any]] = None,
    ) -> None:
        elapsed = round(time.perf_counter() - started, 4)
        await self.record(
            workflow_id,
            f"timing.{stage}",
            {"elapsed_seconds": elapsed, **(extra or {})},
        )

    def snapshot(self) -> Dict[str, int]:
        return dict(self._counters)
