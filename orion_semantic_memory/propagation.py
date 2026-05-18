"""Uncertainty-aware propagation — weight memory merges by QIPSR uncertainty."""

from __future__ import annotations

from typing import Any, Dict, List


def qipsr_uncertainty(analysis: Dict[str, Any]) -> float:
    """Map QIPSR / prime_session_analysis dict to [0,1] uncertainty."""
    if not analysis:
        return 0.35
    u = analysis.get("uncertainty")
    if isinstance(u, (int, float)):
        return max(0.0, min(1.0, float(u)))
    scores = analysis.get("scores") or {}
    if isinstance(scores, dict):
        u2 = scores.get("uncertainty")
        if isinstance(u2, (int, float)):
            return max(0.0, min(1.0, float(u2)))
    align = analysis.get("semantic_alignment")
    if isinstance(align, (int, float)):
        return max(0.0, min(1.0, 1.0 - float(align)))
    return 0.35


def propagate_memory_weights(chunks: List[str], weights: List[float]) -> str:
    """Interleave chunks proportional to normalized weights (token-efficient ordering)."""
    if not chunks:
        return ""
    w = [max(0.01, float(x)) for x in weights]
    s = sum(w)
    w = [x / s for x in w]
    pairs = sorted(zip(w, chunks), key=lambda x: x[0], reverse=True)
    return "\n\n".join(c for _, c in pairs).strip()


def build_uncertainty_weighted_context(
    *,
    pinecone_ctx: str,
    redis_l1: str,
    chroma_hits: List[str],
    uncertainty: float,
) -> str:
    """Higher uncertainty → more weight on auxiliary stores (not only Pinecone)."""
    u = max(0.0, min(1.0, uncertainty))
    w_pc = 0.55 + 0.25 * (1.0 - u)
    w_rx = 0.20 + 0.35 * u
    w_ch = 0.15 + 0.25 * u
    chunks = [pinecone_ctx or "", redis_l1 or "", "\n".join(chroma_hits).strip()]
    return propagate_memory_weights(chunks, [w_pc, w_rx, w_ch])
