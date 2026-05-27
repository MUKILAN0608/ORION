"""
ORION vULTIMATE — trust / execution gate (scientific governance + final synthesis gate).

Delegates core checklist to orion_governance.evaluate_ultimate_governance and merges
legacy check aliases for downstream consumers.

- ORION_HALT_ON_TRUST_GATE_FAILURE: halt on any failed check below.
- ORION_HALT_ON_ONTOLOGY_FAILURE: halt only when ontology symbolic FLAGS fire.
"""

from __future__ import annotations

import os
from typing import Any, Dict, Optional

from agents.scientific_intelligence import build_ontology_alignment_summary
from governance_enforcement import critical_failures, governor_should_halt, hard_governance_enabled
from orion_governance import evaluate_ultimate_governance


def evaluate_trust_execution_gate(state: Any, topic: str) -> Dict[str, Any]:
    """
    Return structured gate status. Intended for logging, warnings, and optional synthesis halt.
    """
    topic_s = (topic or "").strip()
    plan = str(getattr(state, "plan", "") or "")
    ranked = list(getattr(state, "ranked_references", None) or [])
    rl_gate = getattr(state, "rl_gate", None) or {}
    control_gate = getattr(state, "control_gate", None) or {}

    ontology_blob = build_ontology_alignment_summary(topic, ranked, plan)
    cluster_labels: list = []
    methodology_bundle = getattr(state, "methodology_bundle", None)
    try:
        from config.orion_x_validator_first import extract_cluster_labels

        cluster_labels = extract_cluster_labels(methodology_bundle)
    except ImportError:
        if isinstance(methodology_bundle, dict):
            cluster_labels = [
                str(c.get("label", ""))
                for c in (methodology_bundle.get("clusters") or [])
                if c.get("label")
            ]
    ultimate = evaluate_ultimate_governance(
        topic=topic_s,
        plan=plan,
        ranked_refs=ranked,
        rl_gate=rl_gate,
        control_gate=control_gate,
        ontology_blob=ontology_blob,
        gap_text=str(getattr(state, "gap_dossier", "") or getattr(state, "novelty", "") or ""),
        literature_intelligence=getattr(state, "literature_intelligence", None),
        ontology_lock=getattr(state, "ontology_lock", None),
        cluster_labels=cluster_labels,
        report_text=str(getattr(state, "final_report", "") or ""),
        phase_ledger=getattr(state, "phase_ledger", None),
        execution_lineage=getattr(state, "execution_lineage", None),
        governance_stage="report" if str(getattr(state, "final_report", "") or "").strip() else "plan",
    )

    checks = dict(ultimate.get("checks") or {})
    failures = list(ultimate.get("failures") or [])
    pre_generation_gate = getattr(state, "pre_generation_gate", None) or {}

    # Legacy aliases consumed by research_proposal_format and logging
    checks["mission_integrity"] = checks.get("mission_integrity_preserved", len(topic_s) >= 6)
    checks["literature_floor"] = checks.get(
        "benchmark_alignment_verified", len(ranked) >= int(os.getenv("ORION_GATE_MIN_REFS", "12"))
    )
    checks["ontology_consistency"] = checks.get("ontology_consistency_validated", "FLAG:" not in ontology_blob)
    checks["forecast_template_alignment"] = checks.get("no_forecasting_template_inheritance", True)
    checks["rl_expansion_alignment"] = checks.get("no_unnecessary_rl_expansion", True)
    checks["control_theory_alignment"] = checks.get("no_control_theory_contamination", True)
    checks["no_atmospheric_corpus_template_leak"] = checks.get("no_atmospheric_corpus_leak", True)
    checks["no_econometric_template_leak"] = checks.get("no_econometric_template_leak", True)
    checks["reproducibility_signals"] = checks.get("reproducibility_validation_passed", True)
    checks["novelty_not_inflated"] = checks.get("no_unsupported_novelty_inflation", True)

    if pre_generation_gate.get("allowed"):
        literature_only_failures = {
            "mean_literature_credibility_below_threshold",
            "insufficient_high_tier_venues",
            "too_many_low_credibility_papers",
        }
        failures = [f for f in failures if f not in literature_only_failures]
        checks["literature_credibility_validated"] = True
        checks["venue_quality_filtering_passed"] = True

    if not checks["mission_integrity"] and "mission_integrity" not in failures:
        failures.append("mission_topic_too_short_or_empty")
    if not checks["literature_floor"] and "insufficient_ranked_literature" not in failures:
        failures.append("insufficient_ranked_literature")
    if not checks["ontology_consistency"] and "ontology_alignment_flags_present" not in failures:
        failures.append("ontology_alignment_flags_present")
    if not checks["forecast_template_alignment"] and "forecast_template_without_forecasting_mission" not in failures:
        failures.append("forecast_math_vocabulary_without_forecasting_mission")
    if not checks["rl_expansion_alignment"] and "rl_formalism_without_rl_gate" not in failures:
        failures.append("rl_formalism_without_rl_gate")
    if not checks["control_theory_alignment"] and "control_formalism_without_control_gate" not in failures:
        failures.append("pomdp_style_formalism_without_control_gate")

    all_passed = not failures and all(bool(v) for k, v in checks.items() if k != "all_passed")
    checks["all_passed"] = all_passed
    return {
        "all_passed": all_passed,
        "checks": checks,
        "failures": failures,
        "forecasting_mission": ultimate.get("forecasting_mission", False),
        "ontology_summary_excerpt": ontology_blob[:1200],
        "ultimate_governance": ultimate,
    }


def trust_gate_halt_requested(gate: Optional[Dict[str, Any]]) -> bool:
    if not gate:
        return False
    if governor_should_halt(gate):
        return True
    try:
        from config.orion_x_validator_first import halt_on_trust_gate_failure_default

        if halt_on_trust_gate_failure_default():
            default_halt = "true"
        else:
            from vstrict_lite import precision_governance_mode, vstrict_lite_enabled

            default_halt = (
                "false"
                if precision_governance_mode()
                else ("true" if (hard_governance_enabled() or vstrict_lite_enabled()) else "false")
            )
    except ImportError:
        default_halt = "true" if hard_governance_enabled() else "false"
    env_halt = os.getenv("ORION_HALT_ON_TRUST_GATE_FAILURE", default_halt).strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }
    return env_halt and not gate.get("all_passed", False)


def ontology_halt_requested(gate: Optional[Dict[str, Any]]) -> bool:
    if not gate:
        return False
    if os.getenv("ORION_HALT_ON_ONTOLOGY_FAILURE", "false").strip().lower() not in {"1", "true", "yes", "on"}:
        return False
    return "ontology_alignment_flags_present" in (gate.get("failures") or [])


def synthesis_halt_requested(gate: Optional[Dict[str, Any]]) -> bool:
    """Halt final Gemini narrative only when explicit ORION_HALT_ON_* env flags are set."""
    return trust_gate_halt_requested(gate) or ontology_halt_requested(gate)


def trust_gate_constraint_prefix(gate: Optional[Dict[str, Any]]) -> str:
    """Non-blocking prefix injected into goal/report context when the gate failed but halt is off."""
    from orion_governance import governance_constraint_prefix

    return governance_constraint_prefix(gate)
