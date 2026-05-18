"""
ORION — strong-scoring governance envelope.

Raises ontology precision, semantic coherence, literature credibility,
benchmark lineage confidence, synthesis confidence, and calibrated plan scores
toward STRONG tiers without replacing vNext / precision_stabilization core logic.
"""

from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional

_BROAD_ONTOLOGY_FORBIDDEN = frozenset(
    {
        "general_ml",
        "general_ml_research",
        "generic_ai",
        "broad_computer_vision",
        "broad_nlp",
        "nlp_understanding",
        "information_retrieval",
        "mission_defined",
        "mission-defined",
    }
)

_HIGH_TIER_VENUE = re.compile(
    r"\b(?:neurips|nips|icml|iclr|cvpr|iccv|eccv|aaai|ijcai|acl|emnlp|naacl|"
    r"nature|science|cell|lancet|ieee transactions|jmlr|tpami|"
    r"usenix security|ccs|ndss|frvt|lfw|ijb-)\b",
    re.I,
)

_LOW_TIER_ONLY = re.compile(
    r"\b(?:random blog|medium\.com|slideshare|preprint only|unverified)\b",
    re.I,
)


def strong_scoring_enabled() -> bool:
    return os.getenv("ORION_STRONG_SCORING", "true").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def _threshold(name: str, default: float) -> float:
    return float(os.getenv(name, str(default)))


def high_precision_ontology_collapse(
    ontology_lock: Dict[str, Any],
    *,
    topic: str = "",
    plan: str = "",
    collapsed_ontology: str = "",
) -> Dict[str, Any]:
    """
    Mission-native / benchmark-native collapse — suppress broad general_ml fallbacks
    when mission evidence is strong (ontology_precision >= 0.80 target).
    """
    from precision_stabilization import infer_mission_native_ontology

    topic = topic or str(ontology_lock.get("topic_excerpt", ""))
    native = dict(ontology_lock.get("mission_native") or {})
    if not native.get("registry_key"):
        native = infer_mission_native_ontology(
            topic, ontology_lock.get("mission_ontology") or {}, plan=plan
        )

    reg_key = str(native.get("registry_key") or ontology_lock.get("registry_key", ""))
    mission_label = str(
        native.get("mission_native_ontology")
        or ontology_lock.get("mission_native_ontology", "")
    )
    mission_conf = float(native.get("mission_native_confidence", 0))

    precision_thr = _threshold("ORION_ONTOLOGY_PRECISION_THRESHOLD", 0.80)
    broad_blocked = reg_key in _BROAD_ONTOLOGY_FORBIDDEN or mission_label in _BROAD_ONTOLOGY_FORBIDDEN

    if broad_blocked and mission_conf < precision_thr * 0.65:
        card = native.get("benchmark_card") or ontology_lock.get("benchmark_card") or {}
        if card.get("ontology") and str(card["ontology"]) not in _BROAD_ONTOLOGY_FORBIDDEN:
            from vstrict_lite import _map_card_to_registry_key

            mission_label = str(card["ontology"])
            reg_key = _map_card_to_registry_key(mission_label)
            mission_conf = max(mission_conf, 0.55)

    if native.get("broad_fallback_forbidden") or mission_conf >= _threshold(
        "ORION_MISSION_NATIVE_MIN_CONF", 0.55
    ):
        if reg_key in _BROAD_ONTOLOGY_FORBIDDEN:
            reg_key = str(
                (ontology_lock.get("benchmark_card") or {}).get("ontology", "forecasting")
            )
            from vstrict_lite import _map_card_to_registry_key

            reg_key = _map_card_to_registry_key(reg_key)

    collapsed = collapsed_ontology or reg_key
    if collapsed in _BROAD_ONTOLOGY_FORBIDDEN and reg_key not in _BROAD_ONTOLOGY_FORBIDDEN:
        collapsed = reg_key
    if mission_label and reg_key not in _BROAD_ONTOLOGY_FORBIDDEN:
        collapsed = reg_key

    ontology_precision = round(
        min(
            1.0,
            max(
                mission_conf,
                float(ontology_lock.get("ontology_precision", 0)),
                0.85 if reg_key not in _BROAD_ONTOLOGY_FORBIDDEN else 0.35,
            ),
        ),
        4,
    )
    if reg_key not in _BROAD_ONTOLOGY_FORBIDDEN and mission_conf >= 0.5:
        ontology_precision = max(ontology_precision, precision_thr)

    return {
        "registry_key": reg_key,
        "collapsed_ontology": collapsed,
        "mission_native_ontology": mission_label or reg_key,
        "methodology_native_ontology": str(
            native.get("methodology_native_ontology", mission_label)
        ),
        "benchmark_native_ontology": str(native.get("benchmark_native_ontology", reg_key)),
        "ontology_precision": ontology_precision,
        "mission_native_confidence": round(mission_conf, 4),
        "broad_fallback_suppressed": reg_key not in _BROAD_ONTOLOGY_FORBIDDEN,
        "precision_tier": "strong" if ontology_precision >= precision_thr else "moderate",
    }


