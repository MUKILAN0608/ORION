"""Configuration for ORION Advanced Distributed Semantic Memory (ADSM)."""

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
class SemanticMemoryConfig:
    """Production-oriented ADSM configuration; backends activate when env + deps allow."""

    enabled: bool
    schema_version: str
    max_retries: int
    retry_backoff_ms: int
    otel_spans: bool
    redis_url: str
    neo4j_uri: str
    neo4j_user: str
    neo4j_password: str
    chroma_path: str
    faiss_index_path: str
    token_budget_default: int
    max_episodes_per_workflow: int
    graph_max_nodes: int
    use_pinecone_episodes: bool
    use_redis_shared: bool
    use_neo4j_temporal: bool
    use_chroma_layer: bool
    use_faiss_local: bool
    telemetry_enabled: bool
    sync_subscribe: bool

    @classmethod
    def from_env(cls) -> "SemanticMemoryConfig":
        return cls(
            enabled=_env_bool("ORION_SEMANTIC_MEMORY_ENABLED", "false"),
            schema_version=os.getenv("ORION_SEMMEM_SCHEMA_VERSION", "1").strip() or "1",
            max_retries=max(1, min(8, _env_int("ORION_SEMMEM_MAX_RETRIES", 3))),
            retry_backoff_ms=max(10, _env_int("ORION_SEMMEM_RETRY_BACKOFF_MS", 60)),
            otel_spans=_env_bool("ORION_SEMMEM_OTEL", "true"),
            redis_url=os.getenv("ORION_REDIS_URL", os.getenv("REDIS_URL", "")).strip(),
            neo4j_uri=os.getenv("ORION_NEO4J_URI", os.getenv("NEO4J_URI", "bolt://localhost:7687")).strip(),
            neo4j_user=os.getenv("ORION_NEO4J_USER", os.getenv("NEO4J_USER", "neo4j")).strip(),
            neo4j_password=os.getenv("ORION_NEO4J_PASSWORD", os.getenv("NEO4J_PASSWORD", "")).strip(),
            chroma_path=os.getenv("ORION_SEMMEM_CHROMA_PATH", ".orion_chroma").strip(),
            faiss_index_path=os.getenv("ORION_SEMMEM_FAISS_PATH", ".orion_semmem_faiss.npz").strip(),
            token_budget_default=_env_int("ORION_SEMMEM_TOKEN_BUDGET", 512),
            max_episodes_per_workflow=_env_int("ORION_SEMMEM_MAX_EPISODES_WF", 64),
            graph_max_nodes=_env_int("ORION_SEMMEM_GRAPH_MAX_NODES", 256),
            use_pinecone_episodes=_env_bool("ORION_SEMMEM_PINECONE", "true"),
            use_redis_shared=_env_bool("ORION_SEMMEM_REDIS", "true"),
            use_neo4j_temporal=_env_bool("ORION_SEMMEM_NEO4J", "false"),
            use_chroma_layer=_env_bool("ORION_SEMMEM_CHROMA", "false"),
            use_faiss_local=_env_bool("ORION_SEMMEM_FAISS", "true"),
            telemetry_enabled=_env_bool("ORION_SEMMEM_TELEMETRY", "true"),
            sync_subscribe=_env_bool("ORION_SEMMEM_KAFKA_SYNC", "false"),
        )


def get_semantic_memory_config() -> SemanticMemoryConfig:
    return SemanticMemoryConfig.from_env()
