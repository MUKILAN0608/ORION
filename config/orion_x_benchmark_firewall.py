"""
ORION X — Hard benchmark firewall (non-bypassable when zero-contamination mode is on).
Classify mission benchmark family → whitelist native metrics → block cross-family inheritance.
"""

from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional, Set, Tuple

from config.orion_x_domain_registry import UNRESOLVED_DOMAIN, resolve_domain_family

BenchmarkFamily = str  # computer_vision | retrieval | forecasting | medical_segmentation | general_ml

_FAMILY_LOCK_ALIASES: Dict[str, Tuple[str, ...]] = {
    "quantum_ml": (
        "quantum_ml",
        "quantum_machine_learning",
        "quantum_computing_ml",
        "quantum_pattern_recognition",
    ),
    "swarm_robotics": ("swarm_robotics", "multi_agent_robotics", "marl_swarm"),
    "robotics": ("robotics", "autonomous_robotics", "robot_control"),
    "medical_imaging": ("medical_imaging", "medical_segmentation", "radiology_ai"),
    "face_recognition": ("face_recognition", "face_recognition_security_systems"),
    "biometric_attendance": ("biometric_attendance", "biometric_attendance_ai"),
    "biometric_spoofing": ("biometric_spoofing", "anti_spoofing_biometrics"),
    "industrial_phm": ("industrial_phm", "industrial_ai", "predictive_maintenance"),
    "cybersecurity": ("cybersecurity", "intrusion_detection", "network_security"),
    "federated_ml": ("federated_ml", "privacy_preserving_ml"),
    "financial_fraud": ("financial_fraud", "fraud_detection", "aml"),
    "graph_financial_risk": ("graph_financial_risk", "systemic_risk_graph"),
    "bioinformatics": ("bioinformatics", "genomics_ai", "proteomics_ai"),
    "astronomy": ("astronomy", "astroinformatics"),
    "nlp": ("nlp", "nlp_understanding", "language_modeling"),
    "computer_vision": ("computer_vision", "vision_detection", "vision_segmentation"),
    "audio_sensing": ("audio_sensing", "acoustic_ai"),
    "networking": ("networking", "network_optimization"),
    "edge_ai": ("edge_ai", "edge_systems", "systems_inference_benchmark"),
    "reinforcement_learning": ("reinforcement_learning", "rl_sequential_decision"),
    "materials_science": ("materials_science", "materials_ai"),
    "scientific_computing": ("scientific_computing", "numerical_simulation_ai"),
    "chemistry": ("chemistry", "computational_chemistry"),
    "physics": ("physics", "scientific_physics"),
    "neuroscience": ("neuroscience", "computational_neuroscience"),
    "climate_systems": ("climate_systems", "climate_ai", "earth_systems_ai"),
    "multimodal_ai": ("multimodal_ai", "multimodal_reasoning"),
    "retrieval": ("retrieval", "information_retrieval"),
    "forecasting": ("forecasting", "geophysical_forecasting"),
}

