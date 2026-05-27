from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional, Set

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


def build_authority_aware_queries(
    topic: str,
    *,
    ontology_lock: Optional[Dict[str, Any]] = None,
    benchmark_card: Optional[Dict[str, Any]] = None,
    max_queries: int = 3,
) -> List[str]:
    base = compress_literature_query(topic)
    queries: List[str] = []
    if base:
        queries.append(base)

    try:
        from config.orion_x_domain_intelligence import resolve_domain_intelligence

        domain_intelligence = resolve_domain_intelligence(
            topic,
            ontology_lock=ontology_lock,
            seed_family=str((ontology_lock or {}).get("registry_key") or ""),
        )
    except Exception:
        domain_intelligence = {}

    graph = (ontology_lock or {}).get("immutable_ontology_graph") or {}
    benchmark_lineage = graph.get("benchmark_lineage") or {}
    deployment_lineage = graph.get("deployment_lineage") or {}
    methodology_lineage = list(graph.get("methodology_lineage") or [])[:3]
    benchmark_terms = list((benchmark_card or {}).get("mandatory_baselines") or [])[:3]
    benchmark_terms += list((benchmark_lineage.get("allowed_metrics") or []))[:2]
    deployment_terms = list((deployment_lineage.get("constraints") or []))[:2]
    domain_terms = list((domain_intelligence.get("query_focus_terms") or []))[:5]
    domain_variants = list((domain_intelligence.get("query_variants") or []))[:4]

    fragments = [
        " ".join(str(x) for x in domain_terms if str(x).strip()),
        " ".join(str(x) for x in methodology_lineage if str(x).strip()),
        " ".join(str(x) for x in benchmark_terms if str(x).strip()),
        " ".join(str(x) for x in deployment_terms if str(x).strip()),
    ]
    for fragment in fragments:
        frag = compress_literature_query(fragment, max_words=6, max_chars=72)
        if not frag:
            continue
        candidate = compress_literature_query(f"{topic} {frag}", max_words=18, max_chars=180)
        if candidate and candidate not in queries:
            queries.append(candidate)
        if len(queries) >= max_queries:
            break
    for variant in domain_variants:
        candidate = compress_literature_query(variant, max_words=18, max_chars=180)
        if candidate and candidate not in queries:
            queries.append(candidate)
        if len(queries) >= max_queries:
            break
    return queries[:max_queries]
