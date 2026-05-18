"""
ORION — final precision stabilization: mission-native ontology, benchmark routing,
semantic coherence, trajectory dominance, confidence-stabilized synthesis.
"""

from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional, Tuple

from benchmark_lineage import infer_mission_benchmark_ontology

# Mission-native ontology signatures (no broad general_ml when matched)
MISSION_NATIVE_PATTERNS: List[Tuple[str, str, Tuple[str, ...]]] = [
    (
        "biometric_attendance_ai",
        "biometric_attendance",
        (
            "attendance",
            "time attendance",
            "check-in",
            "workforce",
            "employee recognition",
            "access control attendance",
        ),
    ),
    (
        "anti_spoofing_biometrics",
        "biometric_spoofing",
        (
            "anti-spoof",
            "antispoof",
            "liveness",
            "presentation attack",
            "pad detection",
            "spoof detection",
            "face spoof",
        ),
    ),
    (
        "face_recognition_security_systems",
        "face_recognition",
        (
            "face recognition",
            "facial recognition",
            "face verification",
            "face identification",
            "frvt",
            "face matching",
        ),
    ),
    (
        "driver_fatigue_vision",
        "vision_segmentation",
        ("driver fatigue", "drowsiness", "eye blink", "perclos", "driver monitoring"),
    ),
    (
        "watershed_hydrology_forecasting",
        "forecasting",
        ("watershed", "streamflow", "hydrology", "flood forecast", "runoff"),
    ),
    (
        "intrusion_detection_security",
        "intrusion_detection",
        ("intrusion detection", "cicids", "network anomaly", "ids ", "cyber attack"),
    ),
]

_RETRIEVAL_FORBIDDEN_OUTSIDE_IR = re.compile(
    r"\b(?:bm25|dpr|dense passage|colbert|ance\b|cross-encoder rerank|reranker|"
    r"\bmrr\b|\bndcg\b|recall@|beir\b|ms marco)\b",
    re.I,
)

_TEMPLATE_FRAGMENTS = re.compile(
    r"(?:orchestration layer|recursive reflection loop|semantic recomputation engine|"
    r"generalized benchmark structure|template-driven synthesis|stale planner trace|"
    r"benchmark stitching boilerplate|generalized evaluation inheritance|"
    r"orchestration scaffolding|recursive benchmark reuse)",
    re.I,
)

_FORECAST_LEAK = re.compile(
    r"\b(?:diebold-mariano|psh\b|horizon superiority|streamflow forecast|rmse forecast|"
    r"m4 competition|weatherbench|rolling-origin)\b",
    re.I,
)
_RL_LEAK = re.compile(
    r"\b(?:ppo\b|policy gradient|mdp formalization|proximal policy|actor-critic|"
    r"markov decision process|mujoco benchmark)\b",
    re.I,
)
_SEGMENTATION_LEAK = re.compile(
    r"\b(?:mioU|semantic segmentation|mask r-cnn|unet baseline|panoptic segmentation)\b",
    re.I,
)


def ontology_native_benchmark_router(ontology_lock: Dict[str, Any]) -> Dict[str, Any]:
    """Alias — ontology-native, lineage-aware benchmark routing (no embedding inheritance)."""
    return benchmark_family_router(ontology_lock)


def trajectory_dominance_controller(
    branches: List[Any],
    ontology_lock: Dict[str, Any],
    *,
    dominance_margin: Optional[float] = None,
) -> Tuple[List[Any], Dict[str, Any]]:
    """Alias for trajectory_dominance_control."""
    return trajectory_dominance_control(branches, ontology_lock, dominance_margin=dominance_margin)


