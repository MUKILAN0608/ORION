"""ORION vNext pipeline ↔ MCP distributed layer."""

from __future__ import annotations

import logging
from typing import Any, Dict, Optional

from orion_distributed_core.integrations.memory.bridge import emit_memory_update
from orion_distributed_core.integrations.quantum_nlp.bridge import emit_qipsr_analysis
from orion_distributed_core.integrations.retrieval.bridge import emit_retrieval_bundle
from orion_distributed_core.kafka.event_routing.topics import NOVELTY_ANALYSIS, TELEMETRY
from orion_distributed_core.kafka.orchestration.event_bus import SemanticEventBus
from orion_distributed_core.mcp.orchestration.coordinator import MCPCoordinator
from orion_distributed_core.mcp.streaming.websocket_hub import WorkflowStreamHub

logger = logging.getLogger("orion.integrations.vnext")


class VNextDistributedSession:
    """Wraps a single vNext run with workflow_id and event emission."""

    def __init__(self, topic: str, user_id: str = ""):
        self.topic = topic
        self.user_id = user_id
        self.coordinator = MCPCoordinator()
        self.workflow = self.coordinator.start_workflow(topic)
        self.workflow_id = self.workflow.workflow_id
        self._bus = SemanticEventBus.get()
        self._ws = WorkflowStreamHub.get()

    async def on_start(self) -> None:
        await self.coordinator.emit_workflow_start(self.workflow)
        await self._ws.broadcast_dict(
            {"type": "workflow_start", "workflow_id": self.workflow_id, "topic": self.topic}
        )

    async def on_stage(self, stage: str, payload: Optional[Dict[str, Any]] = None) -> None:
        event = await self._bus.emit(
            "telemetry",
            self.workflow_id,
            payload={"stage": stage, **(payload or {})},
            topic=TELEMETRY,
            execution_trace=[f"vnext:{stage}"],
        )
        await self._ws.broadcast(event)

    async def on_literature(self, refs: list, papers: list) -> None:
        await emit_retrieval_bundle(self.workflow_id, self.topic, papers or refs)

    async def on_qipsr(self, analysis: Dict[str, Any]) -> None:
        await emit_qipsr_analysis(self.workflow_id, analysis, query=self.topic)

    async def on_memory(self, memory_context: str) -> None:
        await emit_memory_update(self.workflow_id, user_id=self.user_id, memory_excerpt=memory_context)

    async def on_novelty(self, validation_text: str) -> None:
        await self._bus.emit(
            "novelty.analysis",
            self.workflow_id,
            semantic_context={"validation_len": len(validation_text)},
            payload={"preview": validation_text[:600]},
            topic=NOVELTY_ANALYSIS,
        )

    async def on_complete(self, result: Dict[str, Any], *, status: str = "completed") -> None:
        await self.coordinator.complete_workflow(self.workflow_id, status=status)
        await self._ws.broadcast_dict(
            {
                "type": "workflow_complete",
                "workflow_id": self.workflow_id,
                "status": status,
                "ranked_count": len(result.get("ranked_references") or []),
            }
        )
        result["distributed"] = {
            "workflow_id": self.workflow_id,
            "mcp_context": self.coordinator.get_context(self.workflow_id),
        }

    async def on_error(self, error: str) -> None:
        await self.coordinator.complete_workflow(self.workflow_id, status="failed")
        await self._bus.emit(
            "telemetry",
            self.workflow_id,
            payload={"error": error[:500]},
            topic=TELEMETRY,
        )
