"""Professional memory domain models — tiers, retrieval bundles, health reports."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional


class MemoryTier(str, Enum):
    """ORION memory tiers — isolation and governance rules per tier."""

    L0_VALIDATED_SCIENTIFIC = "L0_validated_scientific"  # Pinecone shared research cycles
    L1_EPISODIC_DISTRIBUTED = "L1_episodic_distributed"  # Redis + ADSM hierarchical
    L2_GRAPH_COGNITION = "L2_graph_cognition"  # NetworkX + Neo4j scientific topology
    L3_NOVELTY_QUARANTINE = "L3_novelty_quarantine"  # Redis HGFC — never L0 without validation
    L4_SWARM_EPHEMERAL = "L4_swarm_ephemeral"  # Redis TTL swarm working memory


@dataclass
class MemoryLayerContribution:
    tier: str
    source: str
    token_estimate: int
    hit_count: int = 0
    latency_ms: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "tier": self.tier,
            "source": self.source,
            "token_estimate": self.token_estimate,
            "hit_count": self.hit_count,
            "latency_ms": self.latency_ms,
            "metadata": self.metadata,
        }


@dataclass
class MemoryRetrievalResult:
    context_text: str
    layers: List[MemoryLayerContribution] = field(default_factory=list)
    total_latency_ms: float = 0.0
    workflow_id: str = ""
    user_id: str = ""
    governance_note: str = (
        "Generated novelty is isolated in L3 quarantine and never merged into L0 retrieval."
    )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "context_text": self.context_text,
            "context_length": len(self.context_text or ""),
            "layers": [
                {
                    "tier": L.tier,
                    "source": L.source,
                    "token_estimate": L.token_estimate,
                    "hit_count": L.hit_count,
                    "latency_ms": L.latency_ms,
                    "metadata": L.metadata,
                }
                for L in self.layers
            ],
            "total_latency_ms": self.total_latency_ms,
            "workflow_id": self.workflow_id,
            "user_id": self.user_id,
            "governance_note": self.governance_note,
        }


@dataclass
class MemoryStoreResult:
    ok: bool
    pinecone_stored: bool = False
    episode_recorded: bool = False
    replay_snapshot_id: str = ""
    tiers_written: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "ok": self.ok,
            "pinecone_stored": self.pinecone_stored,
            "episode_recorded": self.episode_recorded,
            "replay_snapshot_id": self.replay_snapshot_id,
            "tiers_written": self.tiers_written,
            "errors": self.errors,
        }


@dataclass
class MemoryHealthReport:
    status: str  # ok | degraded | disabled
    architecture_version: str = "2.0"
    tiers: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    neo4j: Dict[str, Any] = field(default_factory=dict)
    metrics: Dict[str, Any] = field(default_factory=dict)
    recommendations: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "status": self.status,
            "architecture_version": self.architecture_version,
            "tiers": self.tiers,
            "neo4j": self.neo4j,
            "metrics": self.metrics,
            "recommendations": self.recommendations,
        }
