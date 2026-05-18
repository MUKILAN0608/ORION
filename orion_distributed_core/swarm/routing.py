"""Distributed workflow routing — Kafka topics + MCP coordinator."""

from __future__ import annotations

import logging
from typing import Any, Dict, Optional

from orion_distributed_core.kafka.event_routing.topics import (
    AGENT_OUTPUTS,
    SWARM_COORDINATION,
    SWARM_TASKS,
    SWARM_VOTES,
)
from orion_distributed_core.kafka.orchestration.event_bus import SemanticEventBus
from orion_distributed_core.mcp.orchestration.coordinator import MCPCoordinator
from orion_distributed_core.swarm.models import SwarmTask, SwarmVote, SwarmWorkflow

logger = logging.getLogger("orion.swarm.routing")


class SwarmWorkflowRouter:
    """Routes swarm events to Kafka and MCP workflow contracts."""

    def __init__(
        self,
        bus: Optional[SemanticEventBus] = None,
        coordinator: Optional[MCPCoordinator] = None,
    ) -> None:
        self.bus = bus or SemanticEventBus.get()
        self.coordinator = coordinator or MCPCoordinator(bus=self.bus)

    def bind_mcp_workflow(self, swarm_wf: SwarmWorkflow) -> str:
        mcp_wf = self.coordinator.start_workflow(
            swarm_wf.topic,
            parent_id=swarm_wf.parent_workflow_id,
        )
        swarm_wf.mcp_workflow_id = mcp_wf.workflow_id
        return mcp_wf.workflow_id

    async def emit_swarm_phase(
        self,
        swarm_wf: SwarmWorkflow,
        phase: str,
        payload: Optional[Dict[str, Any]] = None,
    ) -> None:
        wf_id = swarm_wf.mcp_workflow_id or swarm_wf.workflow_id
        await self.bus.emit(
            "swarm.coordination",
            wf_id,
            semantic_context={
                "swarm_workflow_id": swarm_wf.workflow_id,
                "phase": phase,
                "global_confidence": swarm_wf.global_confidence,
            },
            payload=payload or {},
            topic=SWARM_COORDINATION,
            execution_trace=[f"swarm:{phase}"],
        )

    async def emit_task_routed(self, task: SwarmTask) -> None:
        await self.bus.emit(
            "swarm.task",
            task.workflow_id,
            semantic_context={"task_id": task.task_id, "cluster_id": task.cluster_id},
            uncertainty=task.uncertainty,
            payload={"objective": task.objective[:500], "status": task.status.value},
            topic=SWARM_TASKS,
            execution_trace=task.trace,
        )

    async def emit_vote(self, vote: SwarmVote) -> None:
        await self.bus.emit(
            "swarm.vote",
            vote.workflow_id,
            semantic_context={"task_id": vote.task_id, "agent_id": vote.agent_id},
            payload={"hypothesis_preview": vote.hypothesis[:300], "weight": vote.weight},
            topic=SWARM_VOTES,
            execution_trace=[f"vote:{vote.agent_id}"],
        )

    async def emit_agent_output(
        self,
        workflow_id: str,
        agent_id: str,
        result: Dict[str, Any],
        *,
        uncertainty: float = 0.0,
    ) -> None:
        await self.bus.emit(
            "agent.output",
            workflow_id,
            semantic_context={"agent_id": agent_id, "swarm": True},
            uncertainty=uncertainty,
            payload=result,
            topic=AGENT_OUTPUTS,
            execution_trace=[f"swarm:agent:{agent_id}"],
        )
