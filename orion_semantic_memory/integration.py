"""Integration helpers — singleton engine, vNext + swarm + MCP entrypoints."""

from __future__ import annotations

import json
import logging
import threading
from typing import TYPE_CHECKING, Any, Dict, List, Optional

from orion_semantic_memory.config import get_semantic_memory_config

if TYPE_CHECKING:
    from orion_semantic_memory.engine import DistributedSemanticMemoryEngine

logger = logging.getLogger("orion.semmem.integration")

_engine: Optional["DistributedSemanticMemoryEngine"] = None
_engine_lock = threading.Lock()


def get_semantic_memory_engine() -> Optional["DistributedSemanticMemoryEngine"]:
    """Return shared engine or None when ADSM disabled (thread-safe lazy init)."""
    global _engine
    cfg = get_semantic_memory_config()
    if not cfg.enabled:
        return None
    with _engine_lock:
        if _engine is None:
            from orion_semantic_memory.engine import DistributedSemanticMemoryEngine

            _engine = DistributedSemanticMemoryEngine(cfg)
        return _engine


async def shutdown_semantic_memory_engine() -> None:
    global _engine
    with _engine_lock:
        if _engine is not None:
            try:
                await _engine.close()
            except Exception as exc:
                logger.debug("semmem shutdown: %s", exc)
        _engine = None


async def augment_vnext_memory_context(
    *,
    existing: str,
    topic: str,
    user_id: str,
    workflow_id: str,
    qipsr_analysis: Optional[Dict[str, Any]] = None,
) -> str:
    eng = get_semantic_memory_engine()
    if eng is None or not workflow_id:
        return existing
    try:
        aux = await eng.augment_context(
            topic=topic,
            user_id=user_id,
            workflow_id=workflow_id,
            pinecone_context=existing,
            qipsr_analysis=qipsr_analysis,
        )
        if not aux:
            return existing
        return (
            existing
            + "\n\n--- ORION semantic memory · distributed auxiliary context ---\n"
            + aux
        ).strip()
    except Exception as exc:
        logger.debug("augment_vnext_memory_context: %s", exc)
        return existing


async def record_vnext_episode(
    *,
    workflow_id: str,
    user_id: str,
    topic: str,
    literature_summary: str,
    gap_dossier: str,
    plan_excerpt: str,
    ontology_registry_key: str,
    qipsr_analysis: Dict[str, Any],
    profiling_stages: Optional[Dict[str, Any]] = None,
    problem_native_locks: Optional[Dict[str, Any]] = None,
) -> None:
    eng = get_semantic_memory_engine()
    if eng is None or not workflow_id:
        return
    try:
        await eng.record_episode(
            workflow_id=workflow_id,
            user_id=user_id,
            topic=topic,
            literature_summary=literature_summary,
            gap_dossier=gap_dossier,
            plan_excerpt=plan_excerpt,
            ontology_registry_key=ontology_registry_key,
            qipsr_analysis=qipsr_analysis,
            extra_payload={
                "profiling": profiling_stages or {},
                "problem_native_locks": problem_native_locks or {},
            },
        )
        u_trace = []
        if isinstance(qipsr_analysis, dict):
            u = qipsr_analysis.get("uncertainty")
            if isinstance(u, (int, float)):
                u_trace.append(float(u))
        bundle = json.dumps(
            {"stages": profiling_stages or {}, "topic": topic[:500]},
            default=str,
        )[:12_000]
        await eng.save_replay_snapshot(
            workflow_id=workflow_id,
            topic=topic,
            stages=[{"name": "post_store", "payload_keys": list((profiling_stages or {}).keys())[:24]}],
            uncertainty_trace=u_trace,
            compressed_bundle=bundle,
        )
    except Exception as exc:
        logger.debug("record_vnext_episode: %s", exc)


async def record_swarm_memory_share(
    *,
    parent_workflow_id: str,
    swarm_workflow_id: str,
    swarm_result: Dict[str, Any],
) -> None:
    eng = get_semantic_memory_engine()
    if eng is None or not parent_workflow_id:
        return
    try:
        await eng.record_swarm_shared(
            workflow_id=parent_workflow_id,
            swarm_workflow_id=swarm_workflow_id,
            swarm_result=swarm_result,
        )
    except Exception as exc:
        logger.debug("record_swarm_memory_share: %s", exc)


async def memory_documents_for_retrieval(
    query: str,
    topic: str,
    user_id: str,
    workflow_id: str = "",
) -> List[Dict[str, Any]]:
    """Token-efficient doc chunks for QIPSR probabilistic retrieval."""
    eng = get_semantic_memory_engine()
    if eng is None:
        return []
    out: List[Dict[str, Any]] = []
    try:
        aux = await eng.augment_context(
            topic=topic or query,
            user_id=user_id,
            workflow_id=workflow_id or "retrieval-local",
            pinecone_context="",
            qipsr_analysis=None,
            token_budget=256,
        )
        for i, chunk in enumerate((aux or "").split("\n\n")):
            c = chunk.strip()
            if len(c) > 40:
                out.append({"id": f"adsm-{i}", "text": c, "metadata": {"source": "orion_semantic_memory"}})
    except Exception as exc:
        logger.debug("memory_documents_for_retrieval: %s", exc)
    return out
