"""ORION Advanced Expansion Layer configuration."""

from __future__ import annotations

import os
from dataclasses import dataclass


def _env_bool(key: str, default: str = "true") -> bool:
    return os.getenv(key, default).strip().lower() in {"1", "true", "yes", "on"}


def _env_float(key: str, default: float) -> float:
    try:
        return float(os.getenv(key, str(default)))
    except ValueError:
        return default


def _env_int(key: str, default: int) -> int:
    try:
        return int(os.getenv(key, str(default)))
    except ValueError:
        return default


@dataclass(frozen=True)
class ExpansionConfig:
    enabled: bool
    auto_on_vnext: bool
    # Component 1 — orchestration
    orchestration_rl_enabled: bool
    orchestration_learning_rate: float
    branch_prune_threshold: float
    # Component 2 — multimodal
    multimodal_enabled: bool
    multimodal_max_pages: int
    # Component 3 — observability
    telemetry_enabled: bool
    otel_export: bool
    workflow_replay_enabled: bool
    # Component 4 — deployment (metadata only in-process)
    k8s_manifests_path: str
    # Component 5 — domain swarms
    domain_swarms_enabled: bool
    # Component 6 — analytics
    analytics_enabled: bool
    analytics_backend: str  # local | dask | spark
    # Component 7 — graph native
    graph_native_enabled: bool
    graphrag_limit: int

    @classmethod
    def from_env(cls) -> "ExpansionConfig":
        return cls(
            enabled=_env_bool("ORION_EXPANSION_ENABLED", "true"),
            auto_on_vnext=_env_bool("ORION_EXPANSION_AUTO_ON_VNEXT", "true"),
            orchestration_rl_enabled=_env_bool("ORION_EXPANSION_ORCHESTRATION_RL", "true"),
            orchestration_learning_rate=_env_float("ORION_EXPANSION_RL_LR", 0.05),
            branch_prune_threshold=_env_float("ORION_EXPANSION_BRANCH_PRUNE", 0.35),
            multimodal_enabled=_env_bool("ORION_EXPANSION_MULTIMODAL", "true"),
            multimodal_max_pages=_env_int("ORION_EXPANSION_MULTIMODAL_MAX_PAGES", 24),
            telemetry_enabled=_env_bool("ORION_EXPANSION_TELEMETRY", "true"),
            otel_export=_env_bool("ORION_EXPANSION_OTEL", "true"),
            workflow_replay_enabled=_env_bool("ORION_EXPANSION_WORKFLOW_REPLAY", "true"),
            k8s_manifests_path=os.getenv(
                "ORION_EXPANSION_K8S_PATH", "deploy/kubernetes"
            ),
            domain_swarms_enabled=_env_bool("ORION_EXPANSION_DOMAIN_SWARMS", "true"),
            analytics_enabled=_env_bool("ORION_EXPANSION_ANALYTICS", "true"),
            analytics_backend=os.getenv("ORION_EXPANSION_ANALYTICS_BACKEND", "local"),
            graph_native_enabled=_env_bool("ORION_EXPANSION_GRAPH_NATIVE", "true"),
            graphrag_limit=_env_int("ORION_EXPANSION_GRAPHRAG_LIMIT", 50),
        )


def expansion_enabled() -> bool:
    return ExpansionConfig.from_env().enabled
