"""
ORION — hard governance enforcement (validator authority over generators).

When ORION_HARD_GOVERNANCE is enabled (default), critical governor failures halt
synthesis, strip incompatible modules, and block narrative generation until the
plan passes ontology-locked checks or is repaired.
"""

from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional, Tuple

from orion_strict_mode import task_invokes_canonical_forecast_math

CRITICAL_FAILURE_CODES = frozenset(
    {
        "generator_validator_mismatch_rl_or_control",
        "rl_formalism_without_rl_gate",
        "control_formalism_without_control_gate",
        "forecast_template_without_forecasting_mission",
        "forecast_math_vocabulary_without_forecasting_mission",
        "forecast_vocabulary_on_non_forecast_mission",
        "ontology_alignment_flags_present",
        "ontology_alignment_flags",
        "retrieval_metrics_on_non_retrieval_mission",
        "nlp_retrieval_baselines_on_vision_mission",
        "insufficient_ranked_literature",
    }
)


def hard_governance_enabled() -> bool:
    return os.getenv("ORION_HARD_GOVERNANCE", "true").strip().lower() in {"1", "true", "yes", "on"}


def vstrict_enabled() -> bool:
    """Pre-synthesis preventive gate (disabled by default — use post-plan trust gate only)."""
    return os.getenv("ORION_VSTRICT_MODE", "false").strip().lower() in {"1", "true", "yes", "on"}


def preventive_gate_enabled() -> bool:
    try:
        from vstrict_lite import preventive_mode_enabled

        if preventive_mode_enabled():
            return True
    except ImportError:
        pass
    return os.getenv("ORION_ENABLE_PREVENTIVE_GATE", "false").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def run_preventive_gate(
    *,
    topic: str,
    ranked_refs: Optional[List[Any]] = None,
    rl_gate: Optional[Dict[str, Any]] = None,
    control_gate: Optional[Dict[str, Any]] = None,
    mission_ontology: Optional[Dict[str, Any]] = None,
    constraints: str = "",
    goals: str = "",
) -> Dict[str, Any]:
    """
    Optional early gate before specialist synthesis. Disabled unless ORION_ENABLE_PREVENTIVE_GATE=true.
    """
    if not preventive_gate_enabled():
        return {
            "all_passed": True,
            "checks": {"preventive_gate": False},
            "failures": [],
            "phase": "disabled",
        }
    from agents.scientific_intelligence import build_ontology_alignment_summary
    from literature_governance import validate_literature_governance

    topic_s = (topic or "").strip()
    ranked = list(ranked_refs or [])
    min_refs = int(os.getenv("ORION_GATE_MIN_REFS", "12"))
    failures: List[str] = []
    checks: Dict[str, bool] = {}

    checks["literature_floor"] = len(ranked) >= min_refs
    if not checks["literature_floor"]:
        failures.append("insufficient_ranked_literature")

    lit_ok, lit_issues = validate_literature_governance(ranked)
    checks["literature_credibility"] = lit_ok
    if not lit_ok:
        failures.extend(x for x in lit_issues[:4] if x not in failures)

    ontology_blob = build_ontology_alignment_summary(topic_s, ranked, "")
    checks["ontology_consistency"] = "FLAG:" not in ontology_blob
    if not checks["ontology_consistency"]:
        failures.append("ontology_alignment_flags_present")

    rg = rl_gate or {}
    if rg.get("rl_evidence") and not rg.get("literature_justified", True):
        checks["rl_literature_justified"] = False
        failures.append("rl_not_literature_justified")
    else:
        checks["rl_literature_justified"] = True

    mission_blob = f"{topic_s}\n{constraints}\n{goals}"
    fc = task_invokes_canonical_forecast_math(mission_blob)
    ont = mission_ontology or mission_ontology_profile(topic_s)
    checks["forecasting_eligibility_consistent"] = fc == bool(ont.get("forecasting_mission"))
    if not checks["forecasting_eligibility_consistent"]:
        failures.append("forecasting_mission_ontology_mismatch")

    checks["mission_integrity"] = len(topic_s) >= 6
    if not checks["mission_integrity"]:
        failures.append("mission_integrity")

    return {
        "all_passed": len(failures) == 0,
        "checks": checks,
        "failures": failures,
        "phase": "preventive",
        "forecasting_mission": fc,
        "ontology_summary_excerpt": ontology_blob[:1200],
    }


