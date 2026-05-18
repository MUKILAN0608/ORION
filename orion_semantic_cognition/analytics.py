"""Field-level analytics — saturation, convergence, originality trajectories."""

from __future__ import annotations

import time
from collections import Counter
from typing import Any, Dict, List, Optional

from orion_semantic_cognition.config import HGFCConfig
from orion_semantic_cognition.models import NoveltyFingerprint
from orion_semantic_cognition.temporal.evolution import evolution_analytics, novelty_decay_weight


def field_saturation_index(
    *,
    literature_intelligence: Optional[Dict[str, Any]] = None,
    graph_expansion: Optional[List[Dict[str, Any]]] = None,
    graph_nodes: int = 1,
) -> float:
    """Estimate how saturated the research field is (0=sparse, 1=saturated)."""
    lit = 0.0
    if literature_intelligence:
        mean_cred = float(literature_intelligence.get("mean_credibility", 0.5) or 0.5)
        n_papers = int(literature_intelligence.get("paper_count", 0) or 0)
        lit = min(1.0, mean_cred * 0.4 + min(n_papers, 80) / 80.0 * 0.35)
    graph = 0.0
    if graph_expansion:
        graph = min(1.0, len(graph_expansion) / max(20, graph_nodes * 0.05))
    return round(min(1.0, 0.55 * lit + 0.45 * graph), 4)


def convergence_trend(fingerprints: List[NoveltyFingerprint], cfg: HGFCConfig) -> Dict[str, Any]:
    """Detect semantic convergence — rising collision + falling originality over time."""
    if len(fingerprints) < 3:
        return {"converging": False, "slope_collision": 0.0, "slope_originality": 0.0}
    ordered = sorted(fingerprints, key=lambda f: f.created_ts or 0)
    recent = ordered[-min(20, len(ordered)) :]
    half = len(recent) // 2
    early, late = recent[:half], recent[half:]
    if not early or not late:
        return {"converging": False, "slope_collision": 0.0, "slope_originality": 0.0}
    ec = sum(f.collision_probability for f in early) / len(early)
    lc = sum(f.collision_probability for f in late) / len(late)
    eo = sum(f.originality_score for f in early) / len(early)
    lo = sum(f.originality_score for f in late) / len(late)
    slope_c = round(lc - ec, 4)
    slope_o = round(lo - eo, 4)
    return {
        "converging": slope_c > 0.08 and slope_o < -0.05,
        "slope_collision": slope_c,
        "slope_originality": slope_o,
        "recent_mean_collision": round(lc, 4),
        "recent_mean_originality": round(lo, 4),
    }


def governance_dashboard(
    fingerprints: List[NoveltyFingerprint],
    cfg: HGFCConfig,
    *,
    graph_metrics: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Executive analytics payload for /api/cognition/analytics."""
    evo = evolution_analytics(fingerprints, cfg)
    conv = convergence_trend(fingerprints, cfg)
    lifecycle = Counter(
        (fp.lifecycle.value if hasattr(fp.lifecycle, "value") else str(fp.lifecycle))
        for fp in fingerprints
    )
    decay_weights = [novelty_decay_weight(fp, cfg) for fp in fingerprints[-50:]]
    return {
        "schema_version": cfg.schema_version,
        "timestamp": time.time(),
        "evolution": evo,
        "convergence": conv,
        "lifecycle_counts": dict(lifecycle),
        "active_influence_weight": round(sum(decay_weights) / max(1, len(decay_weights)), 4)
        if decay_weights
        else 1.0,
        "graph": graph_metrics or {},
        "recommendations": _recommendations(evo, conv, cfg),
    }


def _recommendations(
    evo: Dict[str, Any],
    conv: Dict[str, Any],
    cfg: HGFCConfig,
) -> List[str]:
    rec: List[str] = []
    if evo.get("mean_collision", 0) > cfg.collision_threshold:
        rec.append("Elevated field collision — enable sparse topology exploration on next gap pass.")
    if conv.get("converging"):
        rec.append("Semantic convergence detected — increase interdisciplinary bridge traversal hops.")
    if evo.get("unique_semantic_ratio", 1.0) < 0.6:
        rec.append("Low unique semantic ratio — review quarantine backlog for recursive reinforcement.")
    if not rec:
        rec.append("Novelty governance within nominal parameters.")
    return rec
