"""
ORION Final Stabilization — ontology-stable governance, stable semantic collapse, preventive validation.

Pipeline:
  semantic_superposition → ontology_filtering → confidence_weighting
  → semantic_decoherence → stable_ontology_collapse → constrained_generation

Does NOT claim physical quantum cognition. Uses QIPSR probabilistic branches as superposition input.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

from benchmark_lineage import infer_mission_benchmark_ontology

# Ontology-native benchmark registries (no cross-domain inheritance)
BENCHMARK_REGISTRY: Dict[str, Dict[str, Any]] = {
    "forecasting": {
        "ontology": "forecasting",
        "datasets": ["ETT", "ECL", "M4", "WeatherBench", "OpenAQ", "ERA5"],
        "metrics": ["RMSE", "MAE", "MAPE", "R2", "NSE", "CRPS"],
        "forbidden": ["COCO mAP", "GLUE accuracy", "MRR", "F1-only without horizon"],
    },
    "vision_segmentation": {
        "ontology": "vision_segmentation",
        "datasets": ["COCO", "Cityscapes", "ADE20K", "Pascal VOC"],
        "metrics": ["mIoU", "Dice", "pixel accuracy"],
        "forbidden": ["BLEU", "RMSE forecast", "BM25", "PPO return"],
    },
    "vision_detection": {
        "ontology": "vision_detection",
        "datasets": ["COCO", "ImageNet detection", "Open Images"],
        "metrics": ["mAP", "AP50", "AP75"],
        "forbidden": ["perplexity", "nDCG", "Diebold-Mariano"],
    },
    "nlp_understanding": {
        "ontology": "nlp_understanding",
        "datasets": ["GLUE", "SuperGLUE", "MMLU", "SQuAD"],
        "metrics": ["accuracy", "F1", "EM", "MMLU score"],
        "forbidden": ["mIoU", "RMSE", "episode return"],
    },
    "information_retrieval": {
        "ontology": "information_retrieval",
        "datasets": ["MS MARCO", "BEIR", "Natural Questions"],
        "metrics": ["MRR", "Recall@k", "nDCG"],
        "forbidden": ["mAP", "RMSE", "PSH"],
    },
    "intrusion_detection": {
        "ontology": "intrusion_detection",
        "datasets": ["CICIDS2017", "UNSW-NB15", "NSL-KDD"],
        "metrics": ["F1", "ROC-AUC", "MCC", "Precision", "Recall"],
        "forbidden": ["PSH", "horizon superiority", "mIoU"],
    },
    "reinforcement_learning": {
        "ontology": "reinforcement_learning",
        "datasets": ["MuJoCo", "Atari", "Procgen", "OpenAI Gym"],
        "metrics": ["episode return", "success rate", "sample efficiency"],
        "forbidden": ["BLEU", "classification F1 as sole metric"],
    },
    "edge_systems": {
        "ontology": "edge_systems",
        "datasets": ["mission-specific deployment benchmark"],
        "metrics": ["latency p50/p99", "throughput", "accuracy delta", "memory MB"],
        "forbidden": ["leaderboard-only accuracy without latency"],
    },
    "face_recognition": {
        "ontology": "face_recognition_security_systems",
        "datasets": ["LFW", "CFP-FP", "IJB-C", "MegaFace"],
        "metrics": ["TAR@FAR", "Rank-1", "EER", "verification accuracy"],
        "forbidden": ["BM25", "DPR", "MRR", "nDCG", "RMSE", "BLEU", "mIoU as sole metric"],
    },
    "biometric_attendance": {
        "ontology": "biometric_attendance_ai",
        "datasets": ["LFW", "CFP-FP", "attendance_edge_benchmark"],
        "metrics": ["TAR@FAR", "false accept rate", "latency p99", "EER"],
        "forbidden": ["BM25", "DPR", "reranker", "GLUE", "forecast RMSE"],
    },
    "biometric_spoofing": {
        "ontology": "anti_spoofing_biometrics",
        "datasets": ["CASIA-FASD", "Replay-Attack", "OULU-NPU", "SiW"],
        "metrics": ["ACER", "APCER", "BPCER", "HTER", "EER", "AUC"],
        "forbidden": ["BM25", "DPR", "MRR", "nDCG", "COCO mAP", "RMSE forecast"],
    },
}

ONTOLOGY_KEYWORDS: Dict[str, Tuple[str, ...]] = {
    "face_recognition": (
        "face recognition",
        "facial recognition",
        "face verification",
        "frvt",
        "arcface",
        "cosface",
    ),
    "biometric_attendance": ("attendance", "check-in", "workforce", "access control", "time attendance"),
    "biometric_spoofing": ("anti-spoof", "liveness", "presentation attack", "pad", "spoof"),
    "forecasting": ("forecast", "horizon", "pm2.5", "streamflow", "hydrology", "time series", "temporal"),
    "vision_segmentation": ("segmentation", "semantic mask", "coco", "cityscapes", "unet"),
    "vision_detection": ("object detection", "yolo", "detr", "bounding box", "detection"),
    "nlp_understanding": ("glue", "mmlu", "language model", "nlp", "bert", "llm", "translation"),
    "information_retrieval": ("retrieval", "rag", "ranking", "bm25", "ndcg", "mrr", "recall@"),
    "intrusion_detection": ("intrusion", "ids", "cyber", "malware", "cicids", "network security"),
    "reinforcement_learning": ("reinforcement", "ppo", "policy gradient", "mdp", "mujoco", "atari"),
    "optimization": ("optimization", "calibration", "adaptation", "fine-tuning"),
}


def vstrict_lite_enabled() -> bool:
    return os.getenv("ORION_VSTRICT_LITE", "true").strip().lower() in {"1", "true", "yes", "on"}


def preventive_mode_enabled() -> bool:
    if not vstrict_lite_enabled():
        return os.getenv("ORION_ENABLE_PREVENTIVE_GATE", "false").strip().lower() in {
            "1",
            "true",
            "yes",
            "on",
        }
    return True


def halt_on_validator_mismatch() -> bool:
    default = "true" if vstrict_lite_enabled() else "false"
    return os.getenv("ORION_HALT_ON_VALIDATOR_MISMATCH", default).strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def collapse_confidence_threshold() -> float:
    return float(os.getenv("ORION_SEMANTIC_COLLAPSE_MIN_CONF", "0.28"))


def precision_governance_mode() -> bool:
    """Block only severe ontology corruption; allow constrained exploration under moderate uncertainty."""
    return os.getenv("ORION_GOVERNANCE_PRECISION_MODE", "true").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def halt_on_low_refs() -> bool:
    return os.getenv("ORION_HALT_ON_LOW_REFS", "false").strip().lower() in {"1", "true", "yes", "on"}


# Failures that NEVER alone block synthesis in precision mode
ADVISORY_FAILURE_CODES = frozenset(
    {
        "insufficient_ranked_literature",
        "rl_not_literature_justified",
        "forecasting_mission_ontology_mismatch",
        "literature_credibility",
        "semantic_confidence_below_threshold_advisory",
    }
)

# Failures that always block synthesis (ontology integrity > generation)
BLOCKING_FAILURE_CODES = frozenset(
    {
        "ontology_alignment_flags_present",
        "ontology_collapse_mission_mismatch",
        "semantic_instability",
        "semantic_collapse_empty",
        "generator_validator_mismatch_rl_or_control",
        "retrieval_contamination_in_plan",
        "retrieval_contamination_detected",
        "ontology_conflict_halt",
        "broad_ontology_fallback_blocked",
        "template_boilerplate_detected",
        "recurring_benchmark_boilerplate",
        "synthesis_confidence_unstable",
    }
)

_RETRIEVAL_LEAK_RE = re.compile(
    r"\b(?:bm25|dpr|dense passage|colbert|ance\b|cross-encoder rerank|reranker|"
    r"\bmrr\b|\bndcg\b|recall@|beir\b|ms marco)\b",
    re.I,
)

_TEMPLATE_BOILERPLATE_RE = re.compile(
    r"(?:orchestration layer|recursive reflection loop|semantic recomputation|"
    r"generalized benchmark structure|template-driven)",
    re.I,
)


@dataclass
class SemanticBranch:
    branch_id: str
    text: str
    probability: float
    ontology: str
    ontology_confidence: float = 0.0
    benchmark_confidence: float = 0.0
    methodology_confidence: float = 0.0
    synthesis_confidence: float = 0.0
    mission_confidence: float = 0.0
    composite_confidence: float = 0.0
    suppressed: bool = False
    suppression_reason: str = ""

    def update_composite(self) -> None:
        self.synthesis_confidence = round(
            min(1.0, self.probability * self.ontology_confidence * self.benchmark_confidence),
            4,
        )
        self.composite_confidence = round(
            0.32 * self.ontology_confidence
            + 0.26 * self.benchmark_confidence
            + 0.14 * self.methodology_confidence
            + 0.14 * self.synthesis_confidence
            + 0.14 * self.mission_confidence,
            4,
        )


def ontology_native_benchmark_registry() -> Dict[str, Dict[str, Any]]:
    """Authoritative ontology → benchmark lineage map (no embedding-driven inheritance)."""
    return dict(BENCHMARK_REGISTRY)


def _route_benchmarks_core(ontology_lock: Dict[str, Any]) -> Dict[str, Any]:
    """Base ontology-native routing (no precision wrapper)."""
    reg_key = str(ontology_lock.get("registry_key", "general_ml"))
    reg = BENCHMARK_REGISTRY.get(reg_key, {})
    card = ontology_lock.get("benchmark_card") or {}
    return {
        "registry_key": reg_key,
        "ontology": reg.get("ontology", reg_key),
        "datasets": list(reg.get("datasets") or card.get("benchmark_families") or []),
        "metrics": list(reg.get("metrics") or card.get("native_metrics") or []),
        "forbidden": list(reg.get("forbidden") or card.get("forbidden_inheritance") or []),
        "routing": "ontology_native",
    }


def route_benchmarks_for_ontology(ontology_lock: Dict[str, Any]) -> Dict[str, Any]:
    """Lineage-aware benchmark routing from locked mission ontology only."""
    try:
        from precision_stabilization import ontology_native_benchmark_router, precision_stabilization_enabled

        if precision_stabilization_enabled():
            return ontology_native_benchmark_router(ontology_lock)
    except ImportError:
        pass
    return _route_benchmarks_core(ontology_lock)


def classify_gate_failures(failures: Optional[List[str]]) -> Tuple[List[str], List[str]]:
    critical: List[str] = []
    advisory: List[str] = []
    for f in failures or []:
        code = str(f).strip()
        if not code:
            continue
        template_like = code.startswith("template_") or code.startswith("recurring_benchmark")
        if template_like:
            try:
                from strong_scoring_governance import strong_scoring_enabled

                if strong_scoring_enabled():
                    advisory.append(code)
                    continue
            except ImportError:
                pass
        if code in BLOCKING_FAILURE_CODES or any(
            code.startswith(p)
            for p in (
                "benchmark_forbidden",
                "ontology_",
                "generator_validator",
                "retrieval_contamination",
                "semantic_instability",
                "semantic_drift",
                "broad_ontology",
                "synthesis_confidence",
            )
        ):
            critical.append(code)
        elif code in ADVISORY_FAILURE_CODES:
            advisory.append(code)
        elif precision_governance_mode():
            advisory.append(code)
        else:
            critical.append(code)
    return critical, advisory


def detect_retrieval_contamination(text: str, ontology_lock: Dict[str, Any]) -> List[str]:
    """BM25/DPR/RAG leakage in non-retrieval missions."""
    mission = ontology_lock.get("mission_ontology") or {}
    reg_key = str(ontology_lock.get("registry_key", ""))
    if mission.get("retrieval_mission") or reg_key == "information_retrieval":
        return []
    if _RETRIEVAL_LEAK_RE.search(text or ""):
        return ["retrieval_baselines_in_non_retrieval_mission"]
    return []


def detect_template_residue(text: str) -> List[str]:
    if _TEMPLATE_BOILERPLATE_RE.search(text or ""):
        return ["template_boilerplate_detected"]
    return []


def _infer_branch_ontology(text: str, mission_ontology: Dict[str, Any]) -> Tuple[str, float]:
    blob = (text or "").lower()
    scores: Dict[str, float] = {}
    for ont_key, kws in ONTOLOGY_KEYWORDS.items():
        hit = sum(1 for k in kws if k in blob)
        if hit:
            scores[ont_key] = hit / max(len(kws), 1)
    # Mission prior
    if mission_ontology.get("forecasting_mission"):
        scores["forecasting"] = scores.get("forecasting", 0) + 0.35
    if mission_ontology.get("computer_vision"):
        scores["vision_segmentation"] = scores.get("vision_segmentation", 0) + 0.25
        scores["vision_detection"] = scores.get("vision_detection", 0) + 0.15
    if mission_ontology.get("nlp"):
        scores["nlp_understanding"] = scores.get("nlp_understanding", 0) + 0.2
    if mission_ontology.get("retrieval_mission"):
        scores["information_retrieval"] = scores.get("information_retrieval", 0) + 0.25
    if mission_ontology.get("classification_mission"):
        scores["intrusion_detection"] = scores.get("intrusion_detection", 0) + 0.2

    if not scores:
        native = (mission_ontology or {}).get("_mission_native_registry")
        if native:
            return str(native), 0.62
        return "general_ml", 0.28
    best = max(scores.items(), key=lambda kv: kv[1])
    conf = round(min(1.0, 0.4 + best[1]), 4)
    if conf < float(os.getenv("ORION_BRANCH_ONTOLOGY_MIN_CONF", "0.38")):
        native = (mission_ontology or {}).get("_mission_native_registry")
        if native:
            return str(native), max(conf, 0.55)
    return best[0], conf


def _benchmark_confidence(ontology: str, benchmark_card: Dict[str, Any]) -> float:
    card_ont = str(benchmark_card.get("ontology", ""))
    if ontology == card_ont or ontology in str(benchmark_card.get("benchmark_families", [])):
        return 0.92
    reg = BENCHMARK_REGISTRY.get(ontology, {})
    if reg and card_ont in (reg.get("ontology", ""), ontology):
        return 0.75
    # Cross-domain penalty
    forbidden_pairs = {
        ("forecasting", "vision_segmentation"),
        ("vision_segmentation", "forecasting"),
        ("nlp_understanding", "intrusion_detection"),
        ("information_retrieval", "vision_segmentation"),
    }
    if (ontology, card_ont) in forbidden_pairs or (card_ont, ontology) in forbidden_pairs:
        return 0.12
    return 0.45


def lock_ontology(
    topic: str,
    mission_ontology: Dict[str, Any],
    routed_agents: Optional[List[str]] = None,
    plan: str = "",
) -> Dict[str, Any]:
    """Immutable mission ontology lock after routing — benchmarks, metrics, terminology frozen."""
    card = infer_mission_benchmark_ontology(topic, plan)
    reg_key = _map_card_to_registry_key(card.get("ontology", ""))
    mission_ont = dict(mission_ontology)
    try:
        from precision_stabilization import enrich_ontology_lock, infer_mission_native_ontology

        native = infer_mission_native_ontology(topic, mission_ontology, plan=plan)
        if native.get("broad_fallback_forbidden") and native.get("registry_key"):
            reg_key = str(native["registry_key"])
        mission_ont["_mission_native_registry"] = reg_key
        mission_ont["mission_native_ontology"] = native.get("mission_native_ontology", "")
    except ImportError:
        native = {}
    reg = BENCHMARK_REGISTRY.get(reg_key, {})
    lock_stub = {
        "registry_key": reg_key,
        "benchmark_card": card,
        "mission_ontology": mission_ont,
        "mission_native": native,
    }
    try:
        from precision_stabilization import enrich_ontology_lock

        lock_stub = enrich_ontology_lock(topic, lock_stub, plan=plan)
        bench_route = lock_stub.get("benchmark_routing") or route_benchmarks_for_ontology(lock_stub)
        reg_key = str(lock_stub.get("registry_key", reg_key))
        try:
            from zero_flaw_governance import (
                true_ontology_native_collapse_engine,
                zero_flaw_enabled,
            )

            if zero_flaw_enabled():
                hp = true_ontology_native_collapse_engine(lock_stub, topic=topic, plan=plan)
                lock_stub.update(hp)
                reg_key = str(hp.get("registry_key", reg_key))
            else:
                from strong_scoring_governance import high_precision_ontology_collapse, strong_scoring_enabled

                if strong_scoring_enabled():
                    hp = high_precision_ontology_collapse(lock_stub, topic=topic, plan=plan)
                    lock_stub.update(hp)
                    reg_key = str(hp.get("registry_key", reg_key))
        except ImportError:
            pass
    except ImportError:
        bench_route = route_benchmarks_for_ontology(lock_stub)
    return {
        "locked": True,
        "immutable": True,
        "topic_excerpt": (topic or "")[:500],
        "mission_ontology": mission_ont,
        "mission_native": native,
        "mission_native_ontology": native.get("mission_native_ontology", ""),
        "benchmark_card": card,
        "registry_key": reg_key,
        "benchmark_routing": bench_route,
        "allowed_datasets": list(bench_route.get("datasets") or []),
        "allowed_metrics": list(bench_route.get("metrics") or []),
        "allowed_methodologies": list(card.get("mandatory_baselines") or [])[:6],
        "forbidden_cross_domain": list(bench_route.get("forbidden") or []),
        "forbidden_retrieval": bool(mission_ontology.get("forbid_retrieval_baselines")),
        "routed_agents": list(routed_agents or []),
        "ontology_precision": float(lock_stub.get("ontology_precision", 0)),
        "forecasting_mission": bool(mission_ontology.get("forecasting_mission")),
        "rl_allowed": not bool(mission_ontology.get("forbid_rl_by_default", True)),
        "reasoning_style": "deployment-realistic benchmark-native empirical",
    }


def _map_card_to_registry_key(card_ontology: str) -> str:
    mapping = {
        "geophysical_forecasting": "forecasting",
        "semantic_segmentation": "vision_segmentation",
        "segmentation": "vision_segmentation",
        "object_detection": "vision_detection",
        "nlp_language_modeling": "nlp_understanding",
        "information_retrieval": "information_retrieval",
        "intrusion_detection_classification": "intrusion_detection",
        "rl_sequential_decision": "reinforcement_learning",
        "edge_systems_ml": "edge_systems",
        "anti_spoofing_biometrics": "biometric_spoofing",
        "biometric_attendance_ai": "biometric_attendance",
        "face_recognition_security_systems": "face_recognition",
    }
    return mapping.get(card_ontology, card_ontology if card_ontology in BENCHMARK_REGISTRY else "general_ml")


def _ontology_compatible(ontology: str, registry_key: str) -> bool:
    if ontology == registry_key:
        return True
    compat = {
        "forecasting": {"forecasting", "geophysical_forecasting"},
        "vision_segmentation": {"vision_segmentation", "semantic_segmentation", "segmentation"},
        "vision_detection": {"vision_detection", "object_detection"},
        "intrusion_detection": {"intrusion_detection", "intrusion_detection_classification"},
        "nlp_understanding": {"nlp_understanding", "nlp_language_modeling"},
        "face_recognition": {"face_recognition", "face_recognition_security_systems", "biometric_attendance"},
        "biometric_attendance": {"biometric_attendance", "face_recognition", "biometric_attendance_ai"},
        "biometric_spoofing": {"biometric_spoofing", "anti_spoofing_biometrics", "face_recognition"},
    }
    allowed = compat.get(registry_key, {registry_key, "general_ml"})
    return ontology in allowed


def stable_ontology_collapse(
    qipsr_analysis: Dict[str, Any],
    ontology_lock: Dict[str, Any],
    *,
    rl_gate: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Stable collapse: filter incompatible ontologies, decoherence low-confidence branches,
    single dominant ontology aligned to mission lock.
    """
    mission_ont = ontology_lock.get("mission_ontology") or {}
    benchmark_card = ontology_lock.get("benchmark_card") or {}
    registry_key = str(ontology_lock.get("registry_key", "general_ml"))
    mission_conf = float(
        (ontology_lock.get("mission_native") or {}).get("mission_native_confidence", 0.55)
    )
    infl = qipsr_analysis.get("hypothesis_influence") or []
    alts = qipsr_analysis.get("alternative_hypotheses") or []
    branches: List[SemanticBranch] = []

    for i, row in enumerate(infl):
        text = str(row.get("text", ""))
        prob = float(row.get("probability") or 0.1)
        ont, o_conf = _infer_branch_ontology(text, mission_ont)
        b_conf = _benchmark_confidence(ont, benchmark_card)
        m_conf = min(1.0, prob + float(row.get("query_similarity") or 0) * 0.3)
        br = SemanticBranch(
            branch_id=f"h{i}",
            text=text,
            probability=prob,
            ontology=ont,
            ontology_confidence=o_conf,
            benchmark_confidence=b_conf,
            methodology_confidence=m_conf,
            mission_confidence=mission_conf,
        )
        br.update_composite()
        branches.append(br)

    for j, alt in enumerate(alts):
        text = str(alt.get("text", ""))
        prob = float(alt.get("probability") or 0.05)
        ont, o_conf = _infer_branch_ontology(text, mission_ont)
        br = SemanticBranch(
            branch_id=f"a{j}",
            text=text,
            probability=prob,
            ontology=ont,
            ontology_confidence=o_conf,
            benchmark_confidence=_benchmark_confidence(ont, benchmark_card),
            methodology_confidence=prob,
            mission_confidence=mission_conf,
        )
        br.update_composite()
        branches.append(br)

    if not branches:
        br = SemanticBranch(
            branch_id="mission",
            text=str(ontology_lock.get("topic_excerpt", "")),
            probability=1.0,
            ontology=registry_key,
            ontology_confidence=0.75,
            benchmark_confidence=0.75,
            methodology_confidence=0.65,
            mission_confidence=mission_conf,
        )
        br.update_composite()
        branches.append(br)

    # Phase 1: ontology_filtering — suppress cross-domain interference
    rg = rl_gate or {}
    rl_ok = bool(rg.get("rl_required")) and bool(rg.get("literature_justified", rg.get("rl_required")))
    filtered_count = 0
    for br in branches:
        if br.ontology == "reinforcement_learning" and not rl_ok:
            br.suppressed = True
            br.suppression_reason = "rl_not_mission_central"
            br.composite_confidence = 0.0
            filtered_count += 1
        elif br.ontology == "forecasting" and mission_ont.get("forbid_forecast_templates"):
            br.suppressed = True
            br.suppression_reason = "forecast_on_non_forecast_mission"
            br.composite_confidence = 0.0
            filtered_count += 1
        elif br.ontology == "information_retrieval" and mission_ont.get("forbid_retrieval_baselines"):
            br.suppressed = True
            br.suppression_reason = "retrieval_contamination"
            br.composite_confidence = 0.0
            filtered_count += 1
        elif not _ontology_compatible(br.ontology, registry_key) and br.composite_confidence < 0.45:
            br.suppressed = True
            br.suppression_reason = "cross_domain_ontology_interference"
            br.composite_confidence = 0.0
            filtered_count += 1

    trajectory_meta: Dict[str, Any] = {}
    try:
        from precision_stabilization import (
            precision_stabilization_enabled,
            trajectory_dominance_controller,
        )

        if precision_stabilization_enabled():
            branches, trajectory_meta = trajectory_dominance_controller(branches, ontology_lock)
            filtered_count += int(trajectory_meta.get("suppressed_weak", 0) or 0)
    except ImportError:
        pass

    # Phase 2: confidence_weighting + semantic_decoherence
    thr = collapse_confidence_threshold()
    survivors = [b for b in branches if not b.suppressed and b.composite_confidence >= thr]
    if not survivors:
        survivors = sorted(
            [b for b in branches if not b.suppressed],
            key=lambda b: b.composite_confidence,
            reverse=True,
        )[:1] or sorted(branches, key=lambda b: b.composite_confidence, reverse=True)[:1]

    total_p = sum(b.probability for b in survivors) or 1.0
    for b in survivors:
        b.probability = round(b.probability / total_p, 4)

    # Phase 3: stable_ontology_collapse
    ont_weights: Dict[str, float] = {}
    for b in survivors:
        ont_weights[b.ontology] = ont_weights.get(b.ontology, 0.0) + b.probability * b.composite_confidence
    sorted_ont = sorted(ont_weights.items(), key=lambda kv: -kv[1])
    collapsed_ontology = sorted_ont[0][0] if sorted_ont else registry_key
    semantic_instability = False
    if len(sorted_ont) >= 2:
        margin = sorted_ont[0][1] - sorted_ont[1][1]
        if margin < float(os.getenv("ORION_SEMANTIC_COLLAPSE_MARGIN", "0.12")):
            semantic_instability = True

    # Mission lock overrides latent preferences
    if not _ontology_compatible(collapsed_ontology, registry_key):
        collapsed_ontology = registry_key

    mission_native_label = str(ontology_lock.get("mission_native_ontology") or "")
    if mission_native_label and registry_key != "general_ml":
        collapsed_ontology = registry_key

    dominant = max(survivors, key=lambda b: b.probability * b.composite_confidence)
    dominant.synthesis_confidence = round(
        min(1.0, max(dominant.synthesis_confidence, mission_conf * 0.72)), 4
    )
    suppressed = [b for b in branches if b.suppressed or b not in survivors]

    bench_route = route_benchmarks_for_ontology(ontology_lock)

    coherence: Dict[str, Any] = {}
    confidence_gen: Dict[str, Any] = {}
    try:
        from precision_stabilization import (
            confidence_stabilized_generation,
            precision_stabilization_enabled,
            semantic_coherence_enforcer,
        )

        if precision_stabilization_enabled():
            collapse_stub = {
                "collapsed_ontology": collapsed_ontology,
                "collapse_confidence": round(dominant.composite_confidence, 4),
                "synthesis_confidence": round(dominant.synthesis_confidence, 4),
                "semantic_instability": semantic_instability,
                "survivors": [
                    {
                        "id": b.branch_id,
                        "ontology": b.ontology,
                        "probability": b.probability,
                        "ontology_confidence": b.ontology_confidence,
                        "benchmark_confidence": b.benchmark_confidence,
                        "methodology_confidence": b.methodology_confidence,
                        "synthesis_confidence": b.synthesis_confidence,
                        "composite_confidence": b.composite_confidence,
                    }
                    for b in survivors[:6]
                ],
            }
            coherence = semantic_coherence_enforcer(
                str(ontology_lock.get("topic_excerpt", "")),
                ontology_lock,
                collapse_stub,
            )
            confidence_gen = confidence_stabilized_generation(collapse_stub, coherence)
            if not coherence.get("coherence_ok", True):
                semantic_instability = True
    except ImportError:
        pass

    out: Dict[str, Any] = {
        "phase": "stable_collapsed",
        "pipeline": [
            "semantic_superposition",
            "ontology_filtering",
            "trajectory_dominance_control",
            "confidence_weighting",
            "semantic_decoherence",
            "stable_ontology_collapse",
            "semantic_coherence_enforcer",
            "confidence_stabilized_generation",
        ],
        "collapsed_ontology": collapsed_ontology,
        "mission_native_ontology": mission_native_label or collapsed_ontology,
        "locked_registry_key": registry_key,
        "dominant_interpretation": dominant.text[:300],
        "collapse_confidence": round(dominant.composite_confidence, 4),
        "synthesis_confidence": round(dominant.synthesis_confidence, 4),
        "semantic_instability": semantic_instability,
        "ontology_filtered_count": filtered_count,
        "survivor_count": len(survivors),
        "suppressed_count": len(suppressed),
        "survivors": [
            {
                "id": b.branch_id,
                "ontology": b.ontology,
                "probability": b.probability,
                "ontology_confidence": b.ontology_confidence,
                "benchmark_confidence": b.benchmark_confidence,
                "methodology_confidence": b.methodology_confidence,
                "synthesis_confidence": b.synthesis_confidence,
                "composite_confidence": b.composite_confidence,
                "text": b.text[:120],
            }
            for b in survivors[:6]
        ],
        "allowed_benchmarks": bench_route.get("datasets", []),
        "allowed_metrics": bench_route.get("metrics", []),
        "forbidden_patterns": bench_route.get("forbidden", []),
        "benchmark_routing": bench_route,
        "trajectory_dominance": trajectory_meta,
        "semantic_coherence": coherence,
        "confidence_stabilized": confidence_gen,
        "synthesis_authority": confidence_gen.get("synthesis_authority"),
        "mission_confidence": round(mission_conf, 4),
        "methodology_native_ontology": str(
            ontology_lock.get("mission_native_ontology")
            or (ontology_lock.get("mission_native") or {}).get("methodology_native_ontology", "")
        ),
    }
    try:
        from zero_flaw_governance import apply_zero_flaw_to_semantic_collapse, zero_flaw_enabled

        if zero_flaw_enabled():
            out = apply_zero_flaw_to_semantic_collapse(
                out,
                ontology_lock,
                topic=str(ontology_lock.get("topic_excerpt", "")),
                qipsr_analysis=qipsr_analysis,
            )
        else:
            from strong_scoring_governance import (
                apply_strong_scoring_to_semantic_collapse,
                strong_scoring_enabled,
            )

            if strong_scoring_enabled():
                out = apply_strong_scoring_to_semantic_collapse(
                    out,
                    ontology_lock,
                    topic=str(ontology_lock.get("topic_excerpt", "")),
                    qipsr_analysis=qipsr_analysis,
                )
    except ImportError:
        pass
    except Exception:
        pass
    return out


