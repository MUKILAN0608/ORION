"""HGFC domain models — graph nodes, novelty records, federation scopes."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional


class MemoryRealm(str, Enum):
    """Federated isolation realms — generated novelty never bleeds into SHARED without validation."""

    PRIVATE_EPISODIC = "private_episodic"
    SHARED_SCIENTIFIC = "shared_scientific"
    GENERATED_NOVELTY = "generated_novelty"
    SWARM_WORKING = "swarm_working"


class GovernanceTier(str, Enum):
    """Tiered novelty governance actions for agents and orchestrators."""

    ACCEPT = "accept"
    MONITOR = "monitor"
    DIVERGE = "diverge"
    REJECT = "reject"
    EXPLORE_SPARSE = "explore_sparse"


class NoveltyLifecycle(str, Enum):
    GENERATED = "generated"
    QUARANTINED = "quarantined"
    VALIDATED = "validated"
    INTEGRATED = "integrated"
    REJECTED = "rejected"
    DECAYED = "decayed"


class GraphNodeKind(str, Enum):
    PAPER = "paper"
    CONCEPT = "concept"
    METHODOLOGY = "methodology"
    DATASET = "dataset"
    BENCHMARK = "benchmark"
    AUTHOR = "author"
    INSTITUTION = "institution"
    HYPOTHESIS = "hypothesis"
    SEMANTIC_STATE = "semantic_state"
    REASONING_TRACE = "reasoning_trace"


class GraphRelKind(str, Enum):
    CITES = "cites"
    EXTENDS = "extends"
    CONTRADICTS = "contradicts"
    IMPROVES = "improves"
    INFLUENCES = "influences"
    DERIVED_FROM = "derived_from"
    SIMILAR_TO = "similar_to"
    GENERATED_BY = "generated_by"
    VALIDATED_BY = "validated_by"


@dataclass
class GraphNode:
    node_id: str
    kind: GraphNodeKind
    label: str
    properties: Dict[str, Any] = field(default_factory=dict)


@dataclass
class GraphEdge:
    src_id: str
    dst_id: str
    rel: GraphRelKind
    weight: float = 1.0
    properties: Dict[str, Any] = field(default_factory=dict)


@dataclass
class NoveltyFingerprint:
    novelty_id: str
    semantic_fingerprint: str
    topology_signature: str
    methodology_fingerprint: str
    novelty_embedding: List[float]
    semantic_entropy: float
    probabilistic_hash: str
    temporal_id: str
    user_id: str
    workflow_id: str
    lifecycle: NoveltyLifecycle = NoveltyLifecycle.QUARANTINED
    created_ts: float = 0.0
    collision_probability: float = 0.0
    originality_score: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "novelty_id": self.novelty_id,
            "semantic_fingerprint": self.semantic_fingerprint,
            "topology_signature": self.topology_signature,
            "methodology_fingerprint": self.methodology_fingerprint,
            "novelty_embedding": self.novelty_embedding[:16],
            "semantic_entropy": self.semantic_entropy,
            "probabilistic_hash": self.probabilistic_hash,
            "temporal_id": self.temporal_id,
            "user_id": self.user_id,
            "workflow_id": self.workflow_id,
            "lifecycle": self.lifecycle.value,
            "created_ts": self.created_ts,
            "collision_probability": self.collision_probability,
            "originality_score": self.originality_score,
            "metadata": self.metadata,
        }


@dataclass
class GovernanceVerdict:
    accepted: bool
    collision_probability: float
    originality_score: float
    recursive_risk: float
    saturation_estimate: float
    action: str
    tier: GovernanceTier = GovernanceTier.ACCEPT
    confidence_band: str = "high"
    nearest_prior_id: str = ""
    nearest_prior_similarity: float = 0.0
    reasons: List[str] = field(default_factory=list)
    sparse_exploration_hints: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "accepted": self.accepted,
            "collision_probability": self.collision_probability,
            "originality_score": self.originality_score,
            "recursive_risk": self.recursive_risk,
            "saturation_estimate": self.saturation_estimate,
            "action": self.action,
            "tier": self.tier.value,
            "confidence_band": self.confidence_band,
            "nearest_prior_id": self.nearest_prior_id,
            "nearest_prior_similarity": self.nearest_prior_similarity,
            "reasons": self.reasons,
            "sparse_exploration_hints": self.sparse_exploration_hints,
        }


@dataclass
class HybridRetrievalBundle:
    vector_hits: List[Dict[str, Any]] = field(default_factory=list)
    graph_expansion: List[Dict[str, Any]] = field(default_factory=list)
    interdisciplinary_bridges: List[Dict[str, Any]] = field(default_factory=list)
    topology_metrics: Dict[str, Any] = field(default_factory=dict)
    governance: Optional[GovernanceVerdict] = None
    context_text: str = ""
    realm: MemoryRealm = MemoryRealm.SHARED_SCIENTIFIC
    pipeline_trace: Dict[str, Any] = field(default_factory=dict)
    retrieval_scores: List[Dict[str, Any]] = field(default_factory=list)
