"""Targets from ORION Final Universal Core-Stabilization prompt."""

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


@dataclass(frozen=True)
class StabilizationConfig:
    enabled: bool
    ontology_lock_confidence_target: float
    ontology_drift_max: float
    embedding_contamination_max: float
    routing_purity_target: float
    benchmark_contamination_max: float
    benchmark_lineage_confidence_target: float
    forecast_contamination_max: float
    rl_contamination_max: float
    literature_purity_target: float
    venue_quality_target: float
    modality_purity_target: float
    human_domain_purity_target: float
    physics_domain_purity_target: float
    pre_generation_purity_target: float
    semantic_alignment_target: float
    coherence_target: float
    uncertainty_max: float
    novelty_realism_target: float
    validator_override_target: float
    trust_gate_accuracy_target: float
    halt_on_critical: bool

    @classmethod
    def from_env(cls) -> "StabilizationConfig":
        return cls(
            enabled=_env_bool("ORION_UNIVERSAL_CORE_STABILIZATION", "true"),
            ontology_lock_confidence_target=_env_float("ORION_ONTOLOGY_LOCK_CONFIDENCE_TARGET", 0.98),
            ontology_drift_max=_env_float("ORION_ONTOLOGY_DRIFT_PROBABILITY_MAX", 0.01),
            embedding_contamination_max=_env_float("ORION_EMBEDDING_CONTAMINATION_MAX", 0.01),
            routing_purity_target=_env_float("ORION_ROUTING_PURITY_SCORE_TARGET", 0.95),
            benchmark_contamination_max=_env_float("ORION_BENCHMARK_CONTAMINATION_PROBABILITY_MAX", 0.01),
            benchmark_lineage_confidence_target=_env_float("ORION_BENCHMARK_LINEAGE_CONFIDENCE_TARGET", 0.98),
            forecast_contamination_max=_env_float("ORION_FORECAST_CONTAMINATION_MAX", 0.01),
            rl_contamination_max=_env_float("ORION_RL_CONTAMINATION_MAX", 0.01),
            literature_purity_target=_env_float("ORION_LITERATURE_PURITY_TARGET", 0.95),
            venue_quality_target=_env_float("ORION_VENUE_QUALITY_TARGET", 0.90),
            modality_purity_target=_env_float("ORION_MODALITY_PURITY_TARGET", 0.95),
            human_domain_purity_target=_env_float("ORION_HUMAN_DOMAIN_PURITY_TARGET", 0.95),
            physics_domain_purity_target=_env_float("ORION_PHYSICS_DOMAIN_PURITY_TARGET", 0.95),
            pre_generation_purity_target=_env_float("ORION_PRE_GENERATION_PURITY_TARGET", 0.95),
            semantic_alignment_target=_env_float("ORION_SEMANTIC_ALIGNMENT_SCORE_TARGET", 0.92),
            coherence_target=_env_float("ORION_CONTEXT_COHERENCE_SCORE_TARGET", 0.92),
            uncertainty_max=_env_float("ORION_UNCERTAINTY_CAP", 0.08),
            novelty_realism_target=_env_float("ORION_NOVELTY_REALISM_TARGET", 0.90),
            validator_override_target=_env_float("ORION_VALIDATOR_OVERRIDE_SUCCESS_TARGET", 0.95),
            trust_gate_accuracy_target=_env_float("ORION_TRUST_GATE_ACCURACY_TARGET", 0.95),
            halt_on_critical=_env_bool("ORION_STABILIZATION_HALT_ON_CRITICAL", "true"),
        )


def stabilization_enabled() -> bool:
    if os.getenv("ORION_UNIVERSAL_CORE_STABILIZATION", "").strip().lower() in {
        "0",
        "false",
        "no",
        "off",
    }:
        return False
    cfg = StabilizationConfig.from_env()
    if not cfg.enabled:
        return False
    try:
        from orion_saas_governance.config import saas_governance_enabled

        return saas_governance_enabled() or cfg.enabled
    except ImportError:
        return cfg.enabled
