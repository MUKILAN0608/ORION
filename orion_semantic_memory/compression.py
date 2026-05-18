"""Adaptive semantic compression — token-efficient, CPU-only."""

from __future__ import annotations

import re
from typing import List


def _estimate_tokens(text: str) -> int:
    return max(1, len(text.split()))


def _split_sentences(text: str) -> List[str]:
    parts = re.split(r"(?<=[.!?])\s+", (text or "").strip())
    return [p.strip() for p in parts if p.strip()]


def adaptive_semantic_compress(
    text: str,
    *,
    uncertainty: float,
    token_budget: int,
    min_budget: int = 48,
    topic_hint: str = "",
) -> str:
    """
    Higher uncertainty → retain more sentences (preserve detail).
    Lower uncertainty → aggressive compression (summarize with first salient lines).
    Optional topic_hint boosts sentences that overlap mission vocabulary (CPU-only).
    """
    if not text or token_budget <= 0:
        return ""

    topic_terms = {t.lower() for t in re.findall(r"[a-zA-Z]{3,}", topic_hint or "") if len(t) > 2}

    u = max(0.0, min(1.0, float(uncertainty)))
    # Effective budget scales up with uncertainty (need more evidence when unsure).
    scale = 0.55 + 0.55 * u
    eff = max(min_budget, int(token_budget * scale))
    sentences = _split_sentences(text)
    if not sentences:
        blob = re.sub(r"\s+", " ", text).strip()
        words = blob.split()[:eff]
        return " ".join(words)

    # Score sentences: prefer first + longer informative lines + topic overlap
    scored: List[tuple] = []
    for i, s in enumerate(sentences):
        wc = len(s.split())
        stoks = {t.lower() for t in re.findall(r"[a-zA-Z]{3,}", s) if len(t) > 2}
        overlap = len(topic_terms & stoks) if topic_terms else 0
        score = (
            wc
            + (len(sentences) - i) * 0.15
            + (0.4 if any(c.isdigit() for c in s) else 0)
            + overlap * 0.55
        )
        scored.append((score, s))
    scored.sort(key=lambda x: x[0], reverse=True)

    picked: List[str] = []
    used = 0
    for _, s in scored:
        w = len(s.split())
        if used + w > eff:
            continue
        picked.append(s)
        used += w
        if used >= eff * 0.95:
            break

    if not picked:
        return " ".join(sentences[0].split()[:eff])

    # Restore original order for readability; dedupe while preserving order
    seen = set()
    ordered_unique: List[str] = []
    for s in sentences:
        if s in picked and s not in seen:
            ordered_unique.append(s)
            seen.add(s)
    out = " ".join(ordered_unique)
    words = out.split()
    if len(words) > eff:
        out = " ".join(words[: eff - 1]) + "…"
    return out