def pipeline_blocked(gate: Optional[Dict[str, Any]]) -> bool:
    """Block downstream synthesis only on critical failures (precision mode)."""
    if not gate:
        return False
    try:
        from vstrict_lite import classify_gate_failures, precision_governance_mode

        crit = list(gate.get("critical_failures") or [])
        if not crit:
            crit, _ = classify_gate_failures(gate.get("failures"))
        if precision_governance_mode():
            return len(crit) > 0
        if not gate.get("all_passed", True):
            return True
    except ImportError:
        if preventive_gate_enabled() and not gate.get("all_passed", True):
            return True
    return governor_should_halt(gate)


def ontology_lock_prompt_block(
    ontology: Optional[Dict[str, Any]],
    *,
    rl_gate: Optional[Dict[str, Any]] = None,
    control_gate: Optional[Dict[str, Any]] = None,
) -> str:
    """Immutable mission ontology for agent context (lightweight; no pipeline halt)."""
    if not vstrict_enabled():
        ont = ontology or {}
        excerpt = str(ont.get("topic_excerpt", "") or "")[:400]
        if not excerpt:
            return ""
        return f"[ORION mission ontology]\n{excerpt}\n\n"
    ont = ontology or {}
    rg = rl_gate or {}
    cg = control_gate or {}
    lines = [
        "[ORION vSTRICT — ONTOLOGY LOCK (IMMUTABLE)]",
        f"Mission anchor: {ont.get('topic_excerpt', '')[:400]}",
        f"Forecasting mission: {bool(ont.get('forecasting_mission'))}",
        f"RL allowed: {bool(rg.get('rl_required'))}",
        f"Control formalism allowed: {bool(cg.get('control_required'))}",
    ]
    return "\n".join(lines) + "\n\n"


def mission_ontology_profile(topic: str, routed_agents: Optional[List[str]] = None) -> Dict[str, Any]:
    """Immutable mission ontology snapshot after routing — used to suppress cross-domain leakage."""
    tl = (topic or "").lower()
    agents = routed_agents or []
    agent_blob = " ".join(agents).lower()
    forecasting = task_invokes_canonical_forecast_math(topic or "")
    computer_vision = any(
        k in tl or k in agent_blob
        for k in (
            "computer vision",
            "computer_vision",
            "cv ",
            " image",
            "segmentation",
            "object detection",
            "fatigue",
            "webcam",
            "driver monitoring",
            "eye tracking",
            "multimodal",
        )
    )
    nlp = any(k in tl or k in agent_blob for k in ("nlp", "natural_language", "language model", "rag", "retrieval"))
    retrieval = any(k in tl for k in ("retrieval", "rag", "ranking", "mrr", "ndcg", "recall@", "bm25", "dpr"))
    classification = any(
        k in tl for k in ("classification", "detection", "intrusion", "ids", "cyber", "malware", "f1-score", "f1 ")
    )
    edge = any(k in tl for k in ("edge", "embedded", "real-time", "latency", "on-device", "webcam"))
    biometrics = any(
        k in tl
        for k in (
            "face recognition",
            "facial recognition",
            "biometric",
            "attendance",
            "anti-spoof",
            "liveness",
            "face verification",
        )
    )
    return {
        "topic_excerpt": (topic or "")[:500],
        "forecasting_mission": forecasting,
        "computer_vision": computer_vision,
        "nlp": nlp,
        "retrieval_mission": retrieval,
        "classification_mission": classification,
        "edge_deployment": edge,
        "biometrics_mission": biometrics,
        "routed_agents": list(agents)[:12],
        "forbid_rl_by_default": not any(
            k in tl
            for k in (
                "reinforcement learning",
                "policy gradient",
                "proximal policy",
                "ppo",
                "markov decision",
                "sequential decision",
            )
        ),
        "forbid_forecast_templates": not forecasting,
        "forbid_retrieval_baselines": computer_vision and not retrieval,
    }


def critical_failures(failures: Optional[List[str]]) -> List[str]:
    out: List[str] = []
    for f in failures or []:
        code = str(f).strip()
        if not code:
            continue
        if code in CRITICAL_FAILURE_CODES:
            out.append(code)
            continue
        if any(code.startswith(p) for p in ("forecast_", "rl_", "control_", "ontology_", "generator_validator")):
            out.append(code)
    return out