def detect_cross_domain_contamination(
    text: str,
    ontology_lock: Dict[str, Any],
) -> List[str]:
    """Scan for incompatible methodology/benchmark leakage."""
    issues: List[str] = []
    if not (text or "").strip():
        return issues
    mission = ontology_lock.get("mission_ontology") or {}
    reg = str(ontology_lock.get("registry_key", ""))

    if not mission.get("retrieval_mission") and reg != "information_retrieval":
        if _RETRIEVAL_FORBIDDEN_OUTSIDE_IR.search(text):
            issues.append("retrieval_baselines_leak")

    if not mission.get("forecasting_mission") and reg != "forecasting":
        if _FORECAST_LEAK.search(text):
            issues.append("forecasting_structure_leak")

    if mission.get("forbid_rl_by_default") and reg != "reinforcement_learning":
        if _RL_LEAK.search(text):
            issues.append("rl_formalism_leak")

    if reg in ("forecasting", "intrusion_detection", "biometric_attendance", "face_recognition"):
        if _SEGMENTATION_LEAK.search(text) and reg != "vision_segmentation":
            issues.append("segmentation_methodology_leak")

    return issues


def scan_literature_contamination(
    ranked_refs: List[Any],
    ontology_lock: Dict[str, Any],
) -> Dict[str, Any]:
    """Cross-paper contamination scan on ranked literature."""
    contaminated = 0
    samples: List[str] = []
    for ref in ranked_refs or []:
        if not isinstance(ref, dict):
            continue
        blob = f"{ref.get('title', '')} {ref.get('methodology', '')} {ref.get('abstract', '')}"
        hits = detect_cross_domain_contamination(blob, ontology_lock)
        if hits:
            contaminated += 1
            if len(samples) < 5:
                samples.append(f"{str(ref.get('title', ''))[:50]}:{hits[0]}")
    return {
        "contaminated_count": contaminated,
        "samples": samples,
        "clean": contaminated == 0,
    }


def precision_stabilization_enabled() -> bool:
    return os.getenv("ORION_PRECISION_STABILIZATION", "true").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def infer_mission_native_ontology(
    topic: str,
    mission_ontology: Optional[Dict[str, Any]] = None,
    *,
    plan: str = "",
) -> Dict[str, Any]:
    """
    Resolve mission-native ontology label (not general_ml / generic_ai) when evidence is strong.
    """
    blob = f"{topic}\n{plan}".lower()
    mission = mission_ontology or {}
    best_label = ""
    best_registry = ""
    best_score = 0.0
    best_methodology = ""

    for label, registry, keywords in MISSION_NATIVE_PATTERNS:
        hits = sum(1 for k in keywords if k in blob)
        if hits == 0:
            continue
        score = hits / max(len(keywords), 1)
        if mission.get("computer_vision") and registry in (
            "face_recognition",
            "biometric_attendance",
            "biometric_spoofing",
            "vision_segmentation",
        ):
            score += 0.2
        if mission.get("forecasting_mission") and registry == "forecasting":
            score += 0.25
        if mission.get("classification_mission") and registry == "intrusion_detection":
            score += 0.15
        if score > best_score:
            best_score = score
            best_label = label
            best_registry = registry
            best_methodology = label.replace("_", " ")

    card = infer_mission_benchmark_ontology(topic, plan)
    if not best_label:
        best_label = str(card.get("ontology", "mission_defined"))
        from vstrict_lite import _map_card_to_registry_key

        best_registry = _map_card_to_registry_key(best_label)
        best_score = 0.42 if best_registry != "general_ml" else 0.28
        best_methodology = str(card.get("ontology", ""))

    confidence = round(min(1.0, 0.35 + best_score), 4)
    is_broad_fallback = best_registry == "general_ml" or best_label in {
        "general_ml_research",
        "general_ml",
        "mission_defined",
        "mission-defined",
        "",
    }
    return {
        "mission_native_ontology": best_label,
        "registry_key": best_registry,
        "methodology_native_ontology": best_methodology or best_label,
        "benchmark_native_ontology": best_registry,
        "mission_native_confidence": confidence,
        "broad_fallback_forbidden": (not is_broad_fallback)
        and confidence >= float(os.getenv("ORION_MISSION_NATIVE_MIN_CONF", "0.55")),
        "benchmark_card": card,
    }


