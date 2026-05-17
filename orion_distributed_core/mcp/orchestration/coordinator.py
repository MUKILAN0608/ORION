"""MCP orchestration coordinator — workflow lifecycle + semantic propagation."""

from __future__ import annotations

import logging
from typing import Any, AsyncIterator, Dict, List, Optional

from orion_distributed_core.kafka.event_routing.topics import TELEMETRY, WORKFLOW_EXECUTION
from orion_distributed_core.kafka.orchestration.event_bus import SemanticEventBus
from orion_distributed_core.mcp.orchestration.contracts import AgentExecutionContract
from orion_distributed_core.mcp.protocol.schemas import (
    OrchestrationPhase,
    SemanticMessage,
    WorkflowExecutionContract,
)

logger = logging.getLogger("orion.mcp.coordinator")


class MCPCoordinator:
    """
    Central MCP coordination — does not replace LangGraph/vNext;
    wraps execution with contracts, events, and context sync.
    """

    def __init__(self, bus: Optional[SemanticEventBus] = None):
        self.bus = bus or SemanticEventBus.get()
        self._workflows: Dict[str, WorkflowExecutionContract] = {}
        self._contexts: Dict[str, Dict[str, Any]] = {}
        self._agents: Dict[str, AgentExecutionContract] = {}

    def register_agent(self, contract: AgentExecutionContract) -> None:
        self._agents[contract.agent_id] = contract

    def start_workflow(self, topic: str, *, parent_id: Optional[str] = None) -> WorkflowExecutionContract:
        contract = WorkflowExecutionContract(topic=topic, parent_workflow_id=parent_id)
        if parent_id and parent_id in self._workflows:
            contract.lineage = list(self._workflows[parent_id].lineage) + [parent_id]
        contract.phase = OrchestrationPhase.RUNNING
        self._workflows[contract.workflow_id] = contract
        self._contexts[contract.workflow_id] = {
            "topic": topic,
            "reasoning_chain": [],
            "uncertainty_trace": [],
        }
        return contract

    async def emit_workflow_start(self, workflow: WorkflowExecutionContract) -> None:
        await self.bus.emit(
            "workflow.execution",
            workflow.workflow_id,
            semantic_context={"topic": workflow.topic, "phase": workflow.phase.value},
            topic=WORKFLOW_EXECUTION,
            execution_trace=["workflow:start"],
        )

    async def run_agent(
        self,
        workflow_id: str,
        agent_id: str,
        semantic_context: Dict[str, Any],
        *,
        uncertainty: float = 0.0,
    ) -> SemanticMessage:
        contract = self._agents.get(agent_id)
        if not contract:
            raise KeyError(f"Agent not registered: {agent_id}")

        message = SemanticMessage(
            workflow_id=workflow_id,
            agent_id=agent_id,
            semantic_context=semantic_context,
            uncertainty=uncertainty,
            trace=[f"coordinator:dispatch:{agent_id}"],
        )

        ctx = self._contexts.setdefault(workflow_id, {})
        ctx["reasoning_chain"] = list(ctx.get("reasoning_chain", [])) + [agent_id]
        ctx["uncertainty_trace"] = list(ctx.get("uncertainty_trace", [])) + [uncertainty]

        await self.bus.emit(
            "agent.output",
            workflow_id,
            semantic_context=semantic_context,
            uncertainty=uncertainty,
            payload={"agent_id": agent_id, "phase": "start"},
            execution_trace=message.trace,
        )

        result = await contract.invoke(message)
        self._merge_context(workflow_id, result)

        await self.bus.emit(
            "agent.output",
            workflow_id,
            semantic_context=result.semantic_context,
            uncertainty=result.uncertainty,
            payload={"agent_id": agent_id, "phase": "complete"},
            execution_trace=result.trace,
        )
        return result

    async def stream_agent(
        self,
        workflow_id: str,
        agent_id: str,
        semantic_context: Dict[str, Any],
    ) -> AsyncIterator[str]:
        contract = self._agents.get(agent_id)
        if not contract:
            raise KeyError(f"Agent not registered: {agent_id}")
        message = SemanticMessage(
            workflow_id=workflow_id,
            agent_id=agent_id,
            semantic_context=semantic_context,
        )
        async for chunk in contract.stream(message):
            await self.bus.emit(
                "telemetry",
                workflow_id,
                payload={"stream_chunk": chunk[:500], "agent_id": agent_id},
                topic=TELEMETRY,
            )
            yield chunk

    def _merge_context(self, workflow_id: str, message: SemanticMessage) -> None:
        ctx = self._contexts.setdefault(workflow_id, {})
        ctx["last_agent"] = message.agent_id
        ctx["last_semantic"] = message.semantic_context
        ctx["uncertainty"] = message.uncertainty
        if workflow_id in self._workflows:
            wf = self._workflows[workflow_id]
            wf.semantic_snapshot = {**wf.semantic_snapshot, **message.semantic_context}
            wf.uncertainty_budget = min(wf.uncertainty_budget, 1.0 - message.uncertainty * 0.1)

    def get_context(self, workflow_id: str) -> Dict[str, Any]:
        return dict(self._contexts.get(workflow_id, {}))

    async def complete_workflow(self, workflow_id: str, *, status: str = "completed") -> None:
        wf = self._workflows.get(workflow_id)
        if wf:
            wf.phase = OrchestrationPhase.COMPLETED if status == "completed" else OrchestrationPhase.FAILED
        await self.bus.emit(
            "workflow.execution",
            workflow_id,
            semantic_context=self.get_context(workflow_id),
            payload={"status": status},
            topic=WORKFLOW_EXECUTION,
        )

    def replay_workflow_events(self, workflow_id: str) -> List[Any]:
        events = []
        for topic in self.bus.config.topics:
            for ev in self.bus.replay(topic, 200):
                if ev.workflow_id == workflow_id:
                    events.append(ev)
        return events

    def list_active_workflows(self) -> Dict[str, WorkflowExecutionContract]:
        return dict(self._workflows)