_TOPIC_FAMILY_MARKERS: Dict[str, Tuple[str, ...]] = {
    "quantum_ml": (
        "quantum machine learning",
        "variational quantum",
        "quantum kernel",
        "qubit",
        "entanglement",
        "nisq",
        "quantum circuit",
        "quantum classifier",
    ),
    "swarm_robotics": (
        "swarm",
        "multi-agent",
        "multi robot",
        "uav swarm",
        "drone fleet",
        "cooperative robotics",
        "mars coordination",
    ),
    "robotics": (
        "robotics",
        "robot navigation",
        "robot control",
        "manipulation",
        "slam",
        "autonomous robot",
    ),
    "medical_imaging": (
        "medical imaging",
        "radiology",
        "mri",
        "ct ",
        "ultrasound",
        "lesion",
        "pathology",
        "histopathology",
        "segmentation",
    ),
    "face_recognition": ("face recognition", "facial recognition", "face verification", "frvt", "arcface", "cosface"),
    "biometric_attendance": ("attendance", "employee check-in", "time attendance", "workforce recognition"),
    "biometric_spoofing": ("anti-spoof", "antispoof", "liveness", "presentation attack", "pad detection", "face spoof"),
    "industrial_phm": (
        "industrial",
        "defect",
        "predictive maintenance",
        "manufacturing",
        "phm",
        "quality inspection",
        "surface anomaly",
    ),
    "cybersecurity": (
        "cybersecurity",
        "intrusion",
        "malware",
        "attack graph",
        "threat",
        "zero-trust",
        "network security",
        "ids",
    ),
    "federated_ml": ("federated", "privacy-preserving", "secure aggregation", "client drift"),
    "graph_financial_risk": (
        "graph financial",
        "systemic risk",
        "inter-bank",
        "contagion",
        "financial graph",
        "credit graph",
    ),
    "financial_fraud": ("fraud", "aml", "transaction", "credit card", "banking", "financial"),
    "bioinformatics": ("genomics", "protein", "rna", "bioinformatics", "molecular", "sequence"),
    "astronomy": ("astronomy", "astronomical", "telescope", "galaxy", "cosmic", "exoplanet"),
    "nlp": ("nlp", "language model", "llm", "translation", "summarization", "text classification", "question answering"),
    "computer_vision": ("computer vision", "image", "video", "object detection", "vision transformer", "visual recognition"),
    "audio_sensing": ("audio", "acoustic", "speech", "sound event", "urban sound"),
    "networking": ("networking", "network traffic", "routing protocol", "congestion control", "5g", "wireless"),
    "edge_ai": ("edge ai", "on-device", "quantization", "latency", "embedded inference", "mobile inference"),
    "reinforcement_learning": ("reinforcement learning", "ppo", "policy gradient", "mujoco", "atari", "mdp"),
    "materials_science": ("materials", "alloy", "crystal", "microstructure", "materials discovery"),
    "scientific_computing": ("scientific computing", "numerical solver", "pde", "simulation", "finite element"),
    "chemistry": ("chemistry", "chemical", "molecule", "reaction prediction", "molecular property"),
    "physics": ("physics", "quantum simulation", "particle", "plasma", "thermodynamics", "physical system"),
    "neuroscience": ("neuroscience", "neural decoding", "brain", "eeg", "fmri", "spike train"),
    "climate_systems": ("climate", "weather", "earth system", "streamflow", "hydrology", "atmospheric"),
    "multimodal_ai": ("multimodal", "vision-language", "audio-visual", "cross-modal", "sensor fusion"),
    "retrieval": ("retrieval", "semantic search", "bm25", "rerank", "dense retrieval", "mrr", "ndcg"),
    "forecasting": ("forecast", "time series", "rolling-origin", "horizon", "pm2.5", "streamflow"),
}

