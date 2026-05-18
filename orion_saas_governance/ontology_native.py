"""Ontology-native reasoning core — mission integrity over embedding collapse."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from orion_saas_governance.config import SaaSGovernanceConfig


def ontology_native_reasoning_core(
    ontology_lock: Dict[str, Any],
    *,
    topic: str = "",
    plan: str = "",
    collapsed_ontology: str = "",
    qipsr_analysis: Optional[Dict[str, Any]] = None,
    cfg: Optional[SaaSGovernanceConfig] = None,
) -> Dict[str, Any]:
    """
    Enforce mission-native ontology — no general_ml / generic_ai collapse.
    Validator-first: only ontology-consistent branches may proceed.
    """
    cfg = cfg or SaaSGovernanceConfig.from_env()
    try:
        from zero_flaw_governance import true_ontology_native_collapse_engine, zero_flaw_enabled

        if zero_flaw_enabled():
            core = true_ontology_native_collapse_engine(
                ontology_lock,
                topic=topic,
                plan=plan,
                collapsed_ontology=collapsed_ontology,
            )
        else:
            from strong_scoring_governance import high_precision_ontology_collapse

            core = high_precision_ontology_collapse(
                ontology_lock, topic=topic, plan=plan, collapsed_ontology=collapsed_ontology
            )
    except ImportError:
        core = {
            "registry_key": ontology_lock.get("registry_key", ""),
            "ontology_precision": 0.5,
        }

    reg = str(core.get("registry_key", ""))
    forbidden_broad = {"general_ml", "generic_ai", "general_ai", ""}
    drift = float(core.get("ontology_drift_probability", 0.5))
    precision = float(core.get("ontology_precision_score", core.get("ontology_precision", 0)))

    if reg in forbidden_broad:
        try:
            from precision_stabilization import infer_mission_native_ontology

            native = infer_mission_native_ontology(
                topic, ontology_lock.get("mission_ontology") or {}, plan=plan
            )
            if native.get("registry_key") and native["registry_key"] not in forbidden_broad:
                reg = str(native["registry_key"])
                core["registry_key"] = reg
                core["collapsed_ontology"] = reg
                precision = max(precision, cfg.ontology_precision_target * 0.9)
                drift = min(drift, cfg.ontology_drift_max)
        except ImportError:
            pass

    if qipsr_analysis:
        unc = float(qipsr_analysis.get("uncertainty", 0.5) or 0.5)
        if unc > cfg.uncertainty_max:
            core["uncertainty_warning"] = True
            core["recommended_action"] = "tighten_ontology_trajectory"

    core["ontology_native_valid"] = reg not in forbidden_broad and precision >= cfg.ontology_precision_target * 0.85
    core["engine"] = "ontology_native_reasoning_core"
    return core
