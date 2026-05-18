"""Swarm intelligence domain models."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import uuid4

from pydantic import BaseModel, Field


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _new_id(prefix: str = "") -> str:
    return f"{prefix}{uuid4()}" if prefix else str(uuid4())


class SwarmClusterRole(str, Enum):
    QUEEN = "queen"
    CLUSTER_LEAD = "cluster_lead"
    SPECIALIST = "specialist"
    SCOUT = "scout"
    SYNTHESIZER = "synthesizer"


class SwarmTaskStatus(str, Enum):
    PENDING = "pending"
    ROUTED = "routed"
    RUNNING = "running"
    VOTING = "voting"
    COMPLETED = "completed"
    FAILED = "failed"
    PRUNED = "pruned"


class SwarmAgentSpec(BaseModel):
    agent_id: str
    cluster_id: str
    role: SwarmClusterRole = SwarmClusterRole.SPECIALIST
    ontology_tags: List[str] = Field(default_factory=list)
    confidence_floor: float = 0.25
    max_parallel: int = 4
    vnext_agent_key: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class SwarmTask(BaseModel):
    task_id: str = Field(default_factory=lambda: _new_id("task-"))
    workflow_id: str
    parent_task_id: Optional[str] = None
    cluster_id: str = ""
    agent_id: Optional[str] = None
    objective: str = ""
    semantic_context: Dict[str, Any] = Field(default_factory=dict)
    status: SwarmTaskStatus = SwarmTaskStatus.PENDING
    priority: float = 0.5
    confidence: float = 0.5
    uncertainty: float = 0.5
    depth: int = 0
    created_at: datetime = Field(default_factory=_utc_now)
    completed_at: Optional[datetime] = None
    result: Dict[str, Any] = Field(default_factory=dict)
    trace: List[str] = Field(default_factory=list)


class SwarmVote(BaseModel):
    vote_id: str = Field(default_factory=lambda: _new_id("vote-"))
    workflow_id: str
    task_id: str
    agent_id: str
    hypothesis: str
    weight: float = 1.0
    confidence: float = 0.5
    semantic_embedding_key: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class SwarmConsensusResult(BaseModel):
    workflow_id: str
    task_id: str
    winning_hypothesis: str
    consensus_confidence: float
    vote_count: int
    dissent_ratio: float = 0.0
    votes: List[SwarmVote] = Field(default_factory=list)
    reasoning_merge: Dict[str, Any] = Field(default_factory=dict)


class SwarmWorkflow(BaseModel):
    workflow_id: str = Field(default_factory=lambda: _new_id("swarm-"))
    topic: str
    parent_workflow_id: Optional[str] = None
    mcp_workflow_id: Optional[str] = None
    queen_agent_id: str = "swarm_queen"
    cluster_ids: List[str] = Field(default_factory=list)
    task_ids: List[str] = Field(default_factory=list)
    phase: str = "pending"
    global_confidence: float = 0.5
    global_uncertainty: float = 0.5
    ontology_lock: Dict[str, Any] = Field(default_factory=dict)
    semantic_collapse: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=_utc_now)
    metadata: Dict[str, Any] = Field(default_factory=dict)