# Cross-family forbidden patterns by target family
_FAMILY_FORBIDDEN: Dict[str, Tuple[re.Pattern, ...]] = {
    "quantum_ml": (
        re.compile(r"\b(iou|miou|map|dice|hausdorff|pixel\s+accuracy)\b", re.I),
        re.compile(r"\b(bm25|dpr|mrr|ndcg|recall@k|bleu|rouge)\b", re.I),
    ),
    "computer_vision": (
        re.compile(r"\b(bm25|dpr|dense\s+passage|colbert|mrr@|ndcg@|recall@k|ms\s+marco|beir)\b", re.I),
        re.compile(r"\bbleu\b|\brouge\b", re.I),
    ),
    "medical_imaging": (
        re.compile(r"\b(bm25|dpr|mrr@|ndcg@|recall@k)\b", re.I),
        re.compile(r"\bbleu\b|\brouge\b", re.I),
    ),
    "face_recognition": (
        re.compile(r"\b(bm25|dpr|mrr@|ndcg@|rmse|bleu|rouge)\b", re.I),
    ),
    "biometric_attendance": (
        re.compile(r"\b(bm25|dpr|mrr@|ndcg@|rmse|bleu|rouge)\b", re.I),
    ),
    "biometric_spoofing": (
        re.compile(r"\b(bm25|dpr|mrr@|ndcg@|rmse|bleu|rouge)\b", re.I),
    ),
    "retrieval": (
        re.compile(r"\b(dice|iou|hausdorff|segmentation\s+map|pixel\s+accuracy)\b", re.I),
    ),
    "forecasting": (
        re.compile(r"\b(bm25|dpr|bleu|rouge|dice|iou|recall@k|mrr@)\b", re.I),
    ),
    "federated_ml": (
        re.compile(r"\b(bm25|dpr|bleu|rouge|dice|iou)\b", re.I),
    ),
    "audio_sensing": (
        re.compile(r"\b(bm25|dpr|bleu|rouge|dice|iou|recall@k)\b", re.I),
    ),
    "industrial_phm": (
        re.compile(r"\b(bm25|dpr|bleu|rouge|mrr@)\b", re.I),
    ),
    "financial_fraud": (
        re.compile(r"\b(bm25|dpr|bleu|rouge|dice|iou|hausdorff|recall@k|mrr@|ndcg@)\b", re.I),
    ),
    "graph_financial_risk": (
        re.compile(r"\b(bm25|dpr|bleu|rouge|dice|iou|segmentation)\b", re.I),
    ),
    "cybersecurity": (
        re.compile(r"\b(dice|iou|hausdorff|mrr@|ndcg@|bleu|rouge)\b", re.I),
    ),
    "robotics": (
        re.compile(r"\b(bm25|dpr|mrr@|ndcg@|bleu|rouge|dice|iou)\b", re.I),
    ),
    "swarm_robotics": (
        re.compile(r"\b(dice|iou|hausdorff|bleu|rouge|bm25|dpr)\b", re.I),
    ),
    "nlp": (
        re.compile(r"\b(iou|miou|dice|hausdorff|map as primary)\b", re.I),
    ),
    "edge_ai": (
        re.compile(r"\b(bleu|rouge|dice|iou|mrr@|ndcg@)\b", re.I),
    ),
    "reinforcement_learning": (
        re.compile(r"\b(dice|iou|bleu|rouge|mrr@|ndcg@)\b", re.I),
    ),
    "bioinformatics": (
        re.compile(r"\b(iou|dice|mrr@|ndcg@|bleu|rouge)\b", re.I),
    ),
    "astronomy": (
        re.compile(r"\b(bm25|dpr|bleu|rouge|dice|iou)\b", re.I),
    ),
    "materials_science": (
        re.compile(r"\b(bm25|dpr|bleu|rouge|dice|iou|mrr@|ndcg@)\b", re.I),
    ),
    "scientific_computing": (
        re.compile(r"\b(bm25|dpr|bleu|rouge|dice|iou|mrr@|ndcg@)\b", re.I),
    ),
    "chemistry": (
        re.compile(r"\b(bm25|dpr|bleu|rouge|dice|iou|mrr@|ndcg@)\b", re.I),
    ),
    "physics": (
        re.compile(r"\b(bm25|dpr|bleu|rouge|dice|iou|mrr@|ndcg@)\b", re.I),
    ),
    "neuroscience": (
        re.compile(r"\b(bm25|dpr|bleu|rouge|dice|iou|mrr@|ndcg@)\b", re.I),
    ),
    "climate_systems": (
        re.compile(r"\b(bm25|dpr|bleu|rouge|dice|iou|mrr@|ndcg@)\b", re.I),
    ),
    "multimodal_ai": (
        re.compile(r"\b(mrr@|ndcg@|bm25|dpr)\b", re.I),
    ),
    "networking": (
        re.compile(r"\b(dice|iou|bleu|rouge|mrr@|ndcg@)\b", re.I),
    ),
}

# Native metric hints per family (audit advisory)
_FAMILY_NATIVE_HINTS: Dict[str, Tuple[str, ...]] = {
    "financial_fraud": ("auroc", "pr-auc", "f1", "mcc", "fraud recall", "false-positive", "calibration"),
    "graph_financial_risk": ("auroc", "pr-auc", "contagion", "systemic risk", "graph drift", "volatility"),
}

_RETRIEVAL_MARKERS = re.compile(
    r"\b(bm25|dpr|dense\s+retriev|rerank|mrr|ndcg|recall@k|colbert|cross-encoder)\b",
    re.I,
)
_FORECAST_MARKERS = re.compile(
    r"\b(era5|rolling[- ]?origin|persistence\s+baseline|streamflow|mape|smape|horizon\s+\d+)\b",
    re.I,
)
_RL_MARKERS = re.compile(r"\b(ppo|sac|td3|maddpg|policy\s+gradient|markov\s+decision)\b", re.I)