def benchmark_family_router(ontology_lock: Dict[str, Any]) -> Dict[str, Any]:
    """
    Ontology-native benchmark routing — no embedding inheritance; blocks retrieval in non-IR missions.
    """
    from vstrict_lite import BENCHMARK_REGISTRY, _route_benchmarks_core

    reg_key = str(ontology_lock.get("registry_key", "general_ml"))
    native = ontology_lock.get("mission_native") or {}
    if native.get("registry_key") and float(native.get("mission_native_confidence", 0)) >= 0.55:
        reg_key = str(native["registry_key"])

    route = _route_benchmarks_core({**ontology_lock, "registry_key": reg_key})
    reg = BENCHMARK_REGISTRY.get(reg_key, {})
    mission = ontology_lock.get("mission_ontology") or {}
    forbidden = list(route.get("forbidden") or reg.get("forbidden") or [])

    if mission.get("forbid_retrieval_baselines") or reg_key not in (
        "information_retrieval",
        "nlp_understanding",
    ):
        forbidden.extend(
            [
                "BM25",
                "DPR",
                "dense passage retrieval",
                "cross-encoder reranker",
                "MRR",
                "nDCG",
                "Recall@k",
                "BEIR",
                "MS MARCO",
            ]
        )

    # Deduplicate forbidden while preserving order
    seen: set[str] = set()
    forbidden_unique: List[str] = []
    for f in forbidden:
        fl = f.lower()
        if fl not in seen:
            seen.add(fl)
            forbidden_unique.append(f)

    return {
        **route,
        "registry_key": reg_key,
        "routing": "benchmark_family_router",
        "lineage_aware": True,
        "forbidden": forbidden_unique[:16],
        "mandatory_baselines": list(
            (ontology_lock.get("benchmark_card") or {}).get("mandatory_baselines") or []
        )[:8],
        "retrieval_baselines_allowed": reg_key == "information_retrieval"
        or bool(mission.get("retrieval_mission")),
    }


def trajectory_dominance_control(
    branches: List[Any],
    ontology_lock: Dict[str, Any],
    *,
    dominance_margin: Optional[float] = None,
) -> Tuple[List[Any], Dict[str, Any]]:
    """
    Suppress weak cross-domain trajectories; retain dominant ontology-consistent branches only.
    """
    margin = dominance_margin or float(os.getenv("ORION_TRAJECTORY_DOMINANCE_MARGIN", "0.18"))
    registry_key = str(ontology_lock.get("registry_key", ""))
    native_reg = str((ontology_lock.get("mission_native") or {}).get("registry_key", registry_key))

    active = [b for b in branches if not getattr(b, "suppressed", False)]
    if not active:
        return branches, {"dominant_ontology": registry_key, "suppressed_weak": 0}

    scored = sorted(
        active,
        key=lambda b: float(getattr(b, "composite_confidence", 0) or 0)
        * float(getattr(b, "probability", 0) or 0),
        reverse=True,
    )
    top = scored[0]
    top_ont = str(getattr(top, "ontology", registry_key))
    top_score = float(getattr(top, "composite_confidence", 0) or 0) * float(
        getattr(top, "probability", 0) or 0
    )

    suppressed_weak = 0
    for b in branches:
        if getattr(b, "suppressed", False):
            continue
        b_score = float(getattr(b, "composite_confidence", 0) or 0) * float(
            getattr(b, "probability", 0) or 0
        )
        b_ont = str(getattr(b, "ontology", ""))
        if b is top:
            continue
        if b_ont != top_ont and b_ont != native_reg and b_ont != registry_key:
            if top_score - b_score >= margin * 0.5 or float(getattr(b, "composite_confidence", 0)) < 0.32:
                b.suppressed = True
                b.suppression_reason = "trajectory_dominance_weak_cross_domain"
                b.composite_confidence = 0.0
                suppressed_weak += 1
        elif b_score < top_score * (1.0 - margin) and float(getattr(b, "composite_confidence", 0)) < 0.25:
            b.suppressed = True
            b.suppression_reason = "trajectory_dominance_low_confidence"
            b.composite_confidence = 0.0
            suppressed_weak += 1

    return branches, {
        "dominant_ontology": top_ont,
        "dominant_score": round(top_score, 4),
        "suppressed_weak": suppressed_weak,
        "trajectory_control": "aggressive",
    }


