"""Typed models for episodic, hierarchical, and replay memory."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class MemoryLayer:
    """L0 raw → L1 compressed → L2 ontology pointer."""

    layer_id: str  # "L0" | "L1" | "L2"
    text: str
    token_estimate: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TemporalEdge:
    """Directed temporal relation between memory nodes."""

    src_id: str
    dst_id: str
    relation: str  # e.g. "follows", "refines", "swarm_merge"
    ts_unix: float
    weight: float = 1.0
    uncertainty: float = 0.0


@dataclass
class EpisodicRecord:
    """One workflow-bound reasoning episode."""

    episode_id: str
    workflow_id: str
    user_id: str
    topic: str
    layers: List[MemoryLayer]
    qipsr_uncertainty: float
    ontology_registry_key: str = ""
    created_ts: float = 0.0
    payload_refs: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "episode_id": self.episode_id,
            "workflow_id": self.workflow_id,
            "user_id": self.user_id,
            "topic": self.topic,
            "layers": [
                {"layer_id": L.layer_id, "text": L.text, "token_estimate": L.token_estimate, "metadata": L.metadata}
                for L in self.layers
            ],
            "qipsr_uncertainty": self.qipsr_uncertainty,
            "ontology_registry_key": self.ontology_registry_key,
            "created_ts": self.created_ts,
            "payload_refs": self.payload_refs,
        }

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "EpisodicRecord":
        layers = [
            MemoryLayer(
                layer_id=str(x.get("layer_id", "L0")),
                text=str(x.get("text", "")),
                token_estimate=int(x.get("token_estimate", 0)),
                metadata=dict(x.get("metadata") or {}),
            )
            for x in (d.get("layers") or [])
        ]
        return cls(
            episode_id=str(d.get("episode_id", "")),
            workflow_id=str(d.get("workflow_id", "")),
            user_id=str(d.get("user_id", "")),
            topic=str(d.get("topic", "")),
            layers=layers,
            qipsr_uncertainty=float(d.get("qipsr_uncertainty", 0.0)),
            ontology_registry_key=str(d.get("ontology_registry_key", "")),
            created_ts=float(d.get("created_ts", 0.0)),
            payload_refs=dict(d.get("payload_refs") or {}),
        )


@dataclass
class ReplaySnapshot:
    """Replayable reasoning state for a workflow."""

    snapshot_id: str
    workflow_id: str
    topic: str
    stages: List[Dict[str, Any]]
    final_episode_id: str = ""
    compressed_bundle: str = ""
    uncertainty_trace: List[float] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "snapshot_id": self.snapshot_id,
            "workflow_id": self.workflow_id,
            "topic": self.topic,
            "stages": self.stages,
            "final_episode_id": self.final_episode_id,
            "compressed_bundle": self.compressed_bundle,
            "uncertainty_trace": self.uncertainty_trace,
        }


@dataclass
class MemoryTelemetry:
    """Operational counters for observability and SRE dashboards."""

    episodes_written: int = 0
    augment_calls: int = 0
    graph_writes: int = 0
    redis_ops: int = 0
    neo4j_ops: int = 0
    chroma_ops: int = 0
    faiss_ops: int = 0
    pinecone_ops: int = 0
    kafka_events: int = 0
    errors_total: int = 0
    last_error: str = ""
    last_operation_ms: float = 0.0
