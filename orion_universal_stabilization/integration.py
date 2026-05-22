"""vNext integration — universal core stabilization hooks."""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from orion_universal_stabilization.config import stabilization_enabled
from orion_universal_stabilization.orchestrator import UniversalCoreStabilizationOrchestrator

logger = logging.getLogger("orion.universal_stabilization")

_orchestrator: Optional[UniversalCoreStabilizationOrchestrator] = None


def get_stabilization_orchestrator() -> UniversalCoreStabilizationOrchestrator:
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = UniversalCoreStabilizationOrchestrator()
    return _orchestrator


def stabilize_after_ontology_lock(
    *,
    topic: str,
    routed_agents: List[str],
    ontology_lock: Dict[str, Any],
) -> Dict[str, Any]:
    if not stabilization_enabled():
        return {"ontology_lock": ontology_lock, "routed_agents": routed_agents}
    try:
        out = get_stabilization_orchestrator().stabilize_mission(
            topic=topic,
            routed_agents=routed_agents,
            ontology_lock=ontology_lock,
        )
        return {
            "ontology_lock": out["ontology_lock"],
            "routed_agents": out["routed_agents"],
            "universal_stabilization": {
                "two_stage_router": out.get("two_stage_router"),
                "hard_ontology_lock": out.get("hard_ontology_lock"),
                "priority_order": out.get("priority_order"),
            },
        }
    except Exception as exc:
        logger.warning("stabilize_after_ontology_lock skipped: %s", exc)
        return {"ontology_lock": ontology_lock, "routed_agents": routed_agents}


def stabilize_memory(
    memory_context: str,
    ontology_lock: Dict[str, Any],
) -> Dict[str, Any]:
    if not stabilization_enabled():
        return {"memory_context": memory_context}
    try:
        eq = get_stabilization_orchestrator().stabilize_memory(memory_context, ontology_lock)
        return {
            "memory_context": eq.get("sanitized_memory", memory_context),
            "embedding_quarantine": eq,
        }
    except Exception as exc:
        logger.warning("stabilize_memory skipped: %s", exc)
        return {"memory_context": memory_context}


def stabilize_literature(
    topic: str,
    refs: List[Dict[str, Any]],
    ontology_lock: Dict[str, Any],
) -> Dict[str, Any]:
    if not stabilization_enabled():
        return {"ranked_refs": refs}
    try:
        lit = get_stabilization_orchestrator().stabilize_literature(topic, refs, ontology_lock)
        return {
            "ranked_refs": lit.get("ranked_refs", refs),
            "literature_stabilization": lit,
        }
    except Exception as exc:
        logger.warning("stabilize_literature skipped: %s", exc)
        return {"ranked_refs": refs}


def stabilize_post_collapse(
    *,
    semantic_collapse: Dict[str, Any],
    ontology_lock: Dict[str, Any],
    memory_context: str = "",
    topic: str = "",
) -> Dict[str, Any]:
    if not stabilization_enabled():
        return {"semantic_collapse": semantic_collapse}
    try:
        return get_stabilization_orchestrator().stabilize_post_collapse(
            semantic_collapse=semantic_collapse,
            ontology_lock=ontology_lock,
            memory_context=memory_context,
            topic=topic,
        )
    except Exception as exc:
        logger.warning("stabilize_post_collapse skipped: %s", exc)
        return {"semantic_collapse": semantic_collapse}


def stabilize_pre_synthesis(
    *,
    text: str,
    topic: str,
    ontology_lock: Dict[str, Any],
    semantic_collapse: Dict[str, Any],
    ranked_refs: Optional[List[Dict[str, Any]]] = None,
    memory_context: str = "",
    rl_gate: Optional[Dict[str, Any]] = None,
    critical_failures: Optional[List[str]] = None,
    state: Any = None,
    stage: str = "plan",
) -> Dict[str, Any]:
    if not stabilization_enabled():
        return {"sanitized_text": text, "allow_synthesis": True}
    try:
        return get_stabilization_orchestrator().stabilize_pre_synthesis(
            text=text,
            topic=topic,
            ontology_lock=ontology_lock,
            semantic_collapse=semantic_collapse,
            ranked_refs=ranked_refs,
            memory_context=memory_context,
            rl_gate=rl_gate,
            critical_failures=critical_failures,
            state=state,
            stage=stage,
        )
    except Exception as exc:
        logger.warning("stabilize_pre_synthesis skipped: %s", exc)
        return {"sanitized_text": text, "allow_synthesis": True}


def stabilize_novelty(
    novelty_text: str,
    ontology_lock: Dict[str, Any],
    *,
    hgfc_result: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    if not stabilization_enabled():
        return {}
    try:
        return get_stabilization_orchestrator().govern_novelty(
            novelty_text, ontology_lock, hgfc_result=hgfc_result
        )
    except Exception as exc:
        logger.warning("stabilize_novelty skipped: %s", exc)
        return {}