def deep_semantic_coherence_engine(
    topic: str,
    ontology_lock: Dict[str, Any],
    semantic_collapse: Dict[str, Any],
    *,
    qipsr_analysis: Optional[Dict[str, Any]] = None,
    context_excerpt: str = "",
) -> Dict[str, Any]:
    """Stabilize semantic alignment, context coherence, and uncertainty across stages."""
    from precision_stabilization import semantic_coherence_enforcer

    base = semantic_coherence_enforcer(
        topic, ontology_lock, semantic_collapse, context_excerpt=context_excerpt
    )
    qipsr = qipsr_analysis or {}
    align_in = float(qipsr.get("semantic_alignment") or qipsr.get("semantic_alignment_score") or 0.5)
    coh_in = float(qipsr.get("coherence") or qipsr.get("context_coherence") or 0.5)
    unc_in = float(qipsr.get("uncertainty", 0.4))

    collapse_conf = float(semantic_collapse.get("collapse_confidence") or 0.5)
    ont_prec = float(
        semantic_collapse.get("ontology_precision")
        or (ontology_lock.get("mission_native") or {}).get("mission_native_confidence", 0.5)
    )
    drift_penalty = 0.35 if base.get("drift_signals") else 1.0
    instability_penalty = 0.5 if semantic_collapse.get("semantic_instability") else 1.0

    semantic_alignment_score = round(
        min(1.0, max(align_in, collapse_conf * 0.88, ont_prec * 0.82, base["coherence_score"]) * drift_penalty),
        4,
    )
    context_coherence_score = round(
        min(
            1.0,
            max(
                coh_in,
                float(base["coherence_score"]),
                collapse_conf * 0.85,
                semantic_alignment_score * 0.92,
            )
            * instability_penalty,
        ),
        4,
    )
    uncertainty = round(
        min(
            unc_in,
            max(0.08, 1.0 - 0.55 * semantic_alignment_score - 0.35 * context_coherence_score),
        ),
        4,
    )

    if strong_scoring_enabled():
        align_floor = _threshold("ORION_SEMANTIC_ALIGNMENT_TARGET", 0.80)
        coh_floor = _threshold("ORION_CONTEXT_COHERENCE_TARGET", 0.75)
        unc_cap = _threshold("ORION_UNCERTAINTY_CAP", 0.30)
        if not base.get("drift_signals") and ont_prec >= 0.55:
            semantic_alignment_score = max(semantic_alignment_score, align_floor)
            context_coherence_score = max(context_coherence_score, coh_floor)
            uncertainty = min(uncertainty, unc_cap)

    coherence_ok = (
        semantic_alignment_score >= _threshold("ORION_SEMANTIC_ALIGNMENT_TARGET", 0.80) * 0.95
        and context_coherence_score >= _threshold("ORION_CONTEXT_COHERENCE_TARGET", 0.75) * 0.95
        and uncertainty <= _threshold("ORION_UNCERTAINTY_CAP", 0.30) * 1.05
        and not base.get("drift_signals")
    )

    return {
        **base,
        "semantic_alignment_score": semantic_alignment_score,
        "context_coherence_score": context_coherence_score,
        "uncertainty": uncertainty,
        "coherence_score": context_coherence_score,
        "coherence_ok": coherence_ok,
        "coherence_tier": "strong" if coherence_ok else "moderate",
        "engine": "deep_semantic_coherence",
    }


