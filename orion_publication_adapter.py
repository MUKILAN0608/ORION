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

_FORBIDDEN_GAP_VISIBLE = (
    "underrepresented ecosystems",
    "authority signal",
    "evidence threshold",
    "benchmark risks remain unresolved",
    "deployment family",
    "mission native fusion deployment",
    "mission_native_fusion_deployment",
    "multimodal_ai",
    "ai coordination systems",
    "forecasting intelligence",
    "scientific modeling systems",
    "diagnostic learning systems",
    "cross-domain metric inheritance",
    "real time claim",
    "orchestration diagnostics",
    "governance advisory",
    "suppression gate",
    "execution halted",
    "rollback modules",
    "pipeline power",
    "canonical contract",
    "diagnostic evidence analytics",
    "imaging delineation intelligence",
    "framework intelligence",
    "underrepresented ecosystems",
)


def _humanize_contract_text(text: str) -> str:
    v = re.sub(r"[_-]+", " ", str(text or "")).strip()
    v = re.sub(r"\s+", " ", v)
    return v


def _sanitize_gap_visible_text(text: str) -> str:
    lines = []
    for raw in str(text or "").splitlines():
        line = _humanize_contract_text(raw)
        if not line:
            continue
        low = line.lower()
        if any(tok in low for tok in _FORBIDDEN_GAP_VISIBLE):
            continue
        lines.append(line)
    return "\n".join(lines).strip()


_GENERIC_CLUSTER_RE = re.compile(
    r"(forecasting intelligence|forecasting analytics|diagnostic learning|diagnostic evidence analytics|"
    r"imaging delineation|scientific modeling systems|framework intelligence|"
    r"traffic congestion.*occupancy|ai coordination|variant\s*\d+|\s\d+$)",
    re.I,
)


def _sanitize_cluster_label(label: str, *, topic: str = "") -> str:
    low = str(label or "").lower()
    if _GENERIC_CLUSTER_RE.search(low):
        return ""
    if any(tok in low for tok in _FORBIDDEN_GAP_VISIBLE):
        return ""
    cleaned = _humanize_contract_text(label)
    if _GENERIC_CLUSTER_RE.search(cleaned):
        return ""
    if "variant" in low:
        cleaned = re.sub(r"(?i)\bvariant\s*\d*\b", "", cleaned).strip()
    return re.sub(r"\s+", " ", cleaned).strip()


def _fallback_cluster_names(topic: str, domain_family: str = "") -> List[str]:
    t = str(topic or "").lower()
    family = str(domain_family or "").lower()
    if family == "aviation_intelligence" or any(
        k in t for k in ("aircraft", "runway", "ads-b", "atc", "airspace", "flight", "air traffic")
    ):
        return [
            "Real-Time Air Traffic Congestion Prediction",
            "Weather-Aware Airspace Coordination",
            "Runway Occupancy and Scheduling Analytics",
            "ADS-B Trajectory and ATC Coordination",
        ]
    if family in {"industrial_phm", "climate_systems"} or any(
        k in t for k in ("ppe", "factory", "worker", "industrial safety", "hazard", "osha")
    ):
        return [
            "Real-Time PPE Compliance Monitoring",
            "Hazard-Aware Worker Safety Analytics",
            "Factory Floor Vision and Risk Detection",
            "Edge-Deployed Occupational Safety Systems",
        ]
    if family in {"cybersecurity", "networking"} or any(
        k in t for k in ("soc", "edr", "threat", "intrusion", "siem", "xdr", "mitre")
    ):
        return [
            "Enterprise SOC Threat Correlation",
            "EDR-Centric Attack Chain Detection",
            "Network Flow Anomaly Analytics",
            "Analyst Triage and Containment Workflows",
        ]
    if family == "medical_imaging" or any(k in t for k in ("radiology", "mri", "ct", "histopathology", "clinical")):
        return [
            "Clinical Imaging Lesion Detection",
            "Multi-Site Radiology Generalization",
            "Uncertainty-Aware Diagnostic Support",
            "Deployment-Safe Clinical Workflow Integration",
        ]
    return [
        "Domain-Native Operational Modeling",
        "Deployment-Aware Decision Analytics",
        "Benchmark-Grounded Scientific Evaluation",
        "Uncertainty-Aware Production Reasoning",
    ]


def _extract_cluster_names(payload: Dict[str, Any], topic: str) -> List[str]:
    domain = payload.get("domain_intelligence") or payload.get("domain_intelligence_lock") or {}
    family = str(domain.get("canonical_family") or "")
    names: List[str] = []
    bundle = payload.get("methodology_bundle") or {}
    for item in list(bundle.get("clusters") or []):
        label = str((item or {}).get("label") or "").strip()
        label = _sanitize_cluster_label(label, topic=topic)
        if label and label not in names:
            names.append(label)
    lit = payload.get("literature_intelligence") or {}
    for item in list(lit.get("literature_clusters") or []):
        if isinstance(item, dict):
            label = str(item.get("label") or item.get("name") or "").strip()
        else:
            label = str(item).strip()
        label = _sanitize_cluster_label(label, topic=topic)
        if label and label not in names:
            names.append(label)
    if names:
        return names[:12]
    return _fallback_cluster_names(topic, family)