_DEPLOYMENT_FAMILY_FORBIDDEN: Dict[str, Tuple[re.Pattern, ...]] = {
    "clinical_decision_support": (
        re.compile(r"\b(base station|spectrum allocation|handoff optimization|packet loss|qos)\b", re.I),
    ),
    "ran_core_and_edge_telecom_operations": (
        re.compile(r"\b(lesion|radiology|pathology|patient cohort|dice|hausdorff)\b", re.I),
    ),
    "field_and_agri_operations": (
        re.compile(r"\b(radiology|pathology|bm25|quantum fidelity|telecom handoff)\b", re.I),
    ),
    "quantum_hybrid_lab": (
        re.compile(r"\b(drone coordination|edge routing|agricultural forecasting|lesion segmentation)\b", re.I),
    ),
    "security_operations": (
        re.compile(r"\b(crop yield|soil health|pathology workflow|scaffold shift)\b", re.I),
    ),
}

_GENERIC_METHODOLOGY = re.compile(
    r"(?:finalize\s+(?:the\s+)?dataset|collect\s+(?:the\s+)?dataset|prepare\s+dataset|"
    r"train\s+(?:the\s+)?model|run\s+training|validate\s+(?:the\s+)?model|run\s+baselines?|"
    r"implement\s+baselines?|package\s+artifacts?|deploy\s+(?:the\s+)?model|deploy\s+(?:the\s+)?system)\b",
    re.I,
)


def zero_contamination_hard_fail_enabled() -> bool:
    val = os.getenv("ORION_ZERO_CONTAMINATION_HARD_FAIL", "").strip().lower()
    if val in {"0", "false", "no", "off"}:
        return False
    if val in {"1", "true", "yes", "on"}:
        return True
    return os.getenv("ORION_X_ZERO_CONTAMINATION", "true").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    } or os.getenv("ORION_X_ENTERPRISE_CORE", "true").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def classify_benchmark_family(
    topic: str,
    ontology_lock: Optional[Dict[str, Any]] = None,
) -> BenchmarkFamily:
    return resolve_domain_family(topic, ontology_lock)


def _card_forbidden_patterns(topic: str, ontology_lock: Optional[Dict[str, Any]] = None) -> List[re.Pattern]:
    lock = ontology_lock or {}
    card = (lock.get("benchmark_card") or {}) if isinstance(lock, dict) else {}
    if not card:
        try:
            from benchmark_lineage import infer_mission_benchmark_ontology

            card = infer_mission_benchmark_ontology(topic)
        except Exception:
            card = {}
    patterns: List[re.Pattern] = []
    for token in card.get("forbidden_inheritance") or []:
        text = str(token or "").strip()
        if not text:
            continue
        escaped = re.escape(text)
        if re.match(r"^[A-Za-z0-9_@+\-./ ]+$", text):
            escaped = escaped.replace(r"\ ", r"\s+")
        patterns.append(re.compile(rf"\b{escaped}\b", re.I))
    return patterns


