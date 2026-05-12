from __future__ import annotations

import os
import re
from typing import Set

_FILLER: Set[str] = {
    "a",
    "an",
    "the",
    "and",
    "or",
    "for",
    "to",
    "of",
    "in",
    "on",
    "at",
    "by",
    "with",
    "from",
    "into",
    "using",
    "via",
    "based",
    "toward",
    "towards",
    "across",
    "through",
    "about",
    "that",
    "this",
    "these",
    "those",
    "our",
    "their",
    "your",
    "its",
    "as",
    "is",
    "are",
    "was",
    "were",
    "be",
    "been",
    "being",
    "we",
    "you",
    "they",
    "it",
}


def clip_topic(topic: str, max_chars: int = 320) -> str:
    if os.getenv("ORION_S2_FULL_QUERY", "").strip().lower() in {"1", "true", "yes", "on"}:
        return (topic or "").strip()
    t = re.sub(r"\s+", " ", (topic or "").strip())
    if len(t) <= max_chars:
        return t
    cut = t[:max_chars]
    if " " in cut:
        cut = cut.rsplit(" ", 1)[0]
    return cut.strip() or t[:max_chars]


def compress_literature_query(topic: str, *, max_words: int = 12, max_chars: int = 120) -> str:
    """
    Short keyword-style query for upstream search APIs (reduces WAF triggers on long prose).
    """
    if os.getenv("ORION_S2_FULL_QUERY", "").strip().lower() in {"1", "true", "yes", "on"}:
        return clip_topic(topic, max_chars=max(120, max_chars))
    raw = re.sub(r"\s+", " ", (topic or "").strip())
    if not raw:
        return ""
    tokens = re.findall(r"[A-Za-z0-9][A-Za-z0-9+.-]*", raw)
    out: list[str] = []
    seen: set[str] = set()
    for tok in tokens:
        low = tok.lower()
        if low in _FILLER or len(low) < 2:
            continue
        if low in seen:
            continue
        seen.add(low)
        out.append(tok)
        if len(out) >= max_words:
            break
    joined = " ".join(out).strip()
    if not joined:
        return clip_topic(topic, max_chars=max_chars)
    if len(joined) > max_chars:
        joined = joined[:max_chars].rsplit(" ", 1)[0].strip()
    return joined or clip_topic(topic, max_chars=max_chars)
