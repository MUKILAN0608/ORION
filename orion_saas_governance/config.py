"""SaaS governance configuration."""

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
class SaaSGovernanceConfig:
    enabled: bool
    ontology_precision_target: float
    ontology_drift_max: float
    benchmark_contamination_max: float
    routing_purity_target: float
    semantic_alignment_target: float
    coherence_target: float
    uncertainty_max: float
    template_contamination_max: float
    synthesis_survivability_target: float
    halt_rate_max: float
    literature_purity_target: float
    require_deployment_realism: bool

    @classmethod
    def from_env(cls) -> "SaaSGovernanceConfig":
        return cls(
            enabled=_env_bool("ORION_SAAS_GOVERNANCE", "true"),
            ontology_precision_target=_env_float("ORION_ONTOLOGY_PRECISION_SCORE_TARGET", 0.95),
            ontology_drift_max=_env_float("ORION_ONTOLOGY_DRIFT_PROBABILITY_MAX", 0.02),
            benchmark_contamination_max=_env_float("ORION_BENCHMARK_CONTAMINATION_PROBABILITY_MAX", 0.01),
            routing_purity_target=_env_float("ORION_ROUTING_PURITY_SCORE_TARGET", 0.95),
            semantic_alignment_target=_env_float("ORION_SEMANTIC_ALIGNMENT_SCORE_TARGET", 0.90),
            coherence_target=_env_float("ORION_CONTEXT_COHERENCE_SCORE_TARGET", 0.90),
            uncertainty_max=_env_float("ORION_UNCERTAINTY_CAP", 0.10),
            template_contamination_max=_env_float("ORION_TEMPLATE_DETECTION_MAX", 0.01),
            synthesis_survivability_target=_env_float("ORION_SYNTHESIS_SURVIVABILITY_TARGET", 0.90),
            halt_rate_max=_env_float("ORION_SAAS_HALT_RATE_MAX", 0.05),
            literature_purity_target=_env_float("ORION_LITERATURE_PURITY_TARGET", 0.90),
            require_deployment_realism=_env_bool("ORION_SAAS_DEPLOYMENT_REALISM", "true"),
        )


def saas_governance_enabled() -> bool:
    if os.getenv("ORION_SAAS_GOVERNANCE", "").strip().lower() in {"0", "false", "no", "off"}:
        return False
    try:
        from zero_flaw_governance import zero_flaw_enabled

        return SaaSGovernanceConfig.from_env().enabled or zero_flaw_enabled()
    except ImportError:
        return SaaSGovernanceConfig.from_env().enabled
