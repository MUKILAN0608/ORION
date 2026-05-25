"""
ORION X orchestration-governance facade for vNext pipeline gates.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional


def run_pipeline_governance_gate(
    *,
    stage: str,
    topic: str,
    ontology_lock: Optional[Dict[str, Any]] = None,
    plan: str = "",
    gap_text: str = "",
    report_text: str = "",
    literature_summary: str = "",
    cluster_labels: Optional[List[str]] = None,
    ranked_refs: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    try:
        from config.orion_x_zero_contamination import run_zero_contamination_audit

        audit = run_zero_contamination_audit(
            topic=topic,
            plan=plan,
            gap_text=gap_text,
            report_text=report_text,
            literature_summary=literature_summary,
            cluster_labels=cluster_labels,
            ontology_lock=ontology_lock,
            ranked_refs=ranked_refs,
        )
        audit["stage"] = stage
        return audit
    except ImportError:
        pass
    try:
        from config.orion_x_enterprise_core import run_enterprise_orchestration_audit

        audit = run_enterprise_orchestration_audit(
            topic=topic,
            plan=plan,
            gap_text=gap_text,
            report_text=report_text,
            literature_summary=literature_summary,
            cluster_labels=cluster_labels,
            ontology_lock=ontology_lock,
            ranked_refs=ranked_refs,
        )
        audit["stage"] = stage
        return audit
    except ImportError:
        return {"enabled": False, "passed": True, "violations": [], "stage": stage}


def governance_halt_requested(audit: Optional[Dict[str, Any]]) -> bool:
    if not audit:
        return False
    if audit.get("hard_fail_non_bypassable"):
        return True
    return bool(audit.get("halt_recommended"))


def hard_fail_report_if_needed(topic: str, audit: Optional[Dict[str, Any]]) -> str:
    if not governance_halt_requested(audit):
        return ""
    try:
        from config.orion_x_zero_contamination import hard_fail_report_markdown

        return hard_fail_report_markdown(topic, audit or {})
    except ImportError:
        return ""
