"""Uncertainty-aware semantic convergence: P(sᵢ) = |αᵢ|² / Σ|αⱼ|²."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from semantic_engine.config import QIPSRConfig, get_config
from semantic_engine.core.pruning import prune_hypotheses
from semantic_engine.core.representation import SemanticHypothesis, SemanticState


def converge_semantic_state(
    state: SemanticState,
    cfg: Optional[QIPSRConfig] = None,
) -> Dict[str, Any]:
    cfg = cfg or get_config()
    state.normalize()
    if cfg.prune_after_convergence:
        state = prune_hypotheses(state, cfg)

    top = state.top_hypothesis()
    alts: List[Dict[str, Any]] = []
    for h in sorted(state.hypotheses, key=lambda x: x.probability, reverse=True)[1:5]:
        alts.append({"id": h.id, "text": h.text, "probability": round(h.probability, 6)})

    result = {
        "selected_interpretation": top.text if top else "",
        "selected_id": top.id if top else "",
        "confidence": state.confidence(),
        "uncertainty": state.uncertainty(),
        "alternative_hypotheses": alts,
        "probabilities": [
            {"id": h.id, "text": h.text, "probability": round(h.probability, 6)}
            for h in state.hypotheses
        ],
        "semantic_trace": state.trace,
    }
    state.add_trace("converge", {"confidence": result["confidence"], "uncertainty": result["uncertainty"]})
    state.metadata["convergence"] = result
    return result
