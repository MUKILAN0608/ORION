"""Agent execution contracts — async invoke/process/stream + state serialization."""

from __future__ import annotations

import asyncio
from abc import ABC, abstractmethod
from typing import Any, AsyncIterator, Callable, Dict, Optional

from orion_distributed_core.mcp.protocol.schemas import AgentStateSnapshot, SemanticMessage


class AgentExecutionContract(ABC):
    """All ORION distributed agents implement this contract."""

    agent_id: str = "base_agent"

    @abstractmethod
    async def invoke(self, message: SemanticMessage) -> SemanticMessage:
        """Primary entry — process inbound semantic message."""

    @abstractmethod
    async def process(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Process raw payload dict (tool-style)."""

    @abstractmethod
    async def stream(self, message: SemanticMessage) -> AsyncIterator[str]:
        """Stream partial outputs."""

    @abstractmethod
    def serialize_state(self) -> AgentStateSnapshot:
        """Export serializable state."""

    @abstractmethod
    def load_state(self, snapshot: AgentStateSnapshot) -> None:
        """Restore from snapshot."""


class CallableAgentContract(AgentExecutionContract):
    """Wrap sync/async callables without modifying existing ORION agents."""

    def __init__(
        self,
        agent_id: str,
        handler: Callable[..., Any],
        *,
        stream_handler: Optional[Callable[..., AsyncIterator[str]]] = None,
    ):
        self.agent_id = agent_id
        self._handler = handler
        self._stream_handler = stream_handler
        self._internal_state: Dict[str, Any] = {}

    async def invoke(self, message: SemanticMessage) -> SemanticMessage:
        payload = {
            "workflow_id": message.workflow_id,
            "semantic_context": message.semantic_context,
            "uncertainty": message.uncertainty,
            "metadata": message.metadata,
        }
        result = await self.process(payload)
        return SemanticMessage(
            workflow_id=message.workflow_id,
            agent_id=self.agent_id,
            semantic_context=result.get("semantic_context", result),
            uncertainty=float(result.get("uncertainty", message.uncertainty)),
            trace=list(message.trace) + [f"{self.agent_id}:invoke"],
            metadata={**message.metadata, **result.get("metadata", {})},
            orchestration_state=result.get("orchestration_state", {}),
            execution_metadata=result.get("execution_metadata", {}),
            reasoning_trace=result.get("reasoning_trace", []),
        )

    async def process(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        if asyncio.iscoroutinefunction(self._handler):
            out = await self._handler(payload)
        else:
            out = await asyncio.to_thread(self._handler, payload)
        if isinstance(out, dict):
            return out
        return {"semantic_context": {"result": out}, "uncertainty": 0.3}

    async def stream(self, message: SemanticMessage) -> AsyncIterator[str]:
        if self._stream_handler:
            async for chunk in self._stream_handler(message):
                yield chunk
            return
        msg = await self.invoke(message)
        yield str(msg.semantic_context.get("summary", msg.semantic_context))[:2000]

    def serialize_state(self) -> AgentStateSnapshot:
        return AgentStateSnapshot(
            agent_id=self.agent_id,
            workflow_id=str(self._internal_state.get("workflow_id", "")),
            state=dict(self._internal_state),
            uncertainty=float(self._internal_state.get("uncertainty", 0.0)),
        )

    def load_state(self, snapshot: AgentStateSnapshot) -> None:
        self._internal_state = dict(snapshot.state)
        self._internal_state["workflow_id"] = snapshot.workflow_id
        self._internal_state["uncertainty"] = snapshot.uncertainty
