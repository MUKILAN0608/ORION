"""Power QIPSR: full probabilistic semantics + real embeddings + light PennyLane (~0.3–2s)."""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional

import numpy as np

from semantic_engine.cache import (
    get_cached_analysis,
    metrics_cache_key,
    set_cached_analysis,
)
from semantic_engine.config import QIPSRConfig, get_config
from semantic_engine.convergence.convergence import converge_semantic_state
from semantic_engine.core.representation import SemanticState, initialize_state
from semantic_engine.embeddings import batch_cosine_similarity, embed_texts_batched, preload_embedding_model
from semantic_engine.fast_path import _propagate_inplace as _propagate


def _trim(text: str, max_chars: int) -> str:
    t = (text or "").strip()
    return t if len(t) <= max_chars else t[: max_chars - 3] + "..."


def _candidates(query: str, context: str, n: int) -> List[str]:
    base = [query]
    if context:
        for sent in context.replace("\n", ". ").split("."):
            s = sent.strip()
            if len(s) > 12 and s.lower() not in {q.lower() for q in base}:
                base.append(s[:280])
            if len(base) >= n:
                break
    i = 0
    while len(base) < min(3, n):
        base.append(f"{query[:100]} — semantic branch {i + 1}")
        i += 1
    return base[:n]


def _pennylane_coherence(query_vec: np.ndarray, cfg: QIPSRConfig) -> float:
    if not cfg.use_pennylane:
        return 0.5
    try:
        from semantic_engine.pennylane_ops.semantic_encoder import encode_semantic_amplitudes

        enc = encode_semantic_amplitudes(query_vec, cfg)
        amps = np.array(enc.get("amplitudes") or [1.0], dtype=np.complex128)
        probs = np.abs(amps) ** 2
        probs = probs / (probs.sum() + 1e-12)
        return float(np.max(probs))
    except Exception:
        return 0.5


def power_semantic_analysis(
    topic: str,
    context: str = "",
    cfg: Optional[QIPSRConfig] = None,
) -> Dict[str, Any]:
    """
    Full quantum-inspired probabilistic analysis (not hash-only).

    Returns scores + convergence + hypothesis summary for quantum_nlp agent.
    """
    cfg = cfg or get_config()
    topic = _trim(topic, cfg.power_max_topic_chars)
    context = _trim(context, cfg.power_max_context_chars)
    ck = "power:" + metrics_cache_key(topic, context)
    if cfg.enable_metrics_cache:
        hit = get_cached_analysis(ck, cfg.metrics_cache_ttl_seconds)
        if hit:
            return hit

    preload_embedding_model(cfg)
    n = min(cfg.power_max_hypotheses, cfg.fast_max_hypotheses + 1)
    cands = _candidates(topic, context, n)
    texts = [topic] + cands + ([context] if context else [])
    vecs = embed_texts_batched(texts, cfg)
    qvec = vecs[0]
    cand_vecs = vecs[1 : 1 + len(cands)]
    ctx_vec = vecs[-1] if context else qvec

    state = initialize_state(topic, cands, cand_vecs, cfg)
    if context:
        _propagate(state, ctx_vec)
    convergence = converge_semantic_state(state, cfg)

    conf = float(convergence.get("confidence") or 0.5)
    unc = float(convergence.get("uncertainty") or 0.5)
    pl_coherence = _pennylane_coherence(qvec, cfg)
    # Blend probabilistic convergence with variational signal
    blend = 0.75 * conf + 0.25 * pl_coherence
    alignment = round(max(0.0, min(1.0, blend)), 4)

    hyp_vecs = np.stack(
        [np.asarray(h.embedding, dtype=np.float32) for h in state.hypotheses],
        axis=0,
    )
    sims = batch_cosine_similarity(hyp_vecs, qvec)
    influence = [
        {
            "text": state.hypotheses[i].text[:160],
            "probability": round(state.hypotheses[i].probability, 4),
            "query_similarity": round(float(np.atleast_1d(sims[i]).ravel()[0]), 4),
        }
        for i in range(len(state.hypotheses))
    ]
    influence.sort(key=lambda x: x["probability"], reverse=True)

    bundle: Dict[str, Any] = {
        "semantic_alignment": alignment,
        "coherence": round(conf, 4),
        "entanglement_proxy": round(unc, 4),
        "uncertainty": round(unc, 4),
        "pennylane_coherence": round(pl_coherence, 4),
        "backend": "power_qipsr",
        "convergence": convergence,
        "selected_interpretation": convergence.get("selected_interpretation", ""),
        "alternative_hypotheses": convergence.get("alternative_hypotheses", []),
        "hypothesis_influence": influence,
        "n_hypotheses": len(state.hypotheses),
    }
    if cfg.enable_metrics_cache:
        set_cached_analysis(ck, bundle)
    return bundle


def power_semantic_metrics(topic: str, context: str = "", cfg: Optional[QIPSRConfig] = None) -> Dict[str, float]:
    b = power_semantic_analysis(topic, context, cfg)
    return {
        "semantic_alignment": b["semantic_alignment"],
        "coherence": b["coherence"],
        "entanglement_proxy": b["entanglement_proxy"],
        "uncertainty": b["uncertainty"],
        "backend": b.get("backend", "power_qipsr"),
    }


def build_power_quantum_brief(analysis: Dict[str, Any], topic: str = "") -> str:
    """Rich quantum_nlp brief from full QIPSR bundle (no LLM required)."""
    alts = analysis.get("alternative_hypotheses") or []
    infl = analysis.get("hypothesis_influence") or []
    lines = [
        "Quantum NLP (QIPSR) — multi-hypothesis probabilistic analysis:",
        f"- topic: {(topic or '')[:140]}",
        f"- selected_interpretation: {str(analysis.get('selected_interpretation', ''))[:200]}",
        f"- semantic_alignment: {analysis.get('semantic_alignment')} (blended convergence + variational encode)",
        f"- confidence: {analysis.get('coherence')} | uncertainty: {analysis.get('uncertainty')}",
        f"- pennylane_coherence: {analysis.get('pennylane_coherence')} | hypotheses: {analysis.get('n_hypotheses')}",
        "- method: |ψ⟩=Σαᵢ|sᵢ⟩; P(sᵢ)=|αᵢ|²/Σ|αⱼ|²; context propagation + convergence",
        "- note: quantum-inspired probabilistic modeling only (not physical quantum cognition)",
    ]
    if alts:
        lines.append("- alternative_hypotheses:")
        for a in alts[:3]:
            lines.append(f"  · P={a.get('probability')} — {str(a.get('text', ''))[:100]}")
    if infl:
        lines.append("- top_influence:")
        for row in infl[:3]:
            lines.append(
                f"  · P={row.get('probability')} sim={row.get('query_similarity')} — {row.get('text', '')[:90]}"
            )
    risks = []
    if float(analysis.get("uncertainty") or 0) > 0.55:
        risks.append("high semantic ambiguity — preserve multiple interpretations in gap analysis")
    if float(analysis.get("semantic_alignment") or 0) < 0.35:
        risks.append("low topic–context alignment — tighten retrieval or mission scope")
    if risks:
        lines.append("- risks: " + "; ".join(risks))
    else:
        lines.append("- risks: none critical at current uncertainty band")
    return "\n".join(lines) + "\n"
