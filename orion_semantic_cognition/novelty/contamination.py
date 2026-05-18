"""Semantic contamination filter — quarantine lifecycle enforcement."""

from __future__ import annotations

import logging
from typing import Any, Dict, Optional

from orion_semantic_cognition.federation.quarantine import QuarantineStore
from orion_semantic_cognition.models import NoveltyFingerprint, NoveltyLifecycle
from orion_semantic_cognition.novelty.governance import NoveltyGovernanceEngine

logger = logging.getLogger("orion.hgfc.contamination")


class ContaminationFilter:
    """
    Lifecycle: Generated → Quarantined → Validated → Selectively Integrated
    Generated novelty NEVER directly enters shared scientific vector index.
    """

    def __init__(self, quarantine: QuarantineStore, governance: NoveltyGovernanceEngine) -> None:
        self._q = quarantine
        self._gov = governance

    async def ingest_generated(
        self,
        fp: NoveltyFingerprint,
        verdict: Any,
    ) -> Dict[str, Any]:
        fp.lifecycle = (
            NoveltyLifecycle.QUARANTINED
            if getattr(verdict, "accepted", False) is False or verdict.action != "accept"
            else NoveltyLifecycle.QUARANTINED  # always quarantine first
        )
        fp.metadata["governance"] = verdict.to_dict() if hasattr(verdict, "to_dict") else {}
        await self._q.put(fp)
        return {
            "novelty_id": fp.novelty_id,
            "lifecycle": fp.lifecycle.value,
            "quarantined": True,
            "integrated_to_shared": False,
            "verdict": fp.metadata.get("governance"),
        }

    async def validate_for_integration(self, novelty_id: str) -> bool:
        await self._q.transition(novelty_id, NoveltyLifecycle.VALIDATED)
        return True

    async def mark_rejected(self, novelty_id: str) -> None:
        await self._q.transition(novelty_id, NoveltyLifecycle.REJECTED)

    def block_shared_ingest_message(self) -> str:
        return (
            "[HGFC] Generated novelty is quarantined — not written to shared scientific "
            "retrieval embeddings until explicit validation and selective integration."
        )