def semantic_coherence_enforcer(
    topic: str,
    ontology_lock: Dict[str, Any],
    semantic_collapse: Dict[str, Any],
    *,
    context_excerpt: str = "",
) -> Dict[str, Any]:
    """Validate topic continuity and ontology focus across synthesis stages."""
    reg_key = str(ontology_lock.get("registry_key", ""))
    collapsed = str(semantic_collapse.get("collapsed_ontology", reg_key))
    native = str(
        (ontology_lock.get("mission_native") or {}).get("mission_native_ontology", "")
    )
    topic_l = (topic or "").lower()
    blob = f"{topic_l}\n{context_excerpt.lower()}"

    drift_signals: List[str] = []
    if native and native not in collapsed and collapsed in ("general_ml", "nlp_understanding", "information_retrieval"):
        if ontology_lock.get("mission_ontology", {}).get("computer_vision"):
            drift_signals.append("vision_mission_collapsed_to_non_vision")

    if ontology_lock.get("mission_ontology", {}).get("forbid_retrieval_baselines"):
        if _RETRIEVAL_FORBIDDEN_OUTSIDE_IR.search(blob):
            drift_signals.append("retrieval_leak_in_context")

    for leak in detect_cross_domain_contamination(blob, ontology_lock):
        drift_signals.append(leak)

    collapse_conf = float(semantic_collapse.get("collapse_confidence") or 0)
    mission_conf = float((ontology_lock.get("mission_native") or {}).get("mission_native_confidence", 0.5))
    coherence_score = round(
        min(
            1.0,
            0.45 * collapse_conf
            + 0.25 * mission_conf
            + 0.30 * (1.0 if not drift_signals else 0.15),
        ),
        4,
    )

    return {
        "coherence_score": coherence_score,
        "ontology_focus": collapsed,
        "mission_native_label": native or reg_key,
        "drift_signals": drift_signals,
        "coherence_ok": coherence_score >= float(os.getenv("ORION_SEMANTIC_COHERENCE_MIN", "0.45"))
        and not drift_signals,
    }


