"""Novelty fingerprinting — semantic, topology, methodology hashes."""

from __future__ import annotations

import hashlib
import math
import re
import time
import uuid
from collections import Counter
from typing import Any, Dict, List, Optional

from orion_semantic_cognition.models import NoveltyFingerprint, NoveltyLifecycle


def _tokens(text: str) -> List[str]:
    return [t.lower() for t in re.findall(r"[a-zA-Z]{3,}", text or "") if len(t) > 2]


def semantic_fingerprint(text: str) -> str:
    toks = _tokens(text)
    c = Counter(toks)
    top = ",".join(f"{w}:{c[w]}" for w, _ in c.most_common(24))
    return hashlib.sha256(top.encode("utf-8")).hexdigest()[:32]


def methodology_fingerprint(text: str, methodology_bundle: Optional[Dict[str, Any]] = None) -> str:
    parts = _tokens(text)
    if methodology_bundle:
        for cl in methodology_bundle.get("clusters") or []:
            parts.extend(_tokens(str(cl.get("label", ""))))
    blob = " ".join(parts[:80])
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:24]


def topology_signature(graph_expansion: List[Dict[str, Any]]) -> str:
    """Hash structural pattern of expanded subgraph (kinds + rels + hop histogram)."""
    kinds = Counter(str(r.get("kind", "")) for r in graph_expansion)
    rels = Counter(str(r.get("rel", "")) for r in graph_expansion if r.get("rel"))
    hops = Counter(int(r.get("hop", 0)) for r in graph_expansion)
    blob = f"k:{dict(kinds)}|r:{dict(rels)}|h:{dict(hops)}"
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:28]


def semantic_entropy(text: str) -> float:
    toks = _tokens(text)
    if not toks:
        return 0.5
    c = Counter(toks)
    n = len(toks)
    ent = 0.0
    for cnt in c.values():
        p = cnt / n
        ent -= p * math.log2(p + 1e-12)
    return round(min(1.0, ent / 8.0), 4)


def embed_text_deterministic(text: str, dim: int = 64) -> List[float]:
    from orion_semantic_cognition.embeddings import embed_deterministic

    return embed_deterministic(text, dim=dim)


def cosine_sim(a: List[float], b: List[float]) -> float:
    from orion_semantic_cognition.embeddings import cosine_similarity

    return cosine_similarity(a, b)


def build_fingerprint(
    *,
    text: str,
    user_id: str,
    workflow_id: str,
    graph_expansion: List[Dict[str, Any]],
    methodology_bundle: Optional[Dict[str, Any]] = None,
    use_transformers: bool = True,
) -> NoveltyFingerprint:
    from orion_semantic_cognition.embeddings import embed_semantic

    emb = embed_semantic(text, use_transformer=use_transformers)
    now = time.time()
    nid = f"nov-{uuid.uuid4().hex[:14]}"
    phash = hashlib.sha256(
        (semantic_fingerprint(text) + topology_signature(graph_expansion)).encode()
    ).hexdigest()[:40]
    return NoveltyFingerprint(
        novelty_id=nid,
        semantic_fingerprint=semantic_fingerprint(text),
        topology_signature=topology_signature(graph_expansion),
        methodology_fingerprint=methodology_fingerprint(text, methodology_bundle),
        novelty_embedding=emb,
        semantic_entropy=semantic_entropy(text),
        probabilistic_hash=phash,
        temporal_id=f"t-{int(now)}-{phash[:8]}",
        user_id=user_id or "",
        workflow_id=workflow_id or "",
        lifecycle=NoveltyLifecycle.QUARANTINED,
        created_ts=now,
    )
