"""vNext / MCP / Kafka integration for ORION Expansion Layer."""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from orion_expansion.config import expansion_enabled
from orion_expansion.engine import OrionExpansionEngine

logger = logging.getLogger("orion.expansion.integration")

_engine: Optional[OrionExpansionEngine] = None


def get_expansion_engine() -> Optional[OrionExpansionEngine]:
    global _engine
    if not expansion_enabled():
        return None
    if _engine is None:
        _engine = OrionExpansionEngine()
    return _engine


async def expansion_on_workflow_start(
    *,
    topic: str,
    workflow_id: str,
    ontology_lock: Optional[Dict[str, Any]] = None,
    routed_agents: Optional[List[str]] = None,
) -> Dict[str, Any]:
    eng = get_expansion_engine()
    if eng is None:
        return {}
    return await eng.on_workflow_start(
        topic=topic,
        workflow_id=workflow_id,
        ontology_lock=ontology_lock,
        routed_agents=routed_agents,
    )


async def expansion_on_literature(
    *,
    topic: str,
    workflow_id: str,
    ranked_refs: List[Dict[str, Any]],
    ontology_lock: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    eng = get_expansion_engine()
    if eng is None:
        return {}
    return await eng.on_literature_ready(
        topic=topic,
        workflow_id=workflow_id,
        ranked_refs=ranked_refs,
        ontology_lock=ontology_lock,
    )


async def expansion_on_semantic_collapse(
    *,
    semantic_collapse: Dict[str, Any],
    ontology_lock: Dict[str, Any],
    workflow_id: str = "",
) -> Dict[str, Any]:
    eng = get_expansion_engine()
    if eng is None:
        return {}
    return await eng.on_semantic_collapse(
        semantic_collapse=semantic_collapse,
        ontology_lock=ontology_lock,
        workflow_id=workflow_id,
    )


async def expansion_on_complete(
    *,
    workflow_id: str,
    topic: str,
    profiling: Optional[Dict[str, Any]] = None,
    result_payload: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    eng = get_expansion_engine()
    if eng is None:
        return {}
    return await eng.on_complete(
        workflow_id=workflow_id,
        topic=topic,
        profiling=profiling,
        result_payload=result_payload,
    )


async def shutdown_expansion_engine() -> None:
    global _engine
    _engine = None
