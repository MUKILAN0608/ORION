"""MCP-compatible semantic communication schemas (Pydantic v2)."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import uuid4

from pydantic import BaseModel, Field


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _new_id() -> str:
    return str(uuid4())


class OrchestrationPhase(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    STREAMING = "streaming"
    COMPLETED = "completed"
    FAILED = "failed"
    BLOCKED = "blocked"


class SemanticMessage(BaseModel):
    """Standard inter-agent semantic message."""

    message_id: str = Field(default_factory=_new_id)
    workflow_id: str
    agent_id: str
    semantic_context: Dict[str, Any] = Field(default_factory=dict)
    uncertainty: float = Field(default=0.0, ge=0.0, le=1.0)
    trace: List[str] = Field(default_factory=list)
    timestamp: datetime = Field(default_factory=_utc_now)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    orchestration_state: Dict[str, Any] = Field(default_factory=dict)
    execution_metadata: Dict[str, Any] = Field(default_factory=dict)
    reasoning_trace: List[Dict[str, Any]] = Field(default_factory=list)

    model_config = {"extra": "allow"}


class SemanticEvent(BaseModel):
    """Kafka / bus event envelope — MCP-compatible."""

    event_id: str = Field(default_factory=_new_id)
    topic: str
    workflow_id: str
    event_type: str
    semantic_context: Dict[str, Any] = Field(default_factory=dict)
    uncertainty: float = Field(default=0.0, ge=0.0, le=1.0)
    orchestration_metadata: Dict[str, Any] = Field(default_factory=dict)
    execution_trace: List[str] = Field(default_factory=list)
    routing_metadata: Dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=_utc_now)
    payload: Dict[str, Any] = Field(default_factory=dict)

    def to_message(self, agent_id: str = "system") -> SemanticMessage:
        return SemanticMessage(
            message_id=self.event_id,
            workflow_id=self.workflow_id,
            agent_id=agent_id,
            semantic_context=self.semantic_context,
            uncertainty=self.uncertainty,
            trace=self.execution_trace,
            timestamp=self.timestamp,
            metadata={**self.orchestration_metadata, "event_type": self.event_type},
            orchestration_state=self.routing_metadata,
            execution_metadata=self.payload,
        )


class WorkflowExecutionContract(BaseModel):
    """Orchestration execution contract metadata."""

    workflow_id: str = Field(default_factory=_new_id)
    topic: str = ""
    phase: OrchestrationPhase = OrchestrationPhase.PENDING
    parent_workflow_id: Optional[str] = None
    lineage: List[str] = Field(default_factory=list)
    semantic_snapshot: Dict[str, Any] = Field(default_factory=dict)
    uncertainty_budget: float = Field(default=1.0, ge=0.0, le=1.0)
    created_at: datetime = Field(default_factory=_utc_now)
    updated_at: datetime = Field(default_factory=_utc_now)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class AgentStateSnapshot(BaseModel):
    """Serializable agent state for replay / sync."""

    agent_id: str
    workflow_id: str
    state: Dict[str, Any] = Field(default_factory=dict)
    uncertainty: float = 0.0
    version: int = 1
    timestamp: datetime = Field(default_factory=_utc_now)
