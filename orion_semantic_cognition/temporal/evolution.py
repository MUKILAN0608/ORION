"""Temporal novelty evolution — decay, recurrence, trajectory analytics."""

from __future__ import annotations

import math
import time
from typing import Any, Dict, List

from orion_semantic_cognition.config import HGFCConfig
from orion_semantic_cognition.models import NoveltyFingerprint


def novelty_decay_weight(fp: NoveltyFingerprint, cfg: HGFCConfig) -> float:
    """Exponential half-life decay for influence of older generated novelty."""
    if fp.created_ts <= 0:
        return 1.0
    age_days = max(0.0, (time.time() - fp.created_ts) / 86400.0)
    half = max(1.0, cfg.novelty_decay_half_life_days)
    return round(0.5 ** (age_days / half), 4)


def evolution_analytics(
    fingerprints: List[NoveltyFingerprint],
    cfg: HGFCConfig,
) -> Dict[str, Any]:
    if not fingerprints:
        return {"count": 0, "mean_collision": 0.0, "mean_originality": 0.0}
    collisions = [fp.collision_probability for fp in fingerprints]
    originals = [fp.originality_score for fp in fingerprints]
    weights = [novelty_decay_weight(fp, cfg) for fp in fingerprints]
    recurrence = len({fp.semantic_fingerprint for fp in fingerprints}) / max(1, len(fingerprints))
    return {
        "count": len(fingerprints),
        "mean_collision": round(sum(collisions) / len(collisions), 4) if collisions else 0.0,
        "mean_originality": round(sum(originals) / len(originals), 4) if originals else 0.0,
        "mean_decay_weight": round(sum(weights) / len(weights), 4) if weights else 1.0,
        "unique_semantic_ratio": round(recurrence, 4),
        "innovation_density": round(
            sum(o * w for o, w in zip(originals, weights)) / max(0.001, sum(weights)),
            4,
        ),
    }
