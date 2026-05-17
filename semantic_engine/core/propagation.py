"""Semantic propagation and probabilistic branching."""

from __future__ import annotations

import math
import uuid
from typing import List, Optional

import numpy as np

from semantic_engine.config import QIPSRConfig, get_config
from semantic_engine.core.representation import SemanticHypothesis, SemanticState
from semantic_engine.embeddings import cosine_similarity, embed_texts


async def propagate_semantic_state(
    state: SemanticState,
    context: str,
    branch_variants: Optional[List[str]] = None,
    cfg: Optional[QIPSRConfig] = None,
) -> SemanticState:
    """Propagate amplitudes using context similarity; optional branching."""
    cfg = cfg or get_config()
    if not state.hypotheses:
        return state

    ctx_vec = embed_texts([context], cfg)[0]
    for hyp in state.hypotheses:
        if hyp.embedding:
            sim = cosine_similarity(np.array(hyp.embedding), ctx_vec)
        else:
            hyp_vec = embed_texts([hyp.text], cfg)[0]
            hyp.embedding = hyp_vec.tolist()
            sim = cosine_similarity(hyp_vec, ctx_vec)
        # Phase rotation proportional to alignment (quantum-inspired, not physical)
        theta = math.pi * (sim + 1.0) / 2.0
        hyp.amplitude *= complex(math.cos(theta / 2), math.sin(theta / 2))
        hyp.metadata["context_similarity"] = round(sim, 4)

    if branch_variants:
        state = _branch(state, branch_variants[: cfg.max_branch_factor], cfg)

    state.normalize()
    state.add_trace(
        "propagate",
        {"context_len": len(context), "uncertainty": state.uncertainty()},
    )
    return state


def _branch(
    state: SemanticState,
    variants: List[str],
    cfg: QIPSRConfig,
) -> SemanticState:
    parent = state.top_hypothesis()
    if not parent:
        return state
    new_hyps: List[SemanticHypothesis] = list(state.hypotheses)
    split = 1.0 / math.sqrt(len(variants) + 1)
    parent.amplitude *= complex(split, 0)
    vecs = embed_texts(variants, cfg)
    for i, (text, vec) in enumerate(zip(variants, vecs)):
        new_hyps.append(
            SemanticHypothesis(
                id=f"br-{uuid.uuid4().hex[:8]}",
                text=text,
                amplitude=complex(split, 0),
                embedding=vec.tolist(),
                metadata={"branched_from": parent.id},
            )
        )
    state.hypotheses = new_hyps[: cfg.max_hypotheses]
    state.normalize()
    state.add_trace("branch", {"variants": len(variants)})
    return state
