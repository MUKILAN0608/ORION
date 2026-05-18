"""vNext / swarm / API integration for HGFC."""

from __future__ import annotations

import logging
import threading
from typing import Any, Dict, List, Optional

from orion_semantic_cognition.config import get_hgfc_config

logger = logging.getLogger("orion.hgfc.integration")

_engine = None
_lock = threading.Lock()


def get_hgfc_engine():
    from orion_semantic_cognition.engine import HybridSemanticCognitionEngine

    global _engine
    cfg = get_hgfc_config()
    if not cfg.enabled:
        return None
    with _lock:
        if _engine is None:
            _engine = HybridSemanticCognitionEngine(cfg)
        return _engine


async def shutdown_hgfc_engine() -> None:
    global _engine
    with _lock:
        if _engine is not None:
            try:
                await _engine.close()
            except Exception as exc:
                logger.debug("hgfc shutdown: %s", exc)
        _engine = None


async def hgfc_augment_memory_context(
    existing: str,
    *,
    topic: str,
    user_id: str,
    workflow_id: str,
    ranked_refs: Optional[List[Dict[str, Any]]] = None,
    qipsr_analysis: Optional[Dict[str, Any]] = None,
) -> str:
    """Prefer HGFC hybrid retrieval over plain ADSM when enabled."""
    cfg = get_hgfc_config()
    eng = get_hgfc_engine()
    if eng is None:
        if cfg.prefer_over_adsm:
            try:
                from orion_semantic_memory.integration import augment_vnext_memory_context

                return await augment_vnext_memory_context(
                    existing=existing,
                    topic=topic,
                    user_id=user_id,
                    workflow_id=workflow_id,
                    qipsr_analysis=qipsr_analysis,
                )
            except Exception:
                pass
        return existing
    try:
        return await eng.merge_context_for_vnext(
            existing,
            topic=topic,
            user_id=user_id,
            workflow_id=workflow_id,
            ranked_refs=ranked_refs,
            qipsr_analysis=qipsr_analysis,
        )
    except Exception as exc:
        logger.warning("hgfc_augment_memory_context: %s", exc)
        return existing


async def hgfc_govern_gap_novelty(
    *,
    novelty_text: str,
    gap_text: str,
    user_id: str,
    workflow_id: str,
    ranked_refs: Optional[List[Dict[str, Any]]] = None,
    methodology_bundle: Optional[Dict[str, Any]] = None,
    literature_intelligence: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    eng = get_hgfc_engine()
    if eng is None:
        return {"enabled": False}
    combined = f"{gap_text}\n\n{novelty_text}"
    return await eng.govern_novelty_output(
        novelty_text=combined,
        user_id=user_id,
        workflow_id=workflow_id,
        ranked_refs=ranked_refs,
        methodology_bundle=methodology_bundle,
        literature_intelligence=literature_intelligence,
    )


async def hgfc_record_swarm(workflow_id: str, state: Dict[str, Any]) -> None:
    eng = get_hgfc_engine()
    if eng is None:
        return
    await eng.record_swarm_ephemeral(workflow_id, state)


def hgfc_metrics_snapshot() -> Dict[str, Any]:
    eng = get_hgfc_engine()
    if eng is None:
        return {"enabled": False}
    return {"enabled": True, "metrics": eng.metrics_snapshot()}