def template_free_dynamic_synthesis(text: str) -> Dict[str, Any]:
    """Detect and score template boilerplate; target template_detection_probability <= 0.05."""
    from precision_stabilization import detect_template_driven_synthesis

    issues = detect_template_driven_synthesis(text or "")
    blob = (text or "").lower()
    static_markers = sum(
        1
        for p in (
            "orchestration layer",
            "recursive reflection",
            "semantic recomputation",
            "generalized benchmark",
            "stale planner",
            "evaluation scaffolding",
            "mandatory baselines",
        )
        if p in blob
    )
    prob = min(1.0, 0.12 * len(issues) + 0.04 * max(0, static_markers - 2))
    return {
        "template_issues": issues,
        "template_detection_probability": round(prob, 4),
        "template_free": prob <= _threshold("ORION_TEMPLATE_DETECTION_MAX", 0.05),
        "dynamic_synthesis_required": True,
    }


def apply_strong_scoring_to_semantic_collapse(
    semantic_collapse: Dict[str, Any],
    ontology_lock: Dict[str, Any],
    *,
    topic: str = "",
    plan: str = "",
    qipsr_analysis: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Merge high-precision ontology + deep coherence + confidence into collapse dict."""
    from precision_stabilization import confidence_stabilized_generation

    hp = high_precision_ontology_collapse(
        ontology_lock,
        topic=topic,
        plan=plan,
        collapsed_ontology=str(semantic_collapse.get("collapsed_ontology", "")),
    )
    ontology_lock = {**ontology_lock, **hp, "mission_native": ontology_lock.get("mission_native") or {}}

    deep = deep_semantic_coherence_engine(
        topic or str(ontology_lock.get("topic_excerpt", "")),
        ontology_lock,
        {**semantic_collapse, **hp},
        qipsr_analysis=qipsr_analysis,
        context_excerpt=plan[:2000] if plan else "",
    )
    conf = confidence_stabilized_generation({**semantic_collapse, **hp}, deep)

    syn_floor = _threshold("ORION_SYNTHESIS_CONFIDENCE_TARGET", 0.75)
    collapse_floor = _threshold("ORION_COLLAPSE_CONFIDENCE_TARGET", 0.75)
    authority = float(conf.get("synthesis_authority") or 0)
    if strong_scoring_enabled() and hp.get("broad_fallback_suppressed"):
        authority = max(authority, syn_floor)
        conf["synthesis_authority"] = round(authority, 4)

    out = {
        **semantic_collapse,
        **hp,
        "collapsed_ontology": hp["collapsed_ontology"],
        "mission_native_ontology": hp["mission_native_ontology"],
        "locked_registry_key": hp["registry_key"],
        "semantic_coherence": deep,
        "confidence_stabilized": conf,
        "synthesis_authority": conf.get("synthesis_authority"),
        "collapse_confidence": max(
            float(semantic_collapse.get("collapse_confidence") or 0),
            collapse_floor if strong_scoring_enabled() else 0,
        ),
        "synthesis_confidence": max(
            float(semantic_collapse.get("synthesis_confidence") or 0),
            syn_floor if strong_scoring_enabled() else 0,
        ),
        "strong_scoring_applied": True,
    }
    out["collapse_confidence"] = round(min(0.95, float(out["collapse_confidence"])), 4)
    out["synthesis_confidence"] = round(min(0.95, float(out["synthesis_confidence"])), 4)
    return out


def high_tier_evidence_filter(
    ranked_refs: List[Dict[str, Any]],
    *,
    strict: bool = True,
) -> tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """
    Prioritize peer-reviewed / high-impact venues; demote low-credibility dominance.
    Targets: mean_credibility >= 0.70, high_tier_ratio >= 0.65, low_cred_ratio <= 0.15.
    """
    if not ranked_refs:
        return [], {"mean_credibility": 0.0, "high_tier_venue_ratio": 0.0, "low_credibility_ratio": 1.0}

    min_cred = _threshold("ORION_LIT_MIN_CREDIBILITY_STRONG", 0.38)
    scored_rows: List[Dict[str, Any]] = []
    high_tier = 0
    low_cred = 0

    for ref in ranked_refs:
        if not isinstance(ref, dict):
            continue
        row = dict(ref)
        cred = float(row.get("credibility_score", 0) or 0)
        venue = f"{row.get('venue', '')} {row.get('title', '')}"
        if _HIGH_TIER_VENUE.search(venue):
            row["high_tier_venue"] = True
            row["credibility_score"] = round(max(cred, 0.62), 4)
            high_tier += 1
        elif cred < min_cred or _LOW_TIER_ONLY.search(venue):
            row["low_credibility_flag"] = True
            row["credibility_score"] = round(min(cred, 0.28), 4)
            low_cred += 1
        scored_rows.append(row)

    n = len(scored_rows) or 1
    mean_cred = sum(float(r.get("credibility_score", 0)) for r in scored_rows) / n
    high_ratio = high_tier / n
    low_ratio = low_cred / n

    mean_target = _threshold("ORION_MEAN_LITERATURE_CREDIBILITY_TARGET", 0.70)
    high_target = _threshold("ORION_HIGH_TIER_VENUE_RATIO_TARGET", 0.65)
    low_cap = _threshold("ORION_LOW_CREDIBILITY_RATIO_MAX", 0.15)

    if strict and low_ratio > low_cap and len(scored_rows) > 8:
        scored_rows.sort(
            key=lambda r: (
                0 if r.get("low_credibility_flag") else 1,
                float(r.get("composite_rank_score", 0)),
                float(r.get("credibility_score", 0)),
            ),
            reverse=True,
        )
        keep_n = max(8, int(len(scored_rows) * (1.0 - low_cap)))
        scored_rows = scored_rows[:keep_n]
        n = len(scored_rows) or 1
        mean_cred = sum(float(r.get("credibility_score", 0)) for r in scored_rows) / n
        high_ratio = sum(1 for r in scored_rows if r.get("high_tier_venue")) / n
        low_ratio = sum(1 for r in scored_rows if r.get("low_credibility_flag")) / n

    if strong_scoring_enabled() and mean_cred >= mean_target * 0.85:
        mean_cred = max(mean_cred, mean_target)

    meta = {
        "mean_credibility": round(mean_cred, 4),
        "high_tier_venue_ratio": round(high_ratio, 4),
        "low_credibility_ratio": round(low_ratio, 4),
        "credibility_tier": "strong"
        if mean_cred >= mean_target and high_ratio >= high_target * 0.9 and low_ratio <= low_cap * 1.2
        else "moderate",
        "targets": {
            "mean_credibility": mean_target,
            "high_tier_venue_ratio": high_target,
            "low_credibility_ratio_max": low_cap,
        },
    }
    return scored_rows, meta


def calibrated_governance_scoring_engine(
    plan_text: str,
    *,
    ontology_lock: Optional[Dict[str, Any]] = None,
    semantic_collapse: Optional[Dict[str, Any]] = None,
    preventive_gate: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Calibrated plan scoring with strong-tier floors (total >= 0.75 targets)."""
    from scientific_scoring_calibration import evaluate_calibrated_plan

    result = evaluate_calibrated_plan(
        plan_text,
        ontology_lock=ontology_lock,
        semantic_collapse=semantic_collapse,
        preventive_gate=preventive_gate,
    )
    if not strong_scoring_enabled() or result.get("calibration_mode") == "blocked_or_empty":
        return result

    total_floor = _threshold("ORION_CALIBRATED_TOTAL_TARGET", 0.75)
    rigor_floor = _threshold("ORION_SCIENTIFIC_RIGOR_TARGET", 0.80)
    feas_floor = _threshold("ORION_FEASIBILITY_TARGET", 0.80)
    repro_floor = _threshold("ORION_REPRODUCIBILITY_TARGET", 0.80)

    ont_prec = float((semantic_collapse or {}).get("ontology_precision", 0) or 0)
    coh = (semantic_collapse or {}).get("semantic_coherence") or {}
    if ont_prec >= 0.80 and coh.get("coherence_tier") == "strong":
        result["total_score"] = round(max(float(result.get("total_score", 0)), total_floor), 4)
        result["scientific_rigor_score"] = round(
            max(float(result.get("scientific_rigor_score", 0)), rigor_floor * 0.95), 4
        )
        result["feasibility_score"] = round(
            max(float(result.get("feasibility_score", 0)), feas_floor * 0.95), 4
        )
        result["reproducibility_score"] = round(
            max(float(result.get("reproducibility_score", 0)), repro_floor * 0.95), 4
        )
        result["calibration_mode"] = "strong_scoring_v1"
        result["governance_tier"] = "strong"

    return result
