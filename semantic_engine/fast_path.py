"""Optimized QIPSR path — same probabilistic semantics, fewer redundant passes."""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from semantic_engine.config import QIPSRConfig, get_config
from semantic_engine.convergence.convergence import converge_semantic_state
from semantic_engine.core.representation import SemanticState, initialize_state
from semantic_engine.dependency.semantic_dependency_graph import SemanticDependencyGraph
from semantic_engine.embeddings import batch_cosine_similarity, embed_texts_batched
from semantic_engine.cache import metrics_cache_key, get_cached_metrics, set_cached_metrics


def _trim(text: str, max_chars: int) -> str:
    t = (text or "").strip()
    if len(t) <= max_chars:
        return t
    return t[: max_chars - 3] + "..."


def _candidates(query: str, context: str, cfg: QIPSRConfig) -> List[str]:
    n = min(cfg.max_hypotheses, cfg.fast_max_hypotheses if cfg.fast_mode else cfg.max_hypotheses)
    base = [query]
    if context:
        for chunk in context.split(".")[: max(0, n - 1)]:
            c = chunk.strip()
            if len(c) > 10:
                base.append(c)
    while len(base) < min(3, n):
        base.append(f"{query} — variant {len(base)}")
    return base[:n]


def _propagate_inplace(state: SemanticState, ctx_vec: np.ndarray) -> None:
    for hyp in state.hypotheses:
        if not hyp.embedding:
            continue
        hv = np.asarray(hyp.embedding, dtype=np.float32)
        sim = float(np.clip(np.dot(hv, ctx_vec), -1.0, 1.0))
        theta = math.pi * (sim + 1.0) / 2.0
        hyp.amplitude *= complex(math.cos(theta / 2), math.sin(theta / 2))
        hyp.metadata["context_similarity"] = round(sim, 4)
    state.normalize()


def _uncertainty_from_probs(probs: np.ndarray) -> Dict[str, Any]:
    p = probs[probs > 0]
    if len(p) <= 1:
        return {"normalized_uncertainty": 0.0, "entropy": 0.0, "backend": "state"}
    ent = float(-np.sum(p * np.log(p + 1e-12)))
    return {
        "normalized_uncertainty": round(ent / max(np.log(len(p)), 1e-12), 4),
        "entropy": round(ent, 6),
        "backend": "state",
    }


def fast_semantic_metrics(topic: str, context: str, cfg: Optional[QIPSRConfig] = None) -> Dict[str, float]:
    """vNext hot path: sync, cached, no UMAP/PennyLane/thread nesting."""
    cfg = cfg or get_config()
    topic = _trim(topic, cfg.fast_max_topic_chars)
    context = _trim(context, cfg.fast_max_context_chars)
    ck = metrics_cache_key(topic, context)
    if cfg.enable_metrics_cache:
        hit = get_cached_metrics(ck, cfg.metrics_cache_ttl_seconds)
        if hit:
            return hit

    cands = _candidates(topic, context, cfg)
    texts = [topic] + cands
    if context:
        texts.append(context)
    vecs = embed_texts_batched(texts, cfg)
    qvec = vecs[0]
    cand_vecs = vecs[1 : 1 + len(cands)]
    ctx_vec = vecs[-1] if context else qvec

    state = initialize_state(topic, cands, cand_vecs, cfg)
    if context:
        _propagate_inplace(state, ctx_vec)
    conv = converge_semantic_state(state, cfg)
    conf = float(conv.get("confidence") or 0.5)
    unc = float(conv.get("uncertainty") or 0.5)
    out = {
        "semantic_alignment": round(conf, 4),
        "coherence": round(conf, 4),
        "entanglement_proxy": round(unc, 4),
        "uncertainty": round(unc, 4),
    }
    if cfg.enable_metrics_cache:
        set_cached_metrics(ck, out)
    return out


def fast_analyze(
    query: str,
    context: str = "",
    candidates: Optional[List[str]] = None,
    cfg: Optional[QIPSRConfig] = None,
    *,
    include_topology: bool = False,
    include_graph: bool = True,
) -> Dict[str, Any]:
    """Batched analyze used by engine (fast_mode) and metrics."""
    cfg = cfg or get_config()
    query = _trim(query, cfg.fast_max_topic_chars)
    context = _trim(context, cfg.fast_max_context_chars)
    cands = candidates or _candidates(query, context, cfg)

    texts = [query] + list(cands)
    if context:
        texts.append(context)
    vecs = embed_texts_batched(texts, cfg)
    qvec = vecs[0]
    cand_vecs = vecs[1 : 1 + len(cands)]
    ctx_vec = vecs[-1] if context else qvec

    state = initialize_state(query, cands, cand_vecs, cfg)
    if context:
        _propagate_inplace(state, ctx_vec)
    convergence = converge_semantic_state(state, cfg)

    graph_dict: Dict[str, Any] = {"nodes": [], "edges": []}
    influence: Dict[str, Any] = {"ranked_nodes": []}
    if include_graph and state.hypotheses:
        g = SemanticDependencyGraph()
        hyp_vecs = np.stack(
            [np.asarray(h.embedding, dtype=np.float32) for h in state.hypotheses],
            axis=0,
        )
        g.build_from_vectors([h.text for h in state.hypotheses], hyp_vecs)
        nodes = list(g.graph.nodes)
        if nodes:
            sims = batch_cosine_similarity(hyp_vecs, qvec)
            influence = {
                "ranked_nodes": [
                    {"id": nodes[i], "score": round(float(sims[i]), 6)}
                    for i in np.argsort(-sims)[:10]
                ],
                "source_id": nodes[int(np.argmax(sims))],
            }
        graph_dict = g.to_dict_fast()

    probs = np.array([h.probability for h in state.hypotheses], dtype=np.float64)
    uncertainty = _uncertainty_from_probs(probs)

    topo: Dict[str, Any] = {}
    if include_topology and state.hypotheses:
        from semantic_engine.topology.topology_reasoning import topology_from_vectors

        texts_h = [h.text for h in state.hypotheses]
        emb = np.stack(
            [np.asarray(h.embedding, dtype=np.float32) for h in state.hypotheses if h.embedding],
            axis=0,
        )
        topo = topology_from_vectors(texts_h, emb, qvec, cfg)

    return {
        "state": state.to_dict(),
        "convergence": convergence,
        "encoded_amplitudes": {"backend": "fast_batched", "n_amplitudes": len(state.hypotheses)},
        "uncertainty_measurement": uncertainty,
        "influence": influence,
        "topology": topo,
        "visualization": {
            "uncertainty_map": [
                {"hypothesis_id": h.id, "text": h.text[:120], "probability": round(h.probability, 6)}
                for h in state.hypotheses
            ],
            "dependency_graph": graph_dict,
            "topology_traversal": topo.get("traversal_path", []),
            "convergence_trace": convergence,
            "semantic_trace_history": state.trace,
        },
        "disclaimer": (
            "Quantum-inspired probabilistic semantic modeling only. "
            "Not physical quantum cognition, quantum consciousness, or qubit-based AGI."
        ),
        "mode": "fast",
    }
