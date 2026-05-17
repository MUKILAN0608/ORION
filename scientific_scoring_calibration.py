"""
ORION — scientifically calibrated plan/proposal scoring (ontology-aware).

Priority: ontology consistency > benchmark realism > deployment > coherence > validity > novelty.
Avoids pessimistic collapse from governance blocks and underweights keyword-only novelty.
"""

from __future__ import annotations

import os
import re
from typing import Any, Dict, Optional

from agents.evaluation_agent import _score_breakdown


def _blob(plan_text: str, ontology_lock: Optional[Dict[str, Any]]) -> str:
    lock = ontology_lock or {}
    card = lock.get("benchmark_card") or {}
    route = lock.get("benchmark_routing") or {}
    native = lock.get("mission_native") or {}
    parts = [
        plan_text or "",
        str(lock.get("registry_key", "")),
        str(native.get("mission_native_ontology", "")),
        " ".join(card.get("native_metrics") or []),
        " ".join(route.get("datasets") or []),
        " ".join(card.get("mandatory_baselines") or [])[:4],
    ]
    return "\n".join(parts).lower()


def _ontology_consistency_score(plan_text: str, ontology_lock: Optional[Dict[str, Any]]) -> float:
    if not ontology_lock:
        return 0.45
    blob = _blob(plan_text, ontology_lock)
    reg = str(ontology_lock.get("registry_key", "")).lower()
    score = 0.35
    if reg and reg.replace("_", " ") in blob:
        score += 0.25
    metrics = [str(m).lower() for m in (ontology_lock.get("allowed_metrics") or [])]
    if any(m in blob for m in metrics if len(m) > 2):
        score += 0.2
    datasets = [str(d).lower() for d in (ontology_lock.get("allowed_datasets") or [])]
    if any(d in blob for d in datasets if len(d) > 2):
        score += 0.15
    return min(1.0, score)


def _deployment_realism_score(plan_text: str) -> float:
    tl = (plan_text or "").lower()
    hits = sum(
        1
        for k in (
            "latency",
            "throughput",
            "memory",
            "edge",
            "deployment",
            "real-time",
            "p50",
            "p99",
            "robustness",
            "ood",
            "failure mode",
        )
        if k in tl
    )
    return min(1.0, 0.25 + hits * 0.12)


def _operational_robustness_score(plan_text: str) -> float:
    tl = (plan_text or "").lower()
    hits = sum(
        1
        for k in ("ablation", "stress test", "sensitivity", "drift", "calibration", "monitoring", "fallback")
        if k in tl
    )
    return min(1.0, 0.2 + hits * 0.14)


def _benchmark_realism_score(plan_text: str, ontology_lock: Optional[Dict[str, Any]]) -> float:
    tl = (plan_text or "").lower()
    score = 0.3
    if re.search(r"\bbaseline\b|\bablation\b|\bbenchmark\b|\bevaluation protocol\b", tl):
        score += 0.25
    if ontology_lock:
        forbidden = [str(f).lower() for f in (ontology_lock.get("forbidden_cross_domain") or [])]
        leak = sum(1 for f in forbidden if len(f) > 4 and f in tl)
        score = max(0.15, score - leak * 0.12)
    return min(1.0, score)


def _semantic_coherence_score(
    plan_text: str,
    semantic_collapse: Optional[Dict[str, Any]],
) -> float:
    if not semantic_collapse:
        return 0.5
    coh = semantic_collapse.get("semantic_coherence") or {}
    if isinstance(coh, dict) and coh.get("coherence_score") is not None:
        return float(coh["coherence_score"])
    return float(semantic_collapse.get("collapse_confidence") or 0.5)


def evaluate_calibrated_plan(
    plan_text: str,
    *,
    ontology_lock: Optional[Dict[str, Any]] = None,
    semantic_collapse: Optional[Dict[str, Any]] = None,
    preventive_gate: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Calibrated rubric — rewards ontology-native operational plans; does not over-penalize
    conservative novelty or advisory governance flags.
    """
    text = (plan_text or "").strip()
    if not text or text.startswith("[PLAN SYNTHESIS BLOCKED"):
        base = _score_breakdown(text) if text else {
            "total_score": 0.0,
            "structure_score": 0.0,
            "scientific_rigor_score": 0.0,
            "novelty_score": 0.0,
            "feasibility_score": 0.0,
            "reproducibility_score": 0.0,
        }
        base["calibration_mode"] = "blocked_or_empty"
        return base

    base = _score_breakdown(text)
    ont = _ontology_consistency_score(text, ontology_lock)
    bench = _benchmark_realism_score(text, ontology_lock)
    deploy = _deployment_realism_score(text)
    ops = _operational_robustness_score(text)
    coherence = _semantic_coherence_score(text, semantic_collapse)

    # Calibrated composite (user priority order)
    calibrated_total = (
        0.22 * ont
        + 0.18 * bench
        + 0.16 * deploy
        + 0.14 * coherence
        + 0.12 * ops
        + 0.10 * float(base.get("scientific_rigor_score", 0))
        + 0.08 * float(base.get("feasibility_score", 0))
    )

    # Boost when mission-native lock is strong
    native_conf = float((ontology_lock or {}).get("mission_native", {}).get("mission_native_confidence", 0) or 0)
    if native_conf >= 0.55:
        calibrated_total = min(0.92, calibrated_total + 0.06)

    auth = float((semantic_collapse or {}).get("synthesis_authority") or 0)
    if auth >= 0.4:
        calibrated_total = min(0.92, calibrated_total + 0.04)

    # Do not over-penalize advisory-only governance (critical blocks already halt upstream)
    crit = list((preventive_gate or {}).get("critical_failures") or [])
    adv = list((preventive_gate or {}).get("advisory_failures") or [])
    governance_penalty = 0.0
    if crit:
        governance_penalty = 0.15
    elif adv:
        governance_penalty = 0.04

    calibrated_total = max(0.0, min(0.92, calibrated_total - governance_penalty))

    # Floor for substantive ontology-aligned plans
    if len(text) >= 800 and ont >= 0.55 and bench >= 0.4:
        calibrated_total = max(calibrated_total, float(os.getenv("ORION_CALIBRATED_SCORE_FLOOR", "0.52")))

    return {
        **base,
        "total_score": round(calibrated_total, 4),
        "ontology_consistency_score": round(ont, 4),
        "benchmark_realism_score": round(bench, 4),
        "deployment_realism_score": round(deploy, 4),
        "operational_robustness_score": round(ops, 4),
        "semantic_coherence_score": round(coherence, 4),
        "calibration_mode": "ontology_native_v1",
        "governance_penalty_applied": round(governance_penalty, 4),
        "notes": (
            "Calibrated scoring prioritizes ontology consistency, benchmark realism, deployment, "
            "and operational robustness over keyword novelty or advisory governance noise."
        ),
    }