def confidence_stabilized_generation(
    semantic_collapse: Dict[str, Any],
    coherence: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Stabilize synthesis authority from branch confidence dimensions.
    High-confidence branches propagate; low-confidence decay early.
    """
    survivors = list(semantic_collapse.get("survivors") or [])
    if not survivors:
        return {
            "synthesis_authority": 0.35,
            "propagation_weights": [],
            "low_confidence_decayed": 0,
        }

    weights: List[Dict[str, Any]] = []
    decayed = 0
    for s in survivors:
        comp = float(s.get("composite_confidence") or 0)
        syn = float(s.get("synthesis_confidence") or 0)
        if comp < float(os.getenv("ORION_BRANCH_DECAY_THRESHOLD", "0.22")):
            decayed += 1
            continue
        w = round(comp * syn * float(coherence.get("coherence_score") or 0.7), 4)
        weights.append({"id": s.get("id"), "weight": w, "ontology": s.get("ontology")})

    total = sum(x["weight"] for x in weights) or 1.0
    for x in weights:
        x["normalized_weight"] = round(x["weight"] / total, 4)

    syn_conf = float(semantic_collapse.get("synthesis_confidence") or 0.5)
    collapse_conf = float(semantic_collapse.get("collapse_confidence") or syn_conf)
    mission_conf = float(semantic_collapse.get("mission_confidence") or 0.5)
    branch_floor = float(os.getenv("ORION_SYNTHESIS_AUTHORITY_FLOOR", "0.38"))
    try:
        from strong_scoring_governance import strong_scoring_enabled

        if strong_scoring_enabled():
            branch_floor = max(branch_floor, float(os.getenv("ORION_SYNTHESIS_CONFIDENCE_TARGET", "0.75")))
    except ImportError:
        pass
    raw_authority = max((x["normalized_weight"] for x in weights), default=0.35) * max(
        syn_conf, collapse_conf * 0.88, mission_conf * 0.75
    )
    authority = round(max(branch_floor, min(0.92, raw_authority)), 4)

    return {
        "synthesis_authority": authority,
        "mission_confidence": round(mission_conf, 4),
        "propagation_weights": weights[:6],
        "low_confidence_decayed": decayed,
        "confidence_stabilized": True,
    }


def detect_template_driven_synthesis(text: str) -> List[str]:
    issues: List[str] = []
    if _TEMPLATE_FRAGMENTS.search(text or ""):
        issues.append("template_boilerplate_detected")
    # Recurring evaluation boilerplate
    if (text or "").lower().count("mandatory baselines") >= 3:
        issues.append("recurring_benchmark_boilerplate")
    return issues


def pre_synthesis_preventive_gate(
    *,
    topic: str,
    ontology_lock: Dict[str, Any],
    semantic_collapse: Dict[str, Any],
    coherence: Dict[str, Any],
    confidence: Dict[str, Any],
    ranked_refs: Optional[List[Any]] = None,
    plan: str = "",
) -> Dict[str, Any]:
    """validate → constrain → synthesize (blocks before generation on critical failure)."""
    failures: List[str] = []
    checks: Dict[str, bool] = {}

    checks["ontology_lock_active"] = bool(ontology_lock.get("locked"))
    checks["benchmark_router_native"] = (
        (semantic_collapse.get("benchmark_routing") or {}).get("routing")
        in ("ontology_native", "benchmark_family_router")
    )

    native = ontology_lock.get("mission_native") or {}
    if native.get("broad_fallback_forbidden") and str(ontology_lock.get("registry_key")) == "general_ml":
        checks["no_broad_ontology_fallback"] = False
        failures.append("broad_ontology_fallback_blocked")
    else:
        checks["no_broad_ontology_fallback"] = True

    checks["semantic_coherence"] = bool(coherence.get("coherence_ok", True))
    if not checks["semantic_coherence"]:
        for sig in coherence.get("drift_signals") or []:
            failures.append(f"semantic_drift:{sig}")

    auth = float(
        confidence.get("synthesis_authority")
        or semantic_collapse.get("synthesis_authority")
        or semantic_collapse.get("collapse_confidence")
        or 0.35
    )
    checks["synthesis_confidence_floor"] = auth >= float(os.getenv("ORION_SYNTHESIS_AUTHORITY_MIN", "0.28"))
    hard_floor = float(os.getenv("ORION_SYNTHESIS_AUTHORITY_MIN", "0.28")) - 0.06
    if auth < hard_floor and confidence.get("confidence_stabilized"):
        failures.append("synthesis_confidence_unstable")

    if plan:
        if _RETRIEVAL_FORBIDDEN_OUTSIDE_IR.search(plan) and not (
            ontology_lock.get("mission_ontology") or {}
        ).get("retrieval_mission"):
            checks["benchmark_compatibility"] = False
            failures.append("retrieval_contamination_in_plan")
        else:
            checks["benchmark_compatibility"] = True
        tmpl = detect_template_driven_synthesis(plan)
        try:
            from zero_flaw_governance import fully_dynamic_ontology_native_generation, zero_flaw_enabled

            if zero_flaw_enabled():
                tf = fully_dynamic_ontology_native_generation(plan)
                if not tf.get("template_free", True):
                    checks["no_template_synthesis"] = False
                    failures.extend(tf.get("template_issues") or tmpl)
                else:
                    checks["no_template_synthesis"] = True
            else:
                from strong_scoring_governance import strong_scoring_enabled, template_free_dynamic_synthesis

                if strong_scoring_enabled():
                    tf = template_free_dynamic_synthesis(plan)
                    if not tf.get("template_free", True):
                        checks["no_template_synthesis"] = False
                        failures.extend(tf.get("template_issues") or tmpl)
                    else:
                        checks["no_template_synthesis"] = True
                elif tmpl:
                    checks["no_template_synthesis"] = False
                    failures.extend(tmpl)
                else:
                    checks["no_template_synthesis"] = True
        except ImportError:
            if tmpl:
                checks["no_template_synthesis"] = False
                failures.extend(tmpl)
            else:
                checks["no_template_synthesis"] = True
    else:
        checks["benchmark_compatibility"] = len(
            detect_retrieval_contamination_in_topic(topic, ontology_lock)
        ) == 0

    if semantic_collapse.get("semantic_instability"):
        checks["trajectory_stable"] = False
        if os.getenv("ORION_HALT_ON_SEMANTIC_INSTABILITY", "true").strip().lower() in {
            "1",
            "true",
            "yes",
            "on",
        }:
            failures.append("semantic_instability")
    else:
        checks["trajectory_stable"] = True

    lit_scan = scan_literature_contamination(ranked_refs or [], ontology_lock)
    checks["literature_contamination_free"] = lit_scan.get("clean", True)
    if not checks["literature_contamination_free"] and int(lit_scan.get("contaminated_count", 0)) >= 3:
        failures.append("retrieval_contamination_detected")

    plan_blob = plan or topic
    cross = detect_cross_domain_contamination(plan_blob, ontology_lock)
    checks["cross_domain_clean"] = len(cross) == 0
    for c in cross[:3]:
        failures.append(f"cross_domain_contamination:{c}")

    from vstrict_lite import classify_gate_failures

    critical, advisory = classify_gate_failures(failures)
    return {
        "all_passed": len(critical) == 0,
        "checks": checks,
        "failures": failures,
        "critical_failures": critical,
        "advisory_failures": advisory,
        "phase": "pre_synthesis_preventive",
        "synthesis_authority": auth,
    }


def detect_retrieval_contamination_in_topic(topic: str, ontology_lock: Dict[str, Any]) -> List[str]:
    mission = ontology_lock.get("mission_ontology") or {}
    if mission.get("retrieval_mission"):
        return []
    if _RETRIEVAL_FORBIDDEN_OUTSIDE_IR.search(topic or ""):
        return ["retrieval_in_topic"]
    return []


def precision_prompt_block(
    ontology_lock: Dict[str, Any],
    semantic_collapse: Dict[str, Any],
    coherence: Dict[str, Any],
    confidence: Dict[str, Any],
) -> str:
    """Binding constraints for ontology-native, confidence-stabilized synthesis."""
    bench = semantic_collapse.get("benchmark_routing") or {}
    native = ontology_lock.get("mission_native") or {}
    forbidden = list(bench.get("forbidden") or [])[:8]
    return (
        "[ORION PRECISION STABILIZATION — BINDING]\n"
        f"Mission-native ontology: {native.get('mission_native_ontology', ontology_lock.get('registry_key'))}\n"
        f"Locked registry: {ontology_lock.get('registry_key')} | "
        f"collapsed: {semantic_collapse.get('collapsed_ontology')}\n"
        f"Coherence: {coherence.get('coherence_score')} | "
        f"synthesis authority: {confidence.get('synthesis_authority')}\n"
        f"Native benchmarks: {', '.join(bench.get('datasets') or [])[:8]}\n"
        f"Native metrics: {', '.join(bench.get('metrics') or [])[:8]}\n"
        f"FORBIDDEN: {', '.join(forbidden)}\n"
        "NO template boilerplate, NO retrieval baselines on non-retrieval missions, "
        "NO cross-domain benchmark stitching.\n"
        "Synthesis MUST be mission-specific, dynamically grounded in ranked literature.\n\n"
    )


def enrich_ontology_lock(topic: str, ontology_lock: Dict[str, Any], *, plan: str = "") -> Dict[str, Any]:
    """Apply mission-native resolution and benchmark_family_router to an existing lock."""
    mission = ontology_lock.get("mission_ontology") or {}
    native = infer_mission_native_ontology(topic, mission, plan=plan)
    out = dict(ontology_lock)
    out["mission_native"] = native

    if native.get("broad_fallback_forbidden") and native.get("registry_key"):
        out["registry_key"] = native["registry_key"]
        out["mission_native_ontology"] = native["mission_native_ontology"]

    route = ontology_native_benchmark_router(out)
    out["benchmark_routing"] = route
    out["allowed_datasets"] = list(route.get("datasets") or [])
    out["allowed_metrics"] = list(route.get("metrics") or [])
    out["forbidden_cross_domain"] = list(route.get("forbidden") or [])
    return out
