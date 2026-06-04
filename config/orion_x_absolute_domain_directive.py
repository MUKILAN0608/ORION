"""
ORION X — Absolute Domain-Immutability Enforcement Directive (runtime hooks).

Operational ecosystem identity overrides AI-architecture and infrastructure similarity.
"""

from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional, Sequence, Tuple

DIRECTIVE_VERSION = "absolute_domain_immutability_v1"

# Literature retrieval must not dominate on generic ML / infra vocabulary alone.
_GENERIC_LITERATURE_RETRIEVAL_PHRASES: Tuple[str, ...] = (
    "ai-based",
    "ai based",
    "machine learning based",
    "deep learning",
    "prediction system",
    "predictive analytics",
    "real-time optimization",
    "real time optimization",
    "multimodal fusion",
    "transformer model",
    "reinforcement learning",
    "distributed training",
    "edge inference",
    "telemetry pipeline",
    "middleware orchestration",
    "orchestration layer",
    "packet synchronization",
    "distributed control",
)

# Must never alone justify domain routing.
_INFRASTRUCTURE_ROUTING_MARKERS: Tuple[str, ...] = (
    "telemetry",
    "orchestration",
    "middleware",
    "kubernetes",
    "microservices",
    "distributed systems",
    "message broker",
    "stream processing",
    "synchronization layer",
    "scalability framework",
    "multi-agent orchestration",
    "inference serving",
    "model serving",
)

_CROSS_ECOSYSTEM_FIREWALL: Tuple[Tuple[str, Tuple[str, ...], Tuple[str, ...]], ...] = (
    ("conversational ai", ("chatbot", "dialogue", "intent"), ("forecast", "horizon", "streamflow", "time series")),
    ("music generation", ("music", "audio", "melody"), ("industrial", "telemetry", "scada", "plc", "manufacturing")),
    ("portfolio optimization", ("finance", "trading", "portfolio"), ("inventory", "warehouse", "sku", "retail")),
    ("computer vision pipeline", ("segmentation", "detection", "bounding box"), ("atc", "runway", "airspace", "ads-b")),
    ("rail signaling", ("rail", "signaling", "interlocking"), ("road accident", "highway crash", "traffic injury")),
    ("traffic safety", ("accident", "crash", "road safety", "injury severity"), ("rail signaling", "interlocking", "metro control")),
    ("smart construction", ("bim", "structural health", "construction site"), ("accident severity", "crash prediction", "rta")),
    ("federated learning", ("federated", "privacy preserving"), ("clinical", "hospital", "diagnosis", "radiology")),
)


def absolute_directive_enabled() -> bool:
    env = os.getenv("ORION_ABSOLUTE_DOMAIN_DIRECTIVE", "true").strip().lower()
    return env in {"1", "true", "yes", "on"}


def directive_prompt_block() -> str:
    return (
        "ABSOLUTE DOMAIN IMMUTABILITY: Lock domain ONLY from operational behavior, workflow, "
        "process-state evolution, ecosystem purpose, failure propagation, deployment environment, "
        "stress-response, and domain-native KPIs. NEVER route or reason from shared AI infrastructure "
        "(transformers, RL, multimodal stacks, telemetry, orchestration, distributed serving). "
        "Ask: what REAL operational ecosystem is this? Literature and benchmarks must match the SAME "
        "real-world system—not similar ML methods."
    )


def score_generic_literature_retrieval_penalty(text: str, *, mission_overlap: float) -> float:
    """Penalty when paper leans on generic AI/infra phrasing without operational alignment."""
    if not absolute_directive_enabled():
        return 0.0
    low = re.sub(r"\s+", " ", str(text or "").lower())
    hits = sum(1 for p in _GENERIC_LITERATURE_RETRIEVAL_PHRASES if p in low)
    if hits == 0:
        return 0.0
    if mission_overlap >= 0.45:
        return min(0.25, hits * 0.06)
    if mission_overlap >= 0.28:
        return min(0.45, hits * 0.10)
    return min(0.72, hits * 0.14)


def score_infrastructure_only_routing(blob: str) -> float:
    """High when text is infrastructure/AI-stack heavy with weak operational ecosystem markers."""
    low = re.sub(r"\s+", " ", str(blob or "").lower())
    infra = sum(1 for m in _INFRASTRUCTURE_ROUTING_MARKERS if m in low)
    if infra == 0:
        return 0.0
    try:
        from orion_domain_immutability_core import operational_ecosystem_axis_score

        op = operational_ecosystem_axis_score(low)
    except ImportError:
        op = 0.0
    if op >= infra:
        return max(0.0, (infra - op) / 10.0)
    return min(1.0, infra / max(1, infra + int(op * 4)))


def cross_ecosystem_penalty(text: str, topic: str) -> float:
    low = re.sub(r"\s+", " ", str(text or "").lower())
    tl = re.sub(r"\s+", " ", str(topic or "").lower())
    penalty = 0.0
    for foreign, mission_req, foreign_ctx in _CROSS_ECOSYSTEM_FIREWALL:
        if foreign in low and not any(r in tl for r in mission_req):
            if not foreign_ctx or any(fc in low for fc in foreign_ctx):
                penalty += 0.55
    return min(1.0, penalty)


def routing_score_adjustment(blob: str, family: str, base_score: float) -> float:
    """Down-rank registry families when match is infrastructure/AI-architecture dominated."""
    if not absolute_directive_enabled():
        return base_score
    score = float(base_score)
    try:
        from orion_domain_immutability_core import ai_architecture_only_score

        ai_only = ai_architecture_only_score(blob)
    except ImportError:
        ai_only = 0.0
    infra_only = score_infrastructure_only_routing(blob)
    if ai_only >= 0.42:
        score -= 4.0 + ai_only * 6.0
    if infra_only >= 0.38:
        score -= 3.0 + infra_only * 5.0
    try:
        from orion_domain_immutability_core import operational_ecosystem_axis_score

        op = operational_ecosystem_axis_score(blob)
        if op >= 0.35:
            score += op * 2.5
    except ImportError:
        pass
    return max(0.0, score)


def audit_cross_ecosystem_text(text: str, topic: str) -> Dict[str, Any]:
    penalty = cross_ecosystem_penalty(text, topic)
    return {
        "passed": penalty < 0.45,
        "penalty": round(penalty, 3),
        "directive_version": DIRECTIVE_VERSION,
    }
