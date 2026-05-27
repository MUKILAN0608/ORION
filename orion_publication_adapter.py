"""Compatibility adapter and publication-quality helpers for ORION X."""

from __future__ import annotations

import re
from typing import Any, Dict, List, Tuple

from report.publication_style import apply_publication_naturalization, detect_governance_leakage

_FORBIDDEN_VISIBLE = (
    "validator-first",
    "execution gate",
    "trust gate",
    "governance advisory",
    "pipeline warning",
    "pre_generation_gate",
    "ontology_native_clustering",
    "mission-derived benchmark family",
    "explicit dataset required",
    "rollback incompatible modules",
    "reload mission ontology",
    "gap_pending_from_literature",
    "PLAN SYNTHESIS BLOCKED",
    "GAP SYNTHESIS BLOCKED",
    "NOVELTY BLOCKED",
    "synthesis halted",
    "execution halted",
)


def _overlap_key(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(text or "").strip().lower())


def audit_publication_contracts(payload: Dict[str, Any]) -> Dict[str, Any]:
    issues: List[str] = []
    gap = payload.get("research_gap_contract") or {}
    methodology = payload.get("methodology_blueprint") or {}
    novelty = str(payload.get("novelty") or payload.get("novelty_validation") or "")
    gap_text = " ".join(
        [
            str(gap.get("summary") or ""),
            str(gap.get("current_limitation") or ""),
            str(gap.get("operational_consequence") or ""),
            str(gap.get("scientific_weakness") or ""),
            str(gap.get("unresolved_challenge") or ""),
        ]
    ).strip()
    method_text = " ".join(
        [
            str(step.get("title") or "")
            for step in list(methodology.get("steps") or [])
        ]
    ).strip()
    if _overlap_key(gap_text) and _overlap_key(method_text):
        issues.append("gap_and_methodology_sections_share_overlapping_claims")
    if _overlap_key(gap_text) and _overlap_key(novelty):
        issues.append("novelty_reuses_gap_language_without_distinct_evidence framing")
    return issues


def validate_publication_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    issues: List[str] = []
    report = str(payload.get("final_report") or payload.get("research_proposal_markdown") or "")
    if detect_governance_leakage(report):
        issues.append("governance_leakage_detected_in_visible_report")
    if not report.strip():
        issues.append("final_report_empty")
    return {"issues": issues}


def build_legacy_compatible_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    topic = str(payload.get("topic") or "Research mission")
    overview = payload.get("overview_contract") or {}
    gap_contract = payload.get("research_gap_contract") or {}
    methodology = payload.get("methodology_blueprint") or {}
    dashboard = payload.get("dashboard_contract") or {}
    literature = payload.get("literature_landscape") or {}
    graph = payload.get("literature_graph") or {}
    domain = payload.get("domain_intelligence") or payload.get("domain_intelligence_lock") or {}
    objectives = list(overview.get("objectives") or [])
    if not objectives:
        goals = payload.get("goals")
        if isinstance(goals, str):
            objectives = [goals] if goals.strip() else []
        elif isinstance(goals, list):
            objectives = [str(item) for item in goals if str(item).strip()]

    final_report = str(payload.get("final_report") or "")
    if not final_report.strip():
        final_report = apply_publication_naturalization(
            final_report,
            topic,
            profile=str(payload.get("report_profile") or ""),
            ontology_lock=payload.get("ontology_lock"),
        )

    legacy = {
        "topic": topic,
        "mission": payload.get("mission"),
        "domain_requirements": payload.get("domain_requirements"),
        "combined_constraints_profile": payload.get("combined_constraints_profile") or {},
        "agent_mode": payload.get("agent_mode"),
        "selected_domains": payload.get("selected_domains") or [],
        "constraints": payload.get("constraints"),
        "goals": payload.get("goals"),
        "tasks": payload.get("tasks") or [],
        "routed_domain_agents": payload.get("routed_domain_agents") or [],
        "publication_readiness": payload.get("publication_readiness"),
        "scopus_recommendations": payload.get("scopus_recommendations"),
        "impact_estimate": payload.get("impact_estimate"),
        "semantic_consistency_signal": payload.get("semantic_consistency_signal"),
        "literature_references": payload.get("literature_references") or payload.get("ranked_references") or [],
        "ranked_references": payload.get("ranked_references") or [],
        "literature_intelligence": payload.get("literature_intelligence") or {},
        "universal_governance": payload.get("universal_governance") or payload.get("universal_core") or {},
        "literature_recency_policy": payload.get("literature_recency_policy") or {},
        "benchmark_intelligence": payload.get("benchmark_intelligence") or {},
        "problem_statement_lock": payload.get("problem_statement_lock") or {},
        "scientific_gap_lock": payload.get("scientific_gap_lock") or {},
        "domain_intelligence": domain,
        "operational_environment_lock": payload.get("operational_environment_lock") or {},
        "infrastructure_assumptions_lock": payload.get("infrastructure_assumptions_lock") or {},
        "failure_memory_lock": payload.get("failure_memory_lock") or {},
        "methodology_signature_lock": payload.get("methodology_signature_lock") or {},
        "benchmark_family_lock": payload.get("benchmark_family_lock") or {},
        "deployment_family_lock": payload.get("deployment_family_lock") or {},
        "previous_failure_memory": payload.get("previous_failure_memory") or {},
        "failure_diagnostics": payload.get("failure_diagnostics"),
        "novelty_validation": payload.get("novelty_validation"),
        "explainability_trace": payload.get("explainability_trace"),
        "integrity_report": payload.get("integrity_report"),
        "hallucination_report": payload.get("hallucination_report"),
        "scientific_council": payload.get("scientific_council"),
        "research_pipeline_warnings": payload.get("research_pipeline_warnings") or [],
        "execution_gate_halted": payload.get("execution_gate_halted"),
        "final_report": final_report,
        "profiling": payload.get("profiling") or {},
        "phase_ledger": payload.get("phase_ledger") or {},
        "execution_lineage": payload.get("execution_lineage") or {},
        "execution_lineage_summary": payload.get("execution_lineage_summary") or {},
        "governance_artifacts": payload.get("governance_artifacts") or {},
        "gap_dossier": gap_contract.get("summary") or payload.get("gap_dossier"),
        "gap_intelligence": payload.get("gap_intelligence") or {},
        "novelty": payload.get("novelty"),
        "plan": payload.get("plan"),
        "evaluation": payload.get("evaluation"),
        "reflection": payload.get("reflection"),
        "rl_gate": payload.get("rl_gate") or {},
        "ontology_alignment_summary": payload.get("ontology_alignment_summary"),
        "pre_generation_gate": payload.get("pre_generation_gate") or {},
        "methodology_reuse_report": payload.get("methodology_reuse_report") or {},
        "report_profile": payload.get("report_profile"),
        "research_gap_contract": gap_contract,
        "methodology_blueprint": methodology,
        "literature_graph": graph,
        "literature_landscape": literature,
        "dashboard_contract": dashboard,
        "overview_contract": overview,
        "output_summary_contract": payload.get("output_summary_contract") or {},
        "domain_testing_contract": payload.get("domain_testing_contract") or {},
        "evidence_ledger": payload.get("evidence_ledger") or {},
        "report_runtime": payload.get("report_runtime") or {},
        "research_proposal_markdown": payload.get("research_proposal_markdown") or final_report,
        "publication_issues": audit_publication_contracts(payload),
    }
    return {**payload, **legacy}