def governor_should_halt(trust_gate: Optional[Dict[str, Any]]) -> bool:
    """Halt synthesis only on critical ontology corruption (precision mode default)."""
    if not trust_gate:
        return False
    try:
        from vstrict_lite import classify_gate_failures, precision_governance_mode

        if precision_governance_mode():
            crit, _ = classify_gate_failures(trust_gate.get("failures"))
            if not crit:
                return False
            fails = crit
        else:
            fails = critical_failures(trust_gate.get("failures"))
    except ImportError:
        fails = critical_failures(trust_gate.get("failures"))
    if not fails:
        return False
    try:
        from vstrict_lite import vstrict_lite_enabled

        default_halt = "false" if __import__("vstrict_lite").precision_governance_mode() else (
            "true" if vstrict_lite_enabled() else "false"
        )
    except ImportError:
        default_halt = "false"
    return os.getenv("ORION_HALT_ON_TRUST_GATE_FAILURE", default_halt).strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def constrained_replan_prefix(
    topic: str,
    trust_gate: Optional[Dict[str, Any]],
    ontology: Optional[Dict[str, Any]] = None,
) -> str:
    ont = ontology or mission_ontology_profile(topic)
    fails = critical_failures((trust_gate or {}).get("failures"))
    lines = [
        "[ORION HARD GOVERNANCE — constrained replan]",
        f"Mission ontology (locked): {ont.get('topic_excerpt', topic)[:400]}",
        "Rollback incompatible modules. Regenerate using ONLY benchmark-native methods for this ontology.",
    ]
    if ont.get("forbid_rl_by_default"):
        lines.append("- RL/PPO/policy-gradient/MDP formalism is FORBIDDEN unless rl_gate.rl_required with literature support.")
    if ont.get("forbid_forecast_templates"):
        lines.append("- Forecast superiority / PSH / Diebold-Mariano / horizon-wise framing is FORBIDDEN.")
    if ont.get("forbid_retrieval_baselines"):
        lines.append("- NLP retrieval baselines (BM25, DPR, rerankers, MRR/NDCG) are FORBIDDEN on this vision/edge mission.")
    if fails:
        lines.append(f"- Correct these governor failures: {', '.join(fails)}")
    lines.append("- Use clear scientific naming; no decorative branded modules.")
    lines.append("- Include hardware target, latency budget (p50/p99), memory ceiling, and throughput for deployment claims.")
    return "\n".join(lines) + "\n\n"


def enforce_governance_on_text(
    text: str,
    *,
    topic: str,
    rl_required: bool = False,
    control_required: bool = False,
    ontology: Optional[Dict[str, Any]] = None,
) -> Tuple[str, Dict[str, Any]]:
    """Full hard enforcement pipeline on arbitrary synthesis text (plan, report excerpt)."""
    from validator_authority import (
        deployment_realism_block,
        enforce_cross_domain_suppression,
        enforce_forecast_suppression,
        enforce_validator_over_generator,
    )

    ont = ontology or mission_ontology_profile(topic)
    blob = text or ""
    blob, cross_report = enforce_cross_domain_suppression(blob, ontology=ont, topic=topic)
    blob, forecast_report = enforce_forecast_suppression(
        blob, forecasting_mission=bool(ont.get("forecasting_mission")),
    )
    blob, val_report = enforce_validator_over_generator(
        blob,
        rl_required=rl_required,
        control_required=control_required,
        topic=topic,
    )
    blob = deployment_realism_block(blob)
    report = {
        "cross_domain": cross_report,
        "forecast": forecast_report,
        "validator": val_report,
        "lines_removed_total": (
            int(cross_report.get("lines_removed", 0) or 0)
            + int(forecast_report.get("lines_removed", 0) or 0)
            + int(val_report.get("lines_removed", 0) or 0)
        ),
    }
    return blob, report


def halt_report_markdown(
    topic: str,
    *,
    ranked_count: int,
    trust_gate: Optional[Dict[str, Any]],
    reason: str = "hard_governance",
) -> str:
    fails = critical_failures((trust_gate or {}).get("failures")) if trust_gate else []
    body = (
        "# ORION — synthesis halted (hard governance)\n\n"
        "Final narrative synthesis was blocked because validator authority detected "
        "critical ontology or governance violations that were not resolved after enforcement.\n\n"
        f"- **Topic:** {topic}\n"
        f"- **Ranked references:** {ranked_count}\n"
        f"- **Halt reason:** {reason}\n"
    )
    if fails:
        body += f"- **Critical failures:** {', '.join(fails)}\n"
    body += (
        "\n**Required actions:**\n"
        "1. Roll back incompatible RL/forecast/control/retrieval template modules.\n"
        "2. Reload mission ontology and benchmark cards.\n"
        "3. Re-run with constrained generation (ORION_HARD_GOVERNANCE enforces validator over generator).\n"
        "4. Increase literature retrieval (`ORION_GATE_MIN_REFS`, `ORION_VNEXT_LITERATURE_BUNDLE_K`) if references are insufficient.\n"
    )
    return body