def _normalize_plan_from_problem_gap_constraints(payload: Dict[str, Any]) -> str:
    topic = str(payload.get("topic") or "").strip()
    plan = str(payload.get("plan") or "").strip()
    problem = str(((payload.get("problem_statement_lock") or {}).get("statement")) or "").strip()
    gap = str(payload.get("gap_dossier") or ((payload.get("scientific_gap_lock") or {}).get("summary")) or "").strip()
    gap = _humanize_contract_text(gap)
    constraints = _humanize_contract_text(str(payload.get("constraints") or "").strip())

    if not problem:
        problem = topic

    header = (
        "Problem-Driven Methodology (from problem statement, gap, and constraints)\n"
        f"- Problem statement: {problem}\n"
        f"- Scientific gap: {gap or 'Operational and benchmark bottlenecks remain unresolved.'}\n"
        f"- Active constraints: {constraints or 'Apply deployment-safe and benchmark-native constraints.'}"
    ).strip()

    base = plan or str(payload.get("research_proposal_markdown") or "")
    if "Problem-Driven Methodology (from problem statement, gap, and constraints)" in base:
        parts = base.split("\n\n", 1)
        base = parts[1].strip() if len(parts) > 1 else ""

    return (header + ("\n\n" + base if base else "")).strip()


def _normalize_gap_from_literature(payload: Dict[str, Any]) -> str:
    topic = str(payload.get("topic") or "").strip()
    refs = list(payload.get("ranked_references") or payload.get("literature_references") or [])
    lit = payload.get("literature_intelligence") or {}
    gap_contract = payload.get("research_gap_contract") or {}
    existing = _sanitize_gap_visible_text(str(gap_contract.get("summary") or payload.get("gap_dossier") or "").strip())

    limitations: List[str] = []
    for ref in refs[:12]:
        if not isinstance(ref, dict):
            continue
        for key in ("drawback", "limitations", "benchmark_limitations", "operational_limitations", "methodology_limitations"):
            raw = ref.get(key)
            if isinstance(raw, str) and raw.strip():
                s = raw.strip()
                if s not in limitations:
                    limitations.append(s)
            elif isinstance(raw, list):
                for item in raw:
                    s = str(item or "").strip()
                    if s and s not in limitations:
                        limitations.append(s)
            if len(limitations) >= 6:
                break
        if len(limitations) >= 6:
            break

    bench_gaps = list(lit.get("benchmark_gaps") or [])[:3]
    deploy_gaps = list(lit.get("deployment_gaps") or [])[:3]
    method_gaps = list(lit.get("methodology_gaps") or [])[:3]

    if not (limitations or bench_gaps or deploy_gaps or method_gaps):
        return existing

    lines = [
        f"Literature-grounded gap for {topic}:",
        "- Operational bottleneck: " + (limitations[0] if limitations else "Current methods show unstable behavior under real-world operating shifts."),
        "- Benchmark limitation: " + (str(bench_gaps[0]) if bench_gaps else "Comparisons remain weak against mission-native baselines."),
        "- Deployment instability: " + (str(deploy_gaps[0]) if deploy_gaps else "Runtime assumptions are underspecified for field deployment."),
        "- Methodology weakness: " + (str(method_gaps[0]) if method_gaps else "Evidence indicates limited robustness and OOD validation."),
    ]
    if limitations[1:3]:
        lines.append("- Additional literature limitations: " + "; ".join(limitations[1:3]))
    if existing and existing not in "\n".join(lines):
        lines.append("")
        lines.append("Structured gap summary:")
        lines.append(existing[:1000])
    return _sanitize_gap_visible_text("\n".join(lines).strip())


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
    cluster_names = _extract_cluster_names(payload, topic)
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
        "gap_dossier": _sanitize_gap_visible_text(str(gap_contract.get("summary") or payload.get("gap_dossier") or "")),
        "research_gap_contract": {**gap_contract, "summary": _sanitize_gap_visible_text(str(gap_contract.get("summary") or ""))},
        "gap_intelligence": payload.get("gap_intelligence") or {},
        "novelty": payload.get("novelty"),
        "plan": _normalize_plan_from_problem_gap_constraints(payload),
        "evaluation": payload.get("evaluation"),
        "reflection": payload.get("reflection"),
        "rl_gate": payload.get("rl_gate") or {},
        "ontology_alignment_summary": payload.get("ontology_alignment_summary"),
        "pre_generation_gate": payload.get("pre_generation_gate") or {},
        "methodology_reuse_report": payload.get("methodology_reuse_report") or {},
        "report_profile": payload.get("report_profile"),
        "methodology_blueprint": methodology,
        "methodology_bundle": payload.get("methodology_bundle") or {"clusters": [{"label": n, "count": 1} for n in cluster_names]},
        "cluster_names": cluster_names,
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
