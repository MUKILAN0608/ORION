"""vNext integration hooks for SaaS governance."""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from orion_saas_governance.config import saas_governance_enabled
from orion_saas_governance.universal_core import UniversalCoreOrchestrator

logger = logging.getLogger("orion.saas.integration")

_orchestrator: Optional[UniversalCoreOrchestrator] = None


def get_saas_orchestrator() -> UniversalCoreOrchestrator:
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = UniversalCoreOrchestrator()
    return _orchestrator


def saas_harden_after_ontology_lock(
    *,
    topic: str,
    routed_agents: List[str],
    ontology_lock: Dict[str, Any],
) -> Dict[str, Any]:
    if not saas_governance_enabled():
        return {"ontology_lock": ontology_lock, "routed_agents": routed_agents}
    out = get_saas_orchestrator().harden_mission(
        topic=topic, routed_agents=routed_agents, ontology_lock=ontology_lock
    )
    return {
        "ontology_lock": out["ontology_lock"],
        "routed_agents": out["routing"].get("routed_agents", routed_agents),
        "saas_routing": out["routing"],
        "saas_ontology_native": out["ontology_native"],
    }


def saas_harden_literature(
    topic: str,
    refs: List[Dict[str, Any]],
    ontology_lock: Dict[str, Any],
) -> Dict[str, Any]:
    if not saas_governance_enabled():
        return {"ranked_refs": refs}
    return get_saas_orchestrator().harden_literature(topic=topic, refs=refs, ontology_lock=ontology_lock)


def saas_post_collapse(
    *,
    semantic_collapse: Dict[str, Any],
    ontology_lock: Dict[str, Any],
    ranked_refs: List[Dict[str, Any]],
    memory_context: str = "",
    topic: str = "",
) -> Dict[str, Any]:
    if not saas_governance_enabled():
        return {"semantic_collapse": semantic_collapse}
    return get_saas_orchestrator().post_semantic_collapse(
        semantic_collapse=semantic_collapse,
        ontology_lock=ontology_lock,
        ranked_refs=ranked_refs,
        memory_context=memory_context,
        topic=topic,
    )


def saas_pre_synthesis(
    text: str,
    ontology_lock: Dict[str, Any],
    semantic_collapse: Dict[str, Any],
    *,
    stage: str = "plan",
    critical: Optional[List[str]] = None,
    advisory: Optional[List[str]] = None,
    memory_context: str = "",
) -> Dict[str, Any]:
    if not saas_governance_enabled():
        return {"sanitized_text": text, "allow_synthesis": True}
    return get_saas_orchestrator().pre_synthesis_gate(
        text=text,
        ontology_lock=ontology_lock,
        semantic_collapse=semantic_collapse,
        stage=stage,
        critical_failures=critical,
        advisory_failures=advisory,
        memory_context=memory_context,
    )


def saas_novelty_wrap(
    novelty_text: str,
    ontology_lock: Dict[str, Any],
    hgfc_result: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    if not saas_governance_enabled():
        return hgfc_result or {}
    from orion_saas_governance.universal_core import universal_novelty_governance_engine

    return universal_novelty_governance_engine(
        novelty_text, ontology_lock, hgfc_result=hgfc_result
    )


def build_saas_grade_report(state: Any) -> Dict[str, Any]:
    """Aggregate universal core dimension scores from vNext state."""
    if not saas_governance_enabled():
        return {"status": "disabled", "engine": "orion_saas_governance"}
    payload = {
        "ontology_lock": getattr(state, "ontology_lock", None) or {},
        "semantic_collapse": getattr(state, "semantic_collapse", None) or {},
        "saas_routing": getattr(state, "saas_routing", None) or {},
        "saas_continuity": getattr(state, "saas_continuity", None) or {},
        "saas_literature": getattr(state, "saas_literature", None) or {},
        "saas_plan_gate": getattr(state, "saas_plan_gate", None) or {},
        "saas_report_gate": getattr(state, "saas_report_gate", None) or {},
    }
    sc = payload["semantic_collapse"]
    if getattr(state, "saas_benchmark_lineage", None):
        sc = {**sc, "benchmark_lineage": state.saas_benchmark_lineage}
        payload["semantic_collapse"] = sc
        payload["saas_benchmark_lineage"] = state.saas_benchmark_lineage
    return get_saas_orchestrator().build_universal_grade_report(payload)


# Universal aliases
universal_harden_mission = saas_harden_after_ontology_lock
universal_harden_literature = saas_harden_literature
universal_post_collapse = saas_post_collapse
universal_pre_synthesis = saas_pre_synthesis
universal_novelty_wrap = saas_novelty_wrap
build_universal_grade_report = build_saas_grade_report
