"""HGFC configuration — hybrid graph-centric federated semantic cognition."""

from __future__ import annotations

import os
from dataclasses import dataclass


def _env_bool(key: str, default: str = "false") -> bool:
    return os.getenv(key, default).strip().lower() in {"1", "true", "yes", "on"}


def _env_int(key: str, default: int) -> int:
    try:
        return int(os.getenv(key, str(default)))
    except ValueError:
        return default


def _env_float(key: str, default: float) -> float:
    try:
        return float(os.getenv(key, str(default)))
    except ValueError:
        return default


@dataclass(frozen=True)
class HGFCConfig:
    enabled: bool
    schema_version: str
    # Novelty governance
    collision_threshold: float
    recursive_risk_threshold: float
    originality_min_score: float
    quarantine_required: bool
    # Retrieval
    vector_top_k: int
    graph_expand_hops: int
    graph_expand_limit: int
    hybrid_max_context_tokens: int
    # Federation
    isolate_generated_novelty: bool
    allow_shared_scientific_ingest: bool
    # Graph
    use_neo4j_scientific: bool
    neo4j_uri: str
    neo4j_user: str
    neo4j_password: str
    graph_max_nodes: int
    # Temporal
    novelty_decay_half_life_days: float
    # Exploration
    force_sparse_on_collision: bool
    # Swarm
    swarm_ttl_seconds: int
    # Integration
    prefer_over_adsm: bool
    otel_spans: bool
    # Professional / advanced
    telemetry_enabled: bool
    use_sentence_transformers: bool
    embedding_dim: int
    use_faiss_collision_index: bool
    max_retries: int
    retry_backoff_ms: int
    rerank_vector_weight: float
    rerank_graph_weight: float
    enable_interdisciplinary_bridges: bool
    governance_tier_monitor_threshold: float

    @classmethod
    def from_env(cls) -> "HGFCConfig":
        return cls(
            enabled=_env_bool("ORION_HGFC_ENABLED", "false"),
            schema_version=os.getenv("ORION_HGFC_SCHEMA_VERSION", "1").strip() or "1",
            collision_threshold=_env_float("ORION_HGFC_COLLISION_THRESHOLD", 0.72),
            recursive_risk_threshold=_env_float("ORION_HGFC_RECURSIVE_RISK_THRESHOLD", 0.65),
            originality_min_score=_env_float("ORION_HGFC_ORIGINALITY_MIN", 0.38),
            quarantine_required=_env_bool("ORION_HGFC_QUARANTINE_REQUIRED", "true"),
            vector_top_k=_env_int("ORION_HGFC_VECTOR_TOP_K", 12),
            graph_expand_hops=_env_int("ORION_HGFC_GRAPH_HOPS", 2),
            graph_expand_limit=_env_int("ORION_HGFC_GRAPH_EXPAND_LIMIT", 40),
            hybrid_max_context_tokens=_env_int("ORION_HGFC_CONTEXT_TOKENS", 768),
            isolate_generated_novelty=_env_bool("ORION_HGFC_ISOLATE_NOVELTY", "true"),
            allow_shared_scientific_ingest=_env_bool("ORION_HGFC_SHARED_INGEST", "true"),
            use_neo4j_scientific=_env_bool("ORION_HGFC_NEO4J", "false"),
            neo4j_uri=os.getenv("ORION_NEO4J_URI", os.getenv("NEO4J_URI", "bolt://localhost:7687")).strip(),
            neo4j_user=os.getenv("ORION_NEO4J_USER", os.getenv("NEO4J_USER", "neo4j")).strip(),
            neo4j_password=os.getenv("ORION_NEO4J_PASSWORD", os.getenv("NEO4J_PASSWORD", "")).strip(),
            graph_max_nodes=_env_int("ORION_HGFC_GRAPH_MAX_NODES", 4096),
            novelty_decay_half_life_days=_env_float("ORION_HGFC_DECAY_HALF_LIFE_DAYS", 30.0),
            force_sparse_on_collision=_env_bool("ORION_HGFC_FORCE_SPARSE", "true"),
            swarm_ttl_seconds=_env_int("ORION_HGFC_SWARM_TTL", 3600),
            prefer_over_adsm=_env_bool("ORION_HGFC_PREFER_OVER_ADSM", "true"),
            otel_spans=_env_bool("ORION_HGFC_OTEL", "true"),
            telemetry_enabled=_env_bool("ORION_HGFC_TELEMETRY", "true"),
            use_sentence_transformers=_env_bool("ORION_HGFC_USE_TRANSFORMERS", "true"),
            embedding_dim=_env_int("ORION_HGFC_EMBEDDING_DIM", 384),
            use_faiss_collision_index=_env_bool("ORION_HGFC_FAISS_COLLISION", "true"),
            max_retries=_env_int("ORION_HGFC_MAX_RETRIES", 3),
            retry_backoff_ms=_env_int("ORION_HGFC_RETRY_BACKOFF_MS", 120),
            rerank_vector_weight=_env_float("ORION_HGFC_RERANK_VECTOR_W", 0.55),
            rerank_graph_weight=_env_float("ORION_HGFC_RERANK_GRAPH_W", 0.45),
            enable_interdisciplinary_bridges=_env_bool("ORION_HGFC_INTERDISCIPLINARY", "true"),
            governance_tier_monitor_threshold=_env_float("ORION_HGFC_MONITOR_THRESHOLD", 0.55),
        )


def get_hgfc_config() -> HGFCConfig:
    return HGFCConfig.from_env()
