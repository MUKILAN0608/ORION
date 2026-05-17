"""Sub-50ms QIPSR for vNext — probabilistic superposition without ML model load."""

from __future__ import annotations

import hashlib
import math
from typing import Dict, List

import numpy as np

from semantic_engine.cache import get_cached_metrics, metrics_cache_key, set_cached_metrics
from semantic_engine.config import QIPSRConfig, get_config
from semantic_engine.convergence.convergence import converge_semantic_state
from semantic_engine.core.representation import SemanticState, initialize_state


def _hash_embed(text: str, dim: int) -> np.ndarray:
    vec = np.zeros(dim, dtype=np.float32)
    for tok in (text or "").lower().split():
        h = hashlib.sha256(tok.encode("utf-8")).digest()
        idx = int.from_bytes(h[:4], "big") % dim
        sign = 1.0 if h[4] % 2 == 0 else -1.0
        vec[idx] += sign
    n = float(np.linalg.norm(vec))
    return (vec / n if n > 0 else vec).astype(np.float32)


def _candidates(query: str, context: str, n: int) -> List[str]:
    out = [query]
    if context:
        for part in context.replace("\n", ". ").split(".")[: n - 1]:
            p = part.strip()
            if len(p) > 8:
                out.append(p[:200])
    while len(out) < min(3, n):
        out.append(f"{query[:80]} — variant {len(out)}")
    return out[:n]


def _propagate(state: SemanticState, ctx_vec: np.ndarray) -> None:
    for hyp in state.hypotheses:
        if not hyp.embedding:
            continue
        hv = np.asarray(hyp.embedding, dtype=np.float32)
        sim = float(np.clip(np.dot(hv, ctx_vec), -1.0, 1.0))
        theta = math.pi * (sim + 1.0) / 2.0
        hyp.amplitude *= complex(math.cos(theta / 2), math.sin(theta / 2))
    state.normalize()


def ultra_fast_semantic_metrics(
    topic: str,
    context: str = "",
    cfg: QIPSRConfig | None = None,
) -> Dict[str, float]:
    """
    Same probabilistic idea (|ψ⟩ = Σ αᵢ|sᵢ⟩, P(sᵢ)=|αᵢ|²/Σ|αⱼ|²), no transformers/PennyLane/UMAP.
    Typical latency: 1–20 ms.
    """
    cfg = cfg or get_config()
    topic = (topic or "").strip()[: cfg.vnext_context_chars]
    context = (context or "").strip()[: cfg.vnext_context_chars]
    ck = metrics_cache_key(topic, context)
    if cfg.enable_metrics_cache:
        hit = get_cached_metrics(ck, cfg.metrics_cache_ttl_seconds)
        if hit:
            return hit

    dim = min(128, cfg.embedding_dim)
    n = min(3, cfg.fast_max_hypotheses)
    cands = _candidates(topic, context, n)
    vecs = np.stack([_hash_embed(t, dim) for t in cands], axis=0)
    ctx_vec = _hash_embed(context, dim) if context else vecs[0]

    state = initialize_state(topic, cands, vecs, cfg)
    if context:
        _propagate(state, ctx_vec)
    conv = converge_semantic_state(state, cfg)
    conf = float(conv.get("confidence") or 0.5)
    unc = float(conv.get("uncertainty") or 0.5)
    out = {
        "semantic_alignment": round(conf, 4),
        "coherence": round(conf, 4),
        "entanglement_proxy": round(unc, 4),
        "uncertainty": round(unc, 4),
        "backend": "ultra_hash",
    }
    if cfg.enable_metrics_cache:
        set_cached_metrics(ck, out)
    return out


def qipsr_semantic_brief(scores: Dict[str, float], topic: str = "") -> str:
    """Deterministic substitute for quantum_nlp Gemini specialist (~0 ms)."""
    return (
        "QIPSR probabilistic semantic brief (no LLM):\n"
        f"- topic: {(topic or '')[:120]}\n"
        f"- semantic_alignment: {scores.get('semantic_alignment')}\n"
        f"- uncertainty: {scores.get('uncertainty')}\n"
        f"- selected_interpretation confidence: {scores.get('coherence')}\n"
        f"- backend: {scores.get('backend', 'ultra_hash')}\n"
        "- method: multi-hypothesis amplitude convergence (quantum-inspired, not physical QC)\n"
    )