def audit_benchmark_firewall(
    text: str,
    topic: str,
    ontology_lock: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Hard benchmark firewall audit on plan/report/evaluation text."""
    violations: List[str] = []
    family = classify_benchmark_family(topic, ontology_lock)
    mission = (ontology_lock or {}).get("mission_ontology") or {}
    graph = ((ontology_lock or {}).get("immutable_ontology_graph") or {}) if isinstance(ontology_lock, dict) else {}
    deployment_family = str(
        ((graph.get("deployment_family_lock") or {}).get("family"))
        or ((graph.get("deployment_lineage") or {}).get("environment"))
        or ""
    ).strip()
    blob = text or ""

    generic_phrases = detect_generic_benchmark_phrases(blob)
    if generic_phrases:
        violations.append(f"benchmark_firewall:generic_template:{generic_phrases[0][:36]}")

    for pat in _FAMILY_FORBIDDEN.get(family, ()):
        if pat.search(blob):
            violations.append(f"benchmark_firewall:cross_family_metric_in_{family}")
            break

    for pat in _card_forbidden_patterns(topic, ontology_lock):
        if pat.search(blob):
            violations.append(f"benchmark_firewall:forbidden_metric_in_{family}")
            break

    if _RETRIEVAL_MARKERS.search(blob) and family != "retrieval":
        if not mission.get("retrieval_mission"):
            violations.append("retrieval_template:metrics_outside_ir_mission")

    if _FORECAST_MARKERS.search(blob) and family != "forecasting":
        if not mission.get("forecasting"):
            violations.append("forecast_template:leakage_in_non_forecast_mission")

    if family == UNRESOLVED_DOMAIN:
        violations.append("benchmark_firewall:unresolved_domain_family")

    if _RL_MARKERS.search(blob) and not mission.get("reinforcement_learning"):
        violations.append("rl_template:formalism_without_rl_mission")

    if family == "forecasting" and re.search(r"\b(dice|iou|f1\s+score)\b", blob, re.I):
        if "classification" not in (topic or "").lower():
            violations.append("benchmark_firewall:segmentation_metrics_in_forecast_mission")
    for pat in _DEPLOYMENT_FAMILY_FORBIDDEN.get(deployment_family, ()):
        if pat.search(blob):
            violations.append(f"deployment_firewall:cross_family_deployment_in_{deployment_family}")
            break

    passed = not violations
    return {
        "passed": passed,
        "benchmark_family": family,
        "deployment_family": deployment_family or "unknown",
        "violations": violations,
        "hard_fail": zero_contamination_hard_fail_enabled() and not passed,
    }


_FORBIDDEN_GENERIC_BENCHMARK_PHRASES: Tuple[str, ...] = (
    "fusion baseline",
    "published fusion baseline",
    "published baseline",
    "multimodal baseline",
    "single-modality baseline",
    "generic baseline",
    "domain benchmark",
    "operational benchmark",
    "multimodal benchmark",
    "generic benchmark abstraction",
)


def detect_generic_benchmark_phrases(text: str) -> List[str]:
    """Reject template benchmark labels not grounded in mission ontology."""
    low = str(text or "").lower()
    if not low:
        return []
    return [p for p in _FORBIDDEN_GENERIC_BENCHMARK_PHRASES if p in low]


def detect_generic_methodology_hard(plan: str) -> List[str]:
    if not plan or len(plan) < 60:
        return []
    violations: List[str] = []
    hits = list(_GENERIC_METHODOLOGY.finditer(plan))
    generic_bench = detect_generic_benchmark_phrases(plan)
    if generic_bench:
        violations.append(f"benchmark_hard_fail:generic_template:{generic_bench[0][:40]}")
    if len(hits) >= 2:
        violations.append("methodology_hard_fail:generic_ml_lifecycle_scaffold")
    if re.search(
        r"step\s+[1-7]\s*:\s*(?:finalize|train|validate|deploy|package|implement\s+baseline)",
        plan,
        re.I,
    ):
        violations.append("methodology_hard_fail:generic_roadmap_steps")
    return violations


def sanitize_benchmark_text(
    text: str,
    topic: str,
    ontology_lock: Optional[Dict[str, Any]] = None,
) -> Tuple[str, List[str]]:
    """Line-level removal of forbidden benchmark tokens when hard fail is on."""
    audit = audit_benchmark_firewall(text, topic, ontology_lock)
    if audit.get("passed") or not zero_contamination_hard_fail_enabled():
        return text, []
    lines = (text or "").splitlines()
    family = audit.get("benchmark_family", "general_ml")
    deployment_family = audit.get("deployment_family", "")
    patterns = list(_FAMILY_FORBIDDEN.get(family, ()))
    patterns.extend(_card_forbidden_patterns(topic, ontology_lock))
    patterns.extend(_DEPLOYMENT_FAMILY_FORBIDDEN.get(str(deployment_family), ()))
    patterns.extend([_RETRIEVAL_MARKERS, _FORECAST_MARKERS])
    kept: List[str] = []
    removed = 0
    for line in lines:
        if any(p.search(line) for p in patterns):
            removed += 1
            continue
        kept.append(line)
    return "\n".join(kept), [f"benchmark_firewall:stripped_{removed}_lines"]