def controlled_semantic_collapse(
    qipsr_analysis: Dict[str, Any],
    ontology_lock: Dict[str, Any],
    *,
    rl_gate: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Alias for stable_ontology_collapse (backward compatible)."""
    return stable_ontology_collapse(qipsr_analysis, ontology_lock, rl_gate=rl_gate)


def purge_cross_domain_memory(memory_context: str, ontology_lock: Dict[str, Any]) -> str:
    """Strip planner traces and residues incompatible with locked mission ontology."""
    if not vstrict_lite_enabled():
        return memory_context or ""
    text = memory_context or ""
    if not text.strip():
        return ""
    lock = ontology_lock.get("mission_ontology") or {}
    lines = text.splitlines()
    kept: List[str] = []
    drop_patterns: List[str] = []
    if lock.get("forbid_forecast_templates"):
        drop_patterns.extend([r"psh", r"diebold", r"horizon superiority", r"persistence superiority"])
    if lock.get("forbid_rl_by_default"):
        drop_patterns.extend([r"\bppo\b", r"policy gradient", r"\bdqn\b", r"mdp formalization"])
    if lock.get("forbid_retrieval_baselines"):
        drop_patterns.extend([r"\bbm25\b", r"\bdpr\b", r"\bndcg\b", r"recall@"])
    for line in lines:
        low = line.lower()
        if any(re.search(p, low) for p in drop_patterns):
            continue
        kept.append(line)
    out = "\n".join(kept).strip()
    return out[: int(os.getenv("ORION_MEMORY_PURGE_MAX_CHARS", "2000"))]


def preventive_validate(
    *,
    topic: str,
    ranked_refs: List[Any],
    ontology_lock: Dict[str, Any],
    semantic_collapse: Dict[str, Any],
    rl_gate: Optional[Dict[str, Any]] = None,
    plan: str = "",
) -> Dict[str, Any]:
    """validate → constrain → generate (preventive, not reactive)."""
    from governance_enforcement import run_preventive_gate
    from validator_authority import detect_generator_validator_mismatch

    base = run_preventive_gate(
        topic=topic,
        ranked_refs=ranked_refs,
        rl_gate=rl_gate,
        mission_ontology=ontology_lock.get("mission_ontology"),
    )
    failures = list(base.get("failures") or [])
    checks = dict(base.get("checks") or {})

    checks["semantic_collapse_ok"] = int(semantic_collapse.get("survivor_count") or 0) >= 1
    if not checks["semantic_collapse_ok"]:
        failures.append("semantic_collapse_empty")

    if semantic_collapse.get("semantic_instability"):
        checks["semantic_stability"] = False
        if os.getenv("ORION_HALT_ON_SEMANTIC_INSTABILITY", "true").strip().lower() in {
            "1",
            "true",
            "yes",
            "on",
        }:
            failures.append("semantic_instability")
    else:
        checks["semantic_stability"] = True

    collapse_conf = float(semantic_collapse.get("collapse_confidence") or 0)
    checks["collapse_confidence_floor"] = collapse_conf >= collapse_confidence_threshold()
    if not checks["collapse_confidence_floor"]:
        failures.append("semantic_confidence_below_threshold_advisory")

    checks["ontology_lock_active"] = bool(ontology_lock.get("locked"))
    reg_key = str(ontology_lock.get("registry_key", ""))
    collapsed = str(semantic_collapse.get("collapsed_ontology", ""))
    checks["collapse_matches_mission"] = _ontology_compatible(collapsed, reg_key) or reg_key == "general_ml"
    if not checks["collapse_matches_mission"]:
        failures.append("ontology_collapse_mission_mismatch")

    checks["benchmark_routing_native"] = (
        (semantic_collapse.get("benchmark_routing") or {}).get("routing") == "ontology_native"
    )

    mission = ontology_lock.get("mission_ontology") or {}
    if plan:
        mismatch = detect_generator_validator_mismatch(
            plan,
            rl_required=bool((rl_gate or {}).get("rl_required")),
            control_required=bool((rl_gate or {}).get("control_required")),
        )
        checks["plan_validator_clean"] = not mismatch.get("mismatch")
        if not checks["plan_validator_clean"]:
            failures.append("generator_validator_mismatch_rl_or_control")
        leaks = detect_retrieval_contamination(plan, ontology_lock)
        if leaks:
            checks["retrieval_isolation"] = False
            failures.append("retrieval_contamination_in_plan")
        else:
            checks["retrieval_isolation"] = True
        if detect_template_residue(plan):
            checks["no_template_residue"] = False
        else:
            checks["no_template_residue"] = True
    else:
        checks["retrieval_isolation"] = len(detect_retrieval_contamination(topic, ontology_lock)) == 0

    if reg_key in BENCHMARK_REGISTRY and plan:
        reg = BENCHMARK_REGISTRY[reg_key]
        for forbidden in reg.get("forbidden", []):
            if forbidden.lower() in plan.lower():
                checks["benchmark_native_plan"] = False
                failures.append(f"benchmark_forbidden_leak:{forbidden[:40]}")
                break
        else:
            checks["benchmark_native_plan"] = True

    # Methodology consistency: ranked refs should not all be one generic label
    if ranked_refs:
        families = {str(r.get("methodology_family", "")) for r in ranked_refs if isinstance(r, dict)}
        checks["methodology_diversity"] = len(families) >= 1
        if mission.get("forbid_retrieval_baselines"):
            bad = sum(
                1
                for r in ranked_refs
                if isinstance(r, dict)
                and detect_retrieval_contamination(
                    f"{r.get('title', '')} {r.get('methodology', '')}", ontology_lock
                )
            )
            checks["literature_retrieval_clean"] = bad == 0
            if bad:
                failures.append("retrieval_contamination_detected")

    try:
        from precision_stabilization import precision_stabilization_enabled, pre_synthesis_preventive_gate

        if precision_stabilization_enabled():
            pre = pre_synthesis_preventive_gate(
                topic=topic,
                ontology_lock=ontology_lock,
                semantic_collapse=semantic_collapse,
                coherence=semantic_collapse.get("semantic_coherence") or {},
                confidence=semantic_collapse.get("confidence_stabilized") or {},
                ranked_refs=ranked_refs,
                plan=plan,
            )
            for f in pre.get("failures") or []:
                if f not in failures:
                    failures.append(f)
            checks.update(pre.get("checks") or {})
    except ImportError:
        pass

    if plan and detect_template_residue(plan):
        if "template_boilerplate_detected" not in failures:
            failures.append("template_boilerplate_detected")

    critical, advisory = classify_gate_failures(failures)
    if precision_governance_mode():
        if "insufficient_ranked_literature" in critical and not halt_on_low_refs():
            critical = [c for c in critical if c != "insufficient_ranked_literature"]
            if "insufficient_ranked_literature" not in advisory:
                advisory.append("insufficient_ranked_literature")

    return {
        "all_passed": len(critical) == 0,
        "checks": checks,
        "failures": failures,
        "critical_failures": critical,
        "advisory_failures": advisory,
        "phase": "preventive_final_stabilization",
        "collapsed_ontology": collapsed,
        "precision_mode": precision_governance_mode(),
    }


def synthesis_blocked(
    preventive_gate: Optional[Dict[str, Any]],
    trust_gate: Optional[Dict[str, Any]],
    *,
    plan_validator_report: Optional[Dict[str, Any]] = None,
    semantic_collapse: Optional[Dict[str, Any]] = None,
) -> Tuple[bool, str]:
    """Non-bypassable block on critical ontology corruption only (precision mode)."""
    from governance_enforcement import critical_failures, governor_should_halt

    try:
        from zero_flaw_governance import synthesis_blocked_zero_flaw, zero_flaw_enabled

        if zero_flaw_enabled():
            return synthesis_blocked_zero_flaw(
                preventive_gate,
                trust_gate,
                plan_validator_report=plan_validator_report,
                semantic_collapse=semantic_collapse,
            )
    except ImportError:
        pass

    if semantic_collapse and semantic_collapse.get("semantic_instability"):
        if os.getenv("ORION_HALT_ON_SEMANTIC_INSTABILITY", "true").strip().lower() in {
            "1",
            "true",
            "yes",
            "on",
        }:
            return True, "semantic_instability"

    if preventive_mode_enabled() and preventive_gate:
        crit = list(preventive_gate.get("critical_failures") or [])
        if not crit and not preventive_gate.get("all_passed", True):
            crit, _ = classify_gate_failures(preventive_gate.get("failures"))
        if crit:
            return True, f"preventive_critical:{','.join(crit[:5])}"

    if trust_gate and governor_should_halt(trust_gate):
        return True, "trust_gate_critical_failure"

    if halt_on_validator_mismatch() and plan_validator_report and plan_validator_report.get("mismatch"):
        return True, "validator_authority_mismatch"

    if trust_gate and not trust_gate.get("all_passed", True):
        fails = critical_failures(trust_gate.get("failures"))
        if fails and not precision_governance_mode():
            return True, f"trust_gate_failures:{','.join(fails[:5])}"
        if fails and os.getenv("ORION_HALT_ON_TRUST_GATE_FAILURE", "false").strip().lower() in {
            "1",
            "true",
            "yes",
            "on",
        }:
            return True, f"trust_gate_failures:{','.join(fails[:5])}"

    return False, ""


def ontology_conflict_rollback(
    plan: str,
    ontology_lock: Dict[str, Any],
    semantic_collapse: Dict[str, Any],
    *,
    rl_gate: Optional[Dict[str, Any]] = None,
) -> Tuple[str, Dict[str, Any]]:
    """Purge contaminated branches and re-apply ontology-native constraints."""
    from governance_enforcement import enforce_governance_on_text

    cleaned, report = enforce_governance_on_text(
        plan or "",
        topic=str(ontology_lock.get("topic_excerpt", "")),
        rl_required=bool((rl_gate or {}).get("rl_required")),
        control_required=False,
        ontology=ontology_lock.get("mission_ontology"),
    )
    prefix = collapse_prompt_block(ontology_lock, semantic_collapse)
    prefix += (
        "[ONTOLOGY CONFLICT ROLLBACK]\n"
        "Incompatible semantic branches were suppressed. "
        "Regenerate using ONLY locked benchmarks and mission ontology.\n\n"
    )
    return prefix + cleaned, report


def collapse_prompt_block(
    ontology_lock: Dict[str, Any],
    semantic_collapse: Dict[str, Any],
) -> str:
    """Inject into agent context — mission ontology overrides generator priors."""
    if not vstrict_lite_enabled():
        return ""
    bench = semantic_collapse.get("benchmark_routing") or route_benchmarks_for_ontology(ontology_lock)
    forbidden = list(bench.get("forbidden") or ontology_lock.get("forbidden_cross_domain") or [])[:6]
    return (
        "[ORION FINAL STABILIZATION — STABLE ONTOLOGY COLLAPSE (BINDING)]\n"
        f"Locked ontology: {ontology_lock.get('registry_key')} (immutable)\n"
        f"Collapsed ontology: {semantic_collapse.get('collapsed_ontology')}\n"
        f"Collapse confidence: {semantic_collapse.get('collapse_confidence')} | "
        f"synthesis confidence: {semantic_collapse.get('synthesis_confidence')}\n"
        f"Dominant reading: {str(semantic_collapse.get('dominant_interpretation', ''))[:200]}\n"
        f"Ontology-native benchmarks: {', '.join(bench.get('datasets') or [])[:8]}\n"
        f"Native metrics: {', '.join(bench.get('metrics') or [])[:8]}\n"
        f"Survivors: {semantic_collapse.get('survivor_count')} | "
        f"filtered: {semantic_collapse.get('ontology_filtered_count', 0)} | "
        f"suppressed: {semantic_collapse.get('suppressed_count')}\n"
        f"FORBIDDEN cross-domain: {', '.join(forbidden)}\n"
        "STRICTLY FORBIDDEN: BM25/DPR/rerankers/MRR/nDCG on non-retrieval missions; "
        "forecast templates on non-forecast missions; unresolved multi-ontology synthesis.\n"
        "Allow operational realism and robustness exploration within locked ontology.\n\n"
    )


def bounded_reflection_allowed(reflection_round: int, alignment: float) -> bool:
    max_depth = int(os.getenv("ORION_MAX_REFLECTION_DEPTH", "1"))
    if reflection_round >= max_depth:
        return False
    if alignment >= float(os.getenv("ORION_REFLECTION_SKIP_ALIGNMENT", "0.88")):
        return False
    return True


def format_collapse_signal(semantic_collapse: Dict[str, Any]) -> str:
    return (
        "Semantic collapse (final stabilization):\n"
        f"- collapsed_ontology: {semantic_collapse.get('collapsed_ontology')}\n"
        f"- locked_registry: {semantic_collapse.get('locked_registry_key')}\n"
        f"- collapse_confidence: {semantic_collapse.get('collapse_confidence')}\n"
        f"- synthesis_confidence: {semantic_collapse.get('synthesis_confidence')}\n"
        f"- semantic_instability: {semantic_collapse.get('semantic_instability')}\n"
        f"- survivors: {semantic_collapse.get('survivor_count')} | "
        f"suppressed: {semantic_collapse.get('suppressed_count')}\n"
    )
