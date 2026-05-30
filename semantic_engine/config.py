"""Configuration for quantum-inspired probabilistic semantic reasoning (QIPSR).

This module configures *probabilistic semantic modeling* only — not physical
quantum cognition, quantum consciousness, or qubit-based AGI.
"""

from __future__ import annotations

import os
from dataclasses import dataclass


def _env_bool(key: str, default: str = "true") -> bool:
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
class QIPSRConfig:
    """Runtime configuration for the semantic engine."""

    max_hypotheses: int = _env_int("ORION_QIPSR_MAX_HYPOTHESES", 8)
    fast_max_hypotheses: int = _env_int("ORION_QIPSR_FAST_MAX_HYPOTHESES", 4)
    max_branch_factor: int = _env_int("ORION_QIPSR_MAX_BRANCH_FACTOR", 3)
    min_probability: float = _env_float("ORION_QIPSR_MIN_PROBABILITY", 0.02)
    power_mode: bool = _env_bool("ORION_QIPSR_POWER_MODE", "true")
    power_max_hypotheses: int = _env_int("ORION_QIPSR_POWER_MAX_HYPOTHESES", 5)
    power_max_context_chars: int = _env_int("ORION_QIPSR_POWER_MAX_CONTEXT_CHARS", 1200)
    power_max_topic_chars: int = _env_int("ORION_QIPSR_POWER_MAX_TOPIC_CHARS", 800)
    preload_embeddings: bool = _env_bool("ORION_QIPSR_PRELOAD_EMBEDDINGS", "true")
    quantum_gemini_enhance: bool = _env_bool("ORION_QIPSR_QUANTUM_GEMINI_ENHANCE", "false")
    quantum_gemini_max_tokens: int = _env_int("ORION_QIPSR_QUANTUM_GEMINI_MAX_TOKENS", 160)
    fast_mode: bool = _env_bool("ORION_QIPSR_FAST_MODE", "true")
    ultra_fast: bool = _env_bool("ORION_QIPSR_ULTRA_FAST", "false")
    hash_embeddings_only: bool = _env_bool("ORION_QIPSR_HASH_EMBEDDINGS", "false")
    skip_quantum_llm_agent: bool = _env_bool("ORION_QIPSR_SKIP_QUANTUM_LLM_AGENT", "false")
    quantum_no_process_pool: bool = _env_bool("ORION_QIPSR_NO_PROCESS_POOL", "true")
    vnext_context_chars: int = _env_int("ORION_QIPSR_VNEXT_CONTEXT_CHARS", 512)
    skip_umap: bool = _env_bool("ORION_QIPSR_SKIP_UMAP", "true")
    enable_embedding_cache: bool = _env_bool("ORION_QIPSR_EMBED_CACHE", "true")
    enable_metrics_cache: bool = _env_bool("ORION_QIPSR_METRICS_CACHE", "true")
    metrics_cache_ttl_seconds: float = _env_float("ORION_QIPSR_METRICS_CACHE_TTL", 300.0)
    fast_max_context_chars: int = _env_int("ORION_QIPSR_FAST_MAX_CONTEXT_CHARS", 2500)
    fast_max_topic_chars: int = _env_int("ORION_QIPSR_FAST_MAX_TOPIC_CHARS", 1200)
    embed_batch_size: int = _env_int("ORION_QIPSR_EMBED_BATCH_SIZE", 32)
    # Fast / ultra path (legacy MiniLM bi-encoder)
    embedding_model: str = os.getenv(
        "ORION_QIPSR_EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"
    )
    # Power QIPSR + domain semantic rerank — dense retrieval transformer (NOT MLM)
    power_embedding_model: str = os.getenv(
        "ORION_QIPSR_POWER_EMBEDDING_MODEL",
        os.getenv("ORION_EMBEDDING_MODEL", "intfloat/e5-large-v2"),
    )
    embedding_dim: int = _env_int("ORION_QIPSR_EMBEDDING_DIM", 1024)
    use_pennylane: bool = _env_bool("ORION_QIPSR_USE_PENNYLANE", "true")
    use_gpu: bool = _env_bool("ORION_QIPSR_USE_GPU", "false")
    seed: int = _env_int("ORION_QIPSR_SEED", 42)
    topology_neighbors: int = _env_int("ORION_QIPSR_TOPOLOGY_NEIGHBORS", 12)
    retrieval_top_k: int = _env_int("ORION_QIPSR_RETRIEVAL_TOP_K", 20)
    prune_after_convergence: bool = _env_bool("ORION_QIPSR_PRUNE_AFTER_CONVERGENCE", "true")
    enable_opentelemetry: bool = _env_bool("ORION_QIPSR_OTEL", "false")
    faiss_index_path: str = os.getenv("ORION_QIPSR_FAISS_PATH", "").strip()
    service_name: str = os.getenv("ORION_QIPSR_SERVICE_NAME", "orion-qipsr")


def get_config() -> QIPSRConfig:
    return QIPSRConfig()
