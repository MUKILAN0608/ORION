"""Pruning and compression to avoid combinatorial semantic explosion."""

from __future__ import annotations

from typing import List

from semantic_engine.config import QIPSRConfig, get_config
from semantic_engine.core.representation import SemanticHypothesis, SemanticState


def prune_hypotheses(
    state: SemanticState,
    cfg: QIPSRConfig | None = None,
) -> SemanticState:
    cfg = cfg or get_config()
    hyps: List[SemanticHypothesis] = sorted(
        state.hypotheses, key=lambda h: h.probability, reverse=True
    )
    kept = [h for h in hyps if h.probability >= cfg.min_probability]
    if not kept:
        kept = hyps[:1]
    state.hypotheses = kept[: cfg.max_hypotheses]
    state.normalize()
    state.add_trace("prune", {"remaining": len(state.hypotheses)})
    return state
