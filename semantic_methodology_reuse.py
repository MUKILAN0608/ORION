from __future__ import annotations

import time
from typing import Any, Dict, List, Optional

from orion_semantic_cognition.config import get_hgfc_config
from orion_semantic_cognition.models import NoveltyFingerprint, NoveltyLifecycle
from orion_semantic_cognition.novelty.fingerprint import (
    embed_text_deterministic,
    methodology_fingerprint,
    semantic_entropy,
    semantic_fingerprint,
    topology_signature,
)
from orion_semantic_cognition.novelty.governance import NoveltyGovernanceEngine


def _fingerprint_from_text(
    text: str,
    *,
    user_id: str = "",
    workflow_id: str = "",
    methodology_bundle: Optional[Dict[str, Any]] = None,
) -> NoveltyFingerprint:
    cfg = get_hgfc_config()
    emb = embed_text_deterministic(text or "", dim=cfg.embedding_dim)
    now = time.time()
    return NoveltyFingerprint(
        novelty_id=f"reuse-{abs(hash((text or '')[:200]))}",
        semantic_fingerprint=semantic_fingerprint(text or ""),
        topology_signature=topology_signature([]),
        methodology_fingerprint=methodology_fingerprint(text or "", methodology_bundle),
        novelty_embedding=emb,
        semantic_entropy=semantic_entropy(text or ""),
        probabilistic_hash=semantic_fingerprint(text or ""),
        temporal_id=f"reuse-{int(now)}",
        user_id=user_id,
        workflow_id=workflow_id,
        lifecycle=NoveltyLifecycle.QUARANTINED,
        created_ts=now,
        metadata={},
    )


def assess_semantic_methodology_reuse(
    *,
    topic: str,
    text: str,
    methodology_bundle: Optional[Dict[str, Any]] = None,
    previous_failure_memory: Optional[Dict[str, Any]] = None,
    user_id: str = "",
    workflow_id: str = "",
    strict_lifecycle: bool = True,
) -> Dict[str, Any]:
    payload = f"{topic}\n{text}".strip()
    current = _fingerprint_from_text(
        payload,
        user_id=user_id,
        workflow_id=workflow_id,
        methodology_bundle=methodology_bundle,
    )
    priors: List[NoveltyFingerprint] = []
    for match in list((previous_failure_memory or {}).get("matches") or [])[:12]:
        prior_text = str(match.get("signature_text") or match.get("text") or "").strip()
        if not prior_text:
            continue
        priors.append(_fingerprint_from_text(prior_text))
    for term in list((previous_failure_memory or {}).get("blocked_terms") or [])[:12]:
        priors.append(_fingerprint_from_text(str(term)))

    cfg = get_hgfc_config()
    engine = NoveltyGovernanceEngine(cfg)
    if priors:
        engine.register_history(priors)
    verdict = engine.assess(
        current,
        prior_fps=priors,
        field_saturation=min(1.0, len((methodology_bundle or {}).get("clusters") or []) / 8.0),
        graph_saturation=0.0,
    )
    blocked_terms = [str(t).strip().lower() for t in ((previous_failure_memory or {}).get("blocked_terms") or [])[:12]]
    lifecycle_markers = ("collect", "prepare", "train", "validate", "deploy")
    lowered = payload.lower()
    disguised_lifecycle = strict_lifecycle and sum(1 for token in lifecycle_markers if token in lowered) >= 3
    blocked_term_hits = [term for term in blocked_terms if term and term in lowered]
    accepted = verdict.accepted and not disguised_lifecycle and not blocked_term_hits
    reasons = list(verdict.reasons)
    if disguised_lifecycle:
        reasons.append("generic_lifecycle_semantic_pattern_detected")
    for term in blocked_term_hits[:6]:
        reasons.append(f"previous_failure_term_reused:{term}")
    return {
        "accepted": accepted,
        "collision_probability": verdict.collision_probability,
        "originality_score": verdict.originality_score,
        "recursive_risk": verdict.recursive_risk,
        "reasons": reasons[:12],
        "nearest_prior_similarity": verdict.nearest_prior_similarity,
        "blocked_term_hits": blocked_term_hits[:8],
    }
