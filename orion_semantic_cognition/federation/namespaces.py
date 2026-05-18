"""Federated semantic namespaces — per-user / realm isolation."""

from __future__ import annotations

import hashlib
import re
from typing import Optional

from orion_semantic_cognition.models import MemoryRealm


def _sanitize(token: str, max_len: int = 48) -> str:
    t = re.sub(r"[^a-zA-Z0-9_-]+", "-", (token or "").strip().lower())
    return (t[:max_len].strip("-") or "default")


def namespace_for(
    realm: MemoryRealm,
    *,
    user_id: str = "",
    workflow_id: str = "",
    session_id: str = "",
) -> str:
    """
    Build isolated namespace keys. Generated novelty NEVER uses SHARED_SCIENTIFIC namespace.
    """
    uid = _sanitize(user_id or "anonymous")
    if realm == MemoryRealm.SHARED_SCIENTIFIC:
        return "hgfc:shared:scientific"
    if realm == MemoryRealm.GENERATED_NOVELTY:
        wf = _sanitize(workflow_id or session_id or "session")
        return f"hgfc:novelty:{uid}:{wf}"
    if realm == MemoryRealm.SWARM_WORKING:
        wf = _sanitize(workflow_id or "swarm")
        return f"hgfc:swarm:{wf}"
    # private episodic
    return f"hgfc:private:{uid}"


def pinecone_namespace_for_realm(
    realm: MemoryRealm,
    user_id: str = "",
    workflow_id: str = "",
) -> Optional[str]:
    """Map realm to Pinecone namespace — None means do not upsert to shared index."""
    if realm == MemoryRealm.SHARED_SCIENTIFIC:
        return None  # use default memmory namespace rules for validated cycles only
    if realm == MemoryRealm.GENERATED_NOVELTY:
        return namespace_for(realm, user_id=user_id, workflow_id=workflow_id)
    if realm == MemoryRealm.PRIVATE_EPISODIC:
        return namespace_for(realm, user_id=user_id)
    return None  # swarm: no pinecone


def realm_allows_vector_ingest(realm: MemoryRealm, *, validated: bool = False) -> bool:
    if realm == MemoryRealm.GENERATED_NOVELTY:
        return False
    if realm == MemoryRealm.SWARM_WORKING:
        return False
    if realm == MemoryRealm.SHARED_SCIENTIFIC:
        return validated
    return True


def partition_key(text: str, buckets: int = 16) -> int:
    h = hashlib.sha256(text.encode("utf-8")).hexdigest()
    return int(h[:8], 16) % max(1, buckets)
