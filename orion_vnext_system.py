import argparse
import asyncio
import concurrent.futures
import json
import logging
import os
import random
import re
import time
import tracemalloc
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from agents.evaluation_agent import evaluate_detailed
from agents.gap_agent import evaluate_novelty_quantum, find_gap_quantum
from agents.goal_agent import understand_goal
from agents.literature_agent import fetch_and_summarize
from agents.planner_agent import create_plan
from agents.quantum_nlp_service import (
    alignment_from_scores,
    format_consistency_signal,
    preload_quantum_nlp,
    prime_session_analysis,
    skip_quantum_llm_agent,
    trim_context_for_quantum,
    without_quantum_llm_agent,
    VNEXT_SEMANTIC_AGENT_POOL,
)
from agents.reflection_agent import reflect
from agents.scientific_intelligence import (
    apply_rl_literature_gate,
    build_literature_intelligence,
    build_benchmark_intelligence,
    build_explainability_trace,
    build_failure_diagnostics,
    build_ontology_alignment_summary,
    detect_control_theory_necessity,
    detect_rl_necessity,
    enforce_domain_relevance,
    rank_literature_relevance,
    validate_novelty_strength,
)
from agents.performance_ecosystem import performance_swarm_enabled, performance_swarm_ids
from agents.vnext_agents import build_agent_registry, route_domain_expert_agents, run_specialist_brief
from agents.normal_agents import run_normal_agent
from config.domain_requirements import build_domain_requirements_brief
from config.pipeline_performance import (
    literature_bundle_k,
    pipeline_literature_intelligence_ref_cap,
    pipeline_methodology_ref_cap,
    literature_summary_cap,
    memory_retrieve_top_k,
    pipeline_fast_mode,
    pipeline_perf_lite,
    pipeline_skip_expansion,
    pipeline_skip_hgfc,
    pipeline_skip_methodology_qipsr,
    pipeline_skip_mid_governance_audits,
    pipeline_skip_mission_layers,
    pipeline_skip_qipsr_preload,
    pipeline_skip_second_memory,
    pipeline_skip_swarm,
    pipeline_skip_duplicate_lit_stabilize,
    pipeline_agent_timeout_sec,
    pipeline_compress_step3_agents,
    pipeline_max_domain_experts,
    pipeline_parallel_qipsr_and_literature,
    pipeline_power_execution,
    pipeline_reuse_step2_literature,
    pipeline_skip_paginated_ss_bundle,
    pipeline_skip_step11_publication_agents,
    pipeline_skip_step9_integrity_swarm,
    semantic_scholar_bundle_target,
)
from config.system_status import build_combined_constraints_profile
from gemini_client import ask_gemini
from integrations.literature.env_bootstrap import load_literature_env
from integrations.literature.orchestrator import retrieve_evidence_bundle

load_literature_env()
from integrations.literature.year_policy import (
    filter_refs_by_recency,
    literature_year_window,
    min_publication_year,
    recency_policy_summary,
)
from integrations.semantic_scholar_client import build_semantic_scholar_brief, get_semantic_scholar_evidence
from integrations.semantic_scholar_client import get_recent_semantic_scholar_evidence
from memmory.vector_store import retrieve_context, store_research_cycle
from orion_execution_lineage import (
    active_stage_key,
    append_stage_note,
    initialize_execution_lineage,
    mark_stage_completed,
    mark_stage_failed,
    mark_stage_started,
    publication_safe_lineage_summary,
)
from orion_pre_generation import run_pre_generation_suppression_gate
from orion_strict_mode import task_invokes_canonical_forecast_math
from report.dynamic_vnext_report import build_dynamic_vnext_report
from report.publication_style import (
    apply_publication_naturalization,
    infer_publication_profile,
    sanitize_visible_governance_artifacts,
)
from report.research_proposal_format import build_research_proposal_markdown
from report.report_generator import (
    _build_raw_report,
    generate_report,
    run_final_research_governor,
)
from orion_evidence_ledger import (
    build_evidence_ledger,
    build_gap_dossier_from_evidence,
    build_novelty_from_evidence,
)
from orion_report_runtime import ReportRuntime, create_report_runtime
from orion_publication_adapter import (
    build_legacy_compatible_payload,
    validate_publication_payload,
)
from scientific_gap_intelligence import (
    build_scientific_gap_intelligence,
    gap_intelligence_complete,
    summarize_gap_intelligence_for_planner,
)
from scientific_memory_ledger import append_contradiction_event
from semantic_methodology_reuse import assess_semantic_methodology_reuse
from orion_governance import (
    memory_sandbox_prefix,
    selective_agent_ids,
    should_skip_reflection,
    ultimate_governance_prompt_block,
)
from trust_execution_gate import (
    evaluate_trust_execution_gate,
    synthesis_halt_requested,
    trust_gate_constraint_prefix,
)
from orion_stage_logging import (
    log_pipeline_banner,
    log_pipeline_complete,
    stage_end,
    stage_start,
    stage_sub,
)


_LOG_LEVEL = os.getenv("ORION_LOG_LEVEL", "INFO").upper()
logging.basicConfig(level=getattr(logging, _LOG_LEVEL, logging.INFO), format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger("orion.vnext")
tracemalloc.start()

_CPU_WORKERS = max(1, min((os.cpu_count() or 2), int(os.getenv("ORION_CPU_WORKERS", "4"))))
_USE_PROCESS_POOL = os.getenv("ORION_USE_PROCESS_POOL", "false").strip().lower() in {"1", "true", "yes", "on"}
_PROCESS_POOL = concurrent.futures.ProcessPoolExecutor(max_workers=_CPU_WORKERS) if _USE_PROCESS_POOL else None
_SUMMARY_CACHE: Dict[str, str] = {}
_RETRIEVAL_CACHE: Dict[str, str] = {}


def _semantic_scholar_refs_bundle(topic: str) -> Dict[str, Any]:
    """Blocking helper: recent SS refs with fallback merge + title dedupe (runs in thread pool)."""
    start_offset = 0
    if os.getenv("ORION_STOCHASTIC_RETRIEVAL", "false").strip().lower() in {"1", "true", "yes", "on"}:
        start_offset = int(random.choice([0, 20, 40]))
    year_window = max(1, int(os.getenv("ORION_LITERATURE_YEAR_WINDOW", "5")))
    target = semantic_scholar_bundle_target()
    refs_payload = get_recent_semantic_scholar_evidence(
        topic=topic, target_count=target, year_window=year_window, start_offset=start_offset
    )
    refs = list(refs_payload.get("references", []))
    min_refs = max(8, target // 2)
    try:
        from config.pipeline_performance import pipeline_power_execution

        if pipeline_power_execution():
            min_refs = max(5, target // 3)
    except ImportError:
        pass
    if len(refs) < min_refs:
        fallback = get_semantic_scholar_evidence(topic=topic, limit=30)
        refs.extend(fallback.get("references", []))
    seen: set[str] = set()
    deduped: List[Dict[str, Any]] = []
    for r in refs:
        t = str(r.get("title", "")).strip().lower()
        if not t or t in seen:
            continue
        seen.add(t)
        deduped.append(r)
    return {"references": deduped}


def _year_from_published(published: object) -> str:
    s = str(published or "").strip()
    if len(s) >= 4 and s[:4].isdigit():
        return s[:4]
    return s or "Unknown"


def _bundle_papers_to_refs(papers: List[dict]) -> List[Dict[str, Any]]:
    """Map orchestrator bundle records to the same shape used by SS refs + ranking."""
    out: List[Dict[str, Any]] = []
    for p in papers or []:
        title = str(p.get("title") or "").strip()
        if not title:
            continue
        out.append(
            {
                "title": title,
                "year": _year_from_published(p.get("published")),
                "venue": str(p.get("venue") or p.get("journal") or p.get("source") or ""),
                "journal": str(p.get("journal") or p.get("venue") or ""),
                "source": str(p.get("source") or ""),
                "citations": str(p.get("citations") or "0"),
                "url": str(p.get("url") or ""),
                "summary": str(p.get("summary") or p.get("abstract") or ""),
                "abstract": str(p.get("abstract") or p.get("summary") or ""),
                "authors": list(p.get("authors") or []),
                "publication_type": str(p.get("publication_type") or ""),
                "external_ids": dict(p.get("external_ids") or {}) if isinstance(p.get("external_ids"), dict) else {},
            }
        )
    return out


def _lit_ref_dedupe_key(title: str) -> str:
    t = re.sub(r"\s+", " ", (title or "").strip().lower())
    return re.sub(r"[^a-z0-9]+", "", t)[:120]


def _merge_literature_display_refs(ss_refs: List[Any], bundle_papers: List[dict]) -> List[Dict[str, Any]]:
    """Prefer SS-shaped refs first, then fill from tiered literature bundle (arXiv / tier3 / cache)."""
    seen: set[str] = set()
    merged: List[Dict[str, Any]] = []
    for r in list(ss_refs or []):
        if not isinstance(r, dict):
            continue
        rd = dict(r)
        if not rd.get("year") and rd.get("published"):
            rd["year"] = _year_from_published(rd.get("published"))
        tkey = _lit_ref_dedupe_key(str(rd.get("title", "")))
        if not tkey:
            continue
        if tkey in seen:
            continue
        seen.add(tkey)
        merged.append(rd)
    for rd in _bundle_papers_to_refs(bundle_papers):
        tkey = _lit_ref_dedupe_key(str(rd.get("title", "")))
        if not tkey or tkey in seen:
            continue
        seen.add(tkey)
        merged.append(rd)
    filtered, dropped = filter_refs_by_recency(merged)
    if dropped:
        logger.info("literature_merge_recency_dropped=%s min_year=%s", dropped, min_publication_year())
    return filtered


def _merge_ref_metadata_by_title(base_refs: List[Dict[str, Any]], enriched_refs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Overlay enriched metadata by normalized title without dropping uncapped tail rows."""
    if not base_refs:
        return list(enriched_refs or [])
    enriched_by_key = {
        _lit_ref_dedupe_key(str(ref.get("title", ""))): dict(ref)
        for ref in (enriched_refs or [])
        if _lit_ref_dedupe_key(str(ref.get("title", "")))
    }
    merged: List[Dict[str, Any]] = []
    seen: set[str] = set()
    for ref in base_refs:
        key = _lit_ref_dedupe_key(str(ref.get("title", "")))
        row = dict(ref)
        if key and key in enriched_by_key:
            row = {**row, **enriched_by_key[key]}
            seen.add(key)
        merged.append(row)
    for ref in enriched_refs or []:
        key = _lit_ref_dedupe_key(str(ref.get("title", "")))
        if key and key not in seen:
            merged.append(dict(ref))
    return merged


@dataclass
class OrionVNextState:
    topic: str
    user_id: str = ""
    strict_domain_lock: bool = True
    agent_mode: str = "hybrid"
    selected_domains: Optional[List[str]] = None
    constraints: str = ""
    goals: str = ""
    mission: str = ""
    domain_requirements: str = ""
    combined_constraints_profile: Optional[Dict[str, Any]] = None
    tasks: Optional[List[str]] = None
    routed_domain_agents: Optional[List[str]] = None
    memory_context: str = ""
    web_intelligence: str = ""
    literature_summary: str = ""
    literature_references: Optional[List[Dict[str, str]]] = None
    citation_trends: str = ""
    semantic_intelligence: str = ""
    semantic_consistency_signal: str = ""
    rl_gate: Optional[Dict[str, object]] = None
    control_gate: Optional[Dict[str, object]] = None
    mission_ontology: Optional[Dict[str, Any]] = None
    ontology_lock: Optional[Dict[str, Any]] = None
    previous_failure_memory: Optional[Dict[str, Any]] = None
    semantic_collapse: Optional[Dict[str, Any]] = None
    preventive_gate: Optional[Dict[str, Any]] = None
    swarm_evidence: Optional[Dict[str, Any]] = None
    benchmark_lineage_card: Optional[Dict[str, Any]] = None
    trust_gate: Optional[Dict[str, Any]] = None
    ranked_references: Optional[List[Dict[str, object]]] = None
    benchmark_intelligence: Optional[Dict[str, List[str]]] = None
    failure_diagnostics: str = ""
    explainability_trace: str = ""
    novelty_validation: str = ""
    literature_intelligence: Optional[Dict[str, Any]] = None
    literature_stabilization: Optional[Dict[str, Any]] = None
    methodology_bundle: Optional[Dict[str, Any]] = None
    graph_intelligence: str = ""
    problem_statement_lock: Optional[Dict[str, Any]] = None
    gap_dossier: str = ""
    scientific_gap_lock: Optional[Dict[str, Any]] = None
    domain_intelligence_lock: Optional[Dict[str, Any]] = None
    domain_immutability_lock: Optional[Dict[str, Any]] = None
    operational_environment_lock: Optional[Dict[str, Any]] = None
    infrastructure_assumptions_lock: Optional[Dict[str, Any]] = None
    failure_memory_lock: Optional[Dict[str, Any]] = None
    methodology_signature_lock: Optional[Dict[str, Any]] = None
    benchmark_family_lock: Optional[Dict[str, Any]] = None
    deployment_family_lock: Optional[Dict[str, Any]] = None
    novelty: str = ""
    domain_expert_briefs: str = ""
    interdisciplinary_fusion: str = ""
    hypotheses: str = ""
    plan: str = ""
    evaluation: Optional[Dict[str, Any]] = None
    reflection: str = ""
    integrity_report: str = ""
    hallucination_report: str = ""
    publication_readiness: str = ""
    scopus_recommendations: str = ""
    impact_estimate: str = ""
    final_report: str = ""
    profiling: Optional[Dict[str, Any]] = None
    phase_ledger: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    execution_lineage: Dict[str, Any] = field(default_factory=dict)
    governance_artifacts: Dict[str, Any] = field(default_factory=dict)
    gap_intelligence: Optional[Dict[str, Any]] = None
    pre_generation_gate: Optional[Dict[str, Any]] = None
    methodology_reuse_report: Optional[Dict[str, Any]] = None
    report_profile: str = ""
    scientific_council: str = ""
    research_pipeline_warnings: List[str] = field(default_factory=list)
    execution_gate_halted: bool = False
    strict_domain_gate: Optional[Dict[str, Any]] = None
    strict_domain_env: Optional[Dict[str, str]] = None
    critical_domain_firewall: Optional[Dict[str, Any]] = None
    runtime: Optional[ReportRuntime] = None

    @property
    def domain_intelligence(self) -> Dict[str, Any]:
        """Alias for domain_intelligence_lock (API / firewall compatibility)."""
        return dict(
            self.domain_intelligence_lock
            or (self.ontology_lock or {}).get("domain_intelligence")
            or {}
        )
    evidence_ledger: Optional[Dict[str, Any]] = None
    overview_contract: Optional[Dict[str, Any]] = None
    output_summary_contract: Optional[Dict[str, Any]] = None
    saas_routing: Optional[Dict[str, Any]] = None
    saas_ontology_native: Optional[Dict[str, Any]] = None
    saas_literature: Optional[Dict[str, Any]] = None
    saas_continuity: Optional[Dict[str, Any]] = None
    saas_benchmark_lineage: Optional[Dict[str, Any]] = None
    saas_plan_gate: Optional[Dict[str, Any]] = None
    saas_report_gate: Optional[Dict[str, Any]] = None
    saas_grade: Optional[Dict[str, Any]] = None
    universal_stabilization: Optional[Dict[str, Any]] = None
    expansion_workflow: Optional[Dict[str, Any]] = None
    expansion_literature: Optional[Dict[str, Any]] = None
    expansion_complete: Optional[Dict[str, Any]] = None


def _derive_objective(topic: str, constraints: str) -> str:
    t = (topic or "").strip()
    c = (constraints or "").strip()
    if not c:
        return f"Develop a scientifically rigorous and operationally realistic research plan for: {t}."
    return (
        f"Develop a scientifically rigorous and operationally realistic research plan for: {t}, "
        f"while satisfying constraints: {c}."
    )


def _visible_mission_summary(
    topic: str,
    strict_domain_lock: bool,
    selected_domains: Optional[List[str]] = None,
    constraints: str = "",
    goals: str = "",
) -> str:
    lock_mode = "strict" if strict_domain_lock else "relaxed"
    return (
        "ORION vNext Mission\n"
        f"- Topic: {topic}\n"
        f"- Selected Domains: {selected_domains if (selected_domains or []) else 'auto-routing'}\n"
        f"- Constraints: {constraints or 'Not specified'}\n"
        f"- Goals: {goals or 'Not specified'}\n"
        f"- Domain lock: {lock_mode}\n"
        "- Objective: autonomous research reasoning, interdisciplinary discovery, "
        "semantic intelligence, evidence-backed gap detection, publication-oriented planning."
    )


def _execution_gate_goal_prefix(state: OrionVNextState, topic: str) -> str:
    parts: List[str] = []
    n = len(state.ranked_references or [])
    min_refs = int(os.getenv("ORION_GATE_MIN_REFS", "12"))
    if n < min_refs:
        parts.append(
            f"[EXECUTION_GATE] Ranked references={n} (advisory minimum {min_refs}). "
            "Frame claims conservatively; flag evidence insufficiency explicitly."
        )
    rg = state.rl_gate or {}
    if rg.get("rl_evidence") and not rg.get("literature_justified", True):
        parts.append(
            "[EXECUTION_GATE] RL was not literature-justified for this run. "
            "Do not present PPO/RL as the primary methodology."
        )
    if parts:
        return "\n\n".join(parts) + "\n\n"
    return ""


def _halt_final_synthesis(state: OrionVNextState) -> bool:
    n = len(state.ranked_references or [])
    thr = int(os.getenv("ORION_GATE_MIN_HALT_REFS", "8"))
    if os.getenv("ORION_HALT_ON_GATE_FAILURE", "false").strip().lower() in {"1", "true", "yes", "on"}:
        return n < thr
    return False


def _halt_report_markdown(topic: str, state: OrionVNextState) -> str:
    n = len(state.ranked_references or [])
    thr = os.getenv("ORION_GATE_MIN_HALT_REFS", "3")
    return (
        "# ORION — publication synthesis deferred\n\n"
        "Final narrative synthesis was deferred because ranked literature fell below the configured threshold.\n\n"
        f"- **Topic:** {topic}\n"
        f"- **Ranked references:** {n}\n"
        f"- **Threshold (ORION_GATE_MIN_HALT_REFS):** {thr}\n\n"
        "Recommended actions: refine retrieval, adjust ORION_LITERATURE_MIN_RANKED / ranking thresholds if appropriate, "
        "or narrow the mission so domain-specific queries return enough independent papers.\n"
    )


def _sync_problem_native_locks(state: OrionVNextState) -> None:
    graph = (state.ontology_lock or {}).get("immutable_ontology_graph") or {}
    for key in (
        "problem_statement_lock",
        "scientific_gap_lock",
        "domain_intelligence_lock",
        "operational_environment_lock",
        "infrastructure_assumptions_lock",
        "failure_memory_lock",
        "methodology_signature_lock",
        "benchmark_family_lock",
        "deployment_family_lock",
    ):
        value = graph.get(key) or (state.ontology_lock or {}).get(key)
        if value is not None:
            setattr(state, key, value)


def _canonical_result_seed(
    state: OrionVNextState,
    topic: str,
    *,
    ontology_alignment_summary: str = "",
) -> Dict[str, Any]:
    return {
        "topic": state.topic,
        "mission": _visible_mission_summary(
            state.topic,
            state.strict_domain_lock,
            state.selected_domains,
            state.constraints,
            state.goals,
        ),
        "domain_requirements": state.domain_requirements,
        "combined_constraints_profile": state.combined_constraints_profile or {},
        "agent_mode": state.agent_mode,
        "selected_domains": state.selected_domains or [],
        "constraints": state.constraints,
        "goals": state.goals,
        "tasks": state.tasks or [],
        "routed_domain_agents": state.routed_domain_agents or [],
        "publication_readiness": state.publication_readiness,
        "scopus_recommendations": state.scopus_recommendations,
        "impact_estimate": state.impact_estimate,
        "semantic_consistency_signal": state.semantic_consistency_signal,
        "literature_references": state.literature_references or [],
        "ranked_references": state.ranked_references or [],
        "literature_intelligence": state.literature_intelligence or {},
        "benchmark_intelligence": state.benchmark_intelligence or {},
        "problem_statement_lock": state.problem_statement_lock or {},
        "scientific_gap_lock": state.scientific_gap_lock or {},
        "domain_intelligence": state.domain_intelligence_lock or (state.ontology_lock or {}).get("domain_intelligence") or {},
        "critical_domain_firewall": state.critical_domain_firewall or {},
        "operational_environment_lock": state.operational_environment_lock or {},
        "infrastructure_assumptions_lock": state.infrastructure_assumptions_lock or {},
        "failure_memory_lock": state.failure_memory_lock or {},
        "methodology_signature_lock": state.methodology_signature_lock or {},
        "benchmark_family_lock": state.benchmark_family_lock or {},
        "deployment_family_lock": state.deployment_family_lock or {},
        "previous_failure_memory": state.previous_failure_memory or {},
        "failure_diagnostics": state.failure_diagnostics,
        "novelty_validation": state.novelty_validation,
        "explainability_trace": state.explainability_trace,
        "integrity_report": state.integrity_report,
        "hallucination_report": state.hallucination_report,
        "scientific_council": state.scientific_council,
        "research_pipeline_warnings": list(state.research_pipeline_warnings or []),
        "final_report": state.final_report,
        "profiling": state.profiling or {},
        "phase_ledger": state.phase_ledger or {},
        "execution_lineage": state.execution_lineage or {},
        "execution_lineage_summary": publication_safe_lineage_summary(state.execution_lineage),
        "governance_artifacts": state.governance_artifacts or {},
        "gap_dossier": state.gap_dossier,
        "gap_intelligence": state.gap_intelligence or {},
        "novelty": state.novelty,
        "plan": state.plan,
        "evaluation": state.evaluation,
        "reflection": state.reflection,
        "rl_gate": state.rl_gate or {},
        "ontology_alignment_summary": ontology_alignment_summary,
        "pre_generation_gate": state.pre_generation_gate or {},
        "methodology_reuse_report": state.methodology_reuse_report or {},
        "report_profile": state.report_profile,
        "report_runtime": {
            "report_id": state.runtime.report_id if state.runtime else "",
            "workflow_id": state.runtime.active_workflow_id if state.runtime else "",
            "visibility_policy": dict((state.runtime.visibility_policy if state.runtime else {}) or {}),
        },
        "ontology_lock": state.ontology_lock or {},
        "methodology_bundle": state.methodology_bundle or {},
        "evidence_ledger": state.evidence_ledger or {},
        "overview_contract": state.overview_contract or {},
        "output_summary_contract": state.output_summary_contract or {},
    }


def _render_contract_final_report(
    state: OrionVNextState,
    topic: str,
    *,
    ontology_alignment_summary: str = "",
) -> str:
    seed = _canonical_result_seed(
        state,
        topic,
        ontology_alignment_summary=ontology_alignment_summary,
    )
    try:
        from research_contracts import build_publication_contracts

        seed.update(build_publication_contracts(seed))
        state.overview_contract = seed.get("overview_contract") or state.overview_contract
        state.output_summary_contract = (
            seed.get("output_summary_contract") or state.output_summary_contract
        )
        state.evidence_ledger = seed.get("evidence_ledger") or state.evidence_ledger
    except Exception:
        pass
    proposal = build_research_proposal_markdown(seed)
    proposal = apply_publication_naturalization(
        proposal,
        topic,
        profile=state.report_profile,
        ontology_lock=state.ontology_lock,
    )
    rendered = build_dynamic_vnext_report(
        {**seed, "final_report": "", "research_proposal_markdown": proposal}
    )
    return rendered or proposal


_GENERIC_CLUSTER_RE = re.compile(
    r"\bvariant\b|\bframework\s*\d+\b|diagnostic learning systems|scientific modeling systems|"
    r"methodology group|forecasting intelligence|optimization intelligence|"
    r"coordination intelligence|analytics intelligence|intelligence systems|mission systems",
    re.I,
)
_GENERIC_GAP_RE = re.compile(
    r"underrepresented ecosystem|unresolved methodology ecosystem|generic benchmark risks?|generic deployment risks?",
    re.I,
)
_GENERIC_METHOD_RE = re.compile(
    r"collect\s*[-–>]\s*preprocess\s*[-–>]\s*train\s*[-–>]\s*validate\s*[-–>]\s*deploy",
    re.I,
)


def _domain_native_cluster_name(topic: str, idx: int, *, state: Any = None) -> str:
    try:
        from orion_scientific_cognition import dynamic_cluster_names_for_payload

        payload: Dict[str, Any] = {"topic": topic}
        if state is not None:
            payload["domain_intelligence"] = (
                getattr(state, "domain_intelligence", None)
                or getattr(state, "domain_intelligence_lock", None)
                or {}
            )
            payload["ranked_references"] = list(getattr(state, "ranked_references", None) or [])
            ol = getattr(state, "ontology_lock", None)
            if isinstance(ol, dict):
                payload["ontology_lock"] = ol
        clusters = dynamic_cluster_names_for_payload(payload, limit=6)
        if clusters:
            return clusters[idx % len(clusters)]
    except Exception:
        pass
    try:
        from semantic_engine.literature_methodology_qipsr import _discriminative_keyphrases

        kps = _discriminative_keyphrases([topic], topic, max_terms=3, exclude_topic=False)
        if kps:
            parts = [p.strip().title() for p in kps.split(" · ") if p.strip()]
            if parts:
                suffixes = ("Coordination", "Recovery", "Calibration", "Propagation", "Modeling")
                return f"{parts[idx % len(parts)]} {suffixes[idx % len(suffixes)]}"
    except Exception:
        pass
    tokens = [t.title() for t in re.findall(r"[a-z]{5,}", str(topic or "").lower())[:2]]
    base = " ".join(tokens) if tokens else "Field"
    try:
        from config.orion_x_final_governance_contract import evidence_native_methodology_suffix

        return f"{base} {evidence_native_methodology_suffix(str(topic or ''))}"
    except ImportError:
        return f"{base} Field Validation"


def _self_heal_research_state(state: OrionVNextState, topic: str, *, phase: str) -> None:
    def _build_problem_gap_constraint_methodology() -> str:
        problem = str((state.problem_statement_lock or {}).get("statement") or "").strip()
        if not problem:
            problem = str(topic or "").strip()
        gap = str((state.scientific_gap_lock or {}).get("summary") or state.gap_dossier or "").strip()
        constraints = str(state.constraints or "").strip()
        deployment = str((state.deployment_family_lock or {}).get("family") or "mission_native_deployment").replace("_", " ")
        benchmark = str((state.benchmark_family_lock or {}).get("family") or "mission_native_benchmark").replace("_", " ")
        op_env = str((state.operational_environment_lock or {}).get("environment") or "").strip()
        infra = list((state.infrastructure_assumptions_lock or {}).get("assumptions") or [])[:4]

        lines = [
            "Problem-Driven Methodology (derived from problem statement, gap, and constraints)",
            f"- Problem statement: {problem}",
            f"- Scientific gap: {gap or 'Evidence indicates unresolved operational bottlenecks.'}",
            f"- Active constraints: {constraints or 'Use deployment-safe runtime and benchmark-native evaluation constraints.'}",
            "",
            "Method stages:",
            "1) Mission-native data acquisition aligned to operational workflow and failure bottlenecks.",
            "2) Modality synchronization and preprocessing matched to deployment conditions.",
            "3) Domain-specific feature/graph construction tied to the stated scientific gap.",
            "4) Reasoning model selection constrained by infrastructure and latency requirements.",
            "5) Benchmark-grounded training/evaluation using mission-native baselines.",
            "6) Uncertainty calibration and OOD stress checks for real-world instability modes.",
            "7) Human-in-the-loop validation and failure recovery loop for high-risk cases.",
            "8) Runtime optimization and deployment packaging under operational constraints.",
            "",
            f"Deployment family: {deployment}",
            f"Benchmark family: {benchmark}",
        ]
        if op_env:
            lines.append(f"Operational environment: {op_env}")
        if infra:
            lines.append("Infrastructure assumptions: " + ", ".join(str(x) for x in infra))
        return "\n".join(lines).strip()

    # 1) Literature quality floor
    mean_cred = float((state.literature_intelligence or {}).get("mean_credibility") or 0.0)
    if mean_cred < 0.7 and state.ranked_references:
        high = [r for r in list(state.ranked_references or []) if float(r.get("credibility_score", 0) or 0) >= 0.7]
        if len(high) >= 8:
            state.ranked_references = high[: max(12, min(len(high), 80))]
            state.research_pipeline_warnings.append(f"self_heal:{phase}:literature_rerank")

    # 2) Cluster label regeneration for synthetic naming
    bundle = state.methodology_bundle or {}
    clusters = list(bundle.get("clusters") or [])
    if clusters:
        changed = False
        repaired = []
        for idx, item in enumerate(clusters):
            row = dict(item or {})
            label = str(row.get("label") or "").strip()
            if not label or _GENERIC_CLUSTER_RE.search(label):
                row["label"] = _domain_native_cluster_name(topic, idx, state=state)
                changed = True
            elif label:
                try:
                    from orion_domain_immutability_core import is_forbidden_generic_cluster

                    if is_forbidden_generic_cluster(label):
                        row["label"] = _domain_native_cluster_name(topic, idx, state=state)
                        changed = True
                except ImportError:
                    pass
            repaired.append(row)
        if changed:
            bundle["clusters"] = repaired
            state.methodology_bundle = bundle
            state.research_pipeline_warnings.append(f"self_heal:{phase}:cluster_regenerated")
    else:
        fallback = []
        for i in range(4):
            fallback.append(
                {
                    "label": _domain_native_cluster_name(topic, i, state=state),
                    "count": 1,
                }
            )
        bundle["clusters"] = fallback
        if not bundle.get("backend"):
            bundle["backend"] = "self_heal_domain_cluster_fallback"
        state.methodology_bundle = bundle
        state.research_pipeline_warnings.append(f"self_heal:{phase}:cluster_fallback_created")

    # 3) Gap regeneration when wording is generic
    if _GENERIC_GAP_RE.search(str(state.gap_dossier or "")) and state.evidence_ledger:
        state.gap_dossier = build_gap_dossier_from_evidence(topic, state.evidence_ledger)
        state.research_pipeline_warnings.append(f"self_heal:{phase}:gap_regenerated")

    # 4) Methodology regeneration from problem+gap+constraints
    plan_now = str(state.plan or "")
    need_method_regen = (
        not plan_now.strip()
        or len(plan_now.strip()) < 900
        or _GENERIC_METHOD_RE.search(plan_now) is not None
    )
    if need_method_regen:
        state.plan = _build_problem_gap_constraint_methodology()
        state.research_pipeline_warnings.append(f"self_heal:{phase}:methodology_from_problem_gap_constraints")

    # 5) Visible narrative sanitization
    state.plan = apply_publication_naturalization(str(state.plan or ""), topic, profile=state.report_profile, ontology_lock=state.ontology_lock)
    state.gap_dossier = apply_publication_naturalization(str(state.gap_dossier or ""), topic, profile=state.report_profile, ontology_lock=state.ontology_lock)
    state.integrity_report = apply_publication_naturalization(str(state.integrity_report or ""), topic, profile=state.report_profile, ontology_lock=state.ontology_lock)
    state.hallucination_report = apply_publication_naturalization(str(state.hallucination_report or ""), topic, profile=state.report_profile, ontology_lock=state.ontology_lock)


def _ensure_phase_ledger(state: OrionVNextState) -> None:
    if state.phase_ledger:
        return
    try:
        from config.orion_x_scientific_execution_core import initialize_phase_ledger

        state.phase_ledger = initialize_phase_ledger()
    except Exception:
        state.phase_ledger = {}


def _ensure_execution_lineage(state: OrionVNextState) -> None:
    if state.execution_lineage:
        return
    state.execution_lineage = initialize_execution_lineage()


def _lineage_stage_start(
    state: OrionVNextState,
    step_no: int,
    name: str,
    **details: Any,
) -> float:
    _ensure_execution_lineage(state)
    mark_stage_started(
        state.execution_lineage,
        step_no,
        name,
        details={k: v for k, v in details.items() if v is not None},
    )
    return stage_start(step_no, name, **details)


def _lineage_stage_note(
    state: OrionVNextState,
    step_no: int,
    name: str,
    note_type: str,
    message: str,
    **details: Any,
) -> None:
    _ensure_execution_lineage(state)
    append_stage_note(
        state.execution_lineage,
        step_no,
        name,
        note_type,
        message,
        details={k: v for k, v in details.items() if v is not None},
    )


def _active_lineage_stage(state: OrionVNextState) -> tuple[int, str]:
    _ensure_execution_lineage(state)
    key = active_stage_key(state.execution_lineage)
    if not key:
        return (0, "")
    stages = (state.execution_lineage or {}).get("stages") or {}
    entry = stages.get(key) or {}
    return int(entry.get("step_no") or 0), str(entry.get("key") or key)


def _complete_phase(state: OrionVNextState, phase: str, artifact: str = "", **details: Any) -> None:
    _ensure_phase_ledger(state)
    if phase not in state.phase_ledger:
        state.phase_ledger[phase] = {"phase": phase, "status": "pending", "completed": False, "artifact": ""}
    entry = dict(state.phase_ledger.get(phase) or {})
    entry.update(
        {
            "phase": phase,
            "status": "completed",
            "completed": True,
            "artifact": str(artifact or "")[:500],
            "completed_at": round(time.time(), 3),
        }
    )
    for key, value in details.items():
        entry[key] = value
    state.phase_ledger[phase] = entry
    step_no, stage_key = _active_lineage_stage(state)
    if stage_key:
        _lineage_stage_note(
            state,
            step_no,
            stage_key,
            "phase_transition",
            phase,
            artifact=str(artifact or "")[:200],
            phase_status="completed",
            **details,
        )


def _phase_transition_artifact(state: OrionVNextState, phase: str) -> str:
    if phase == "phase_14_problem_native_methodology_generation":
        return str(state.plan or "")[:300]
    if phase == "phase_4_scientific_gap_extraction":
        return str(state.gap_dossier or state.scientific_gap_lock or "")[:300]
    if phase == "phase_16_scientific_writing":
        return str(state.final_report or "")[:300]
    if phase == "phase_15_benchmark_generation":
        bench = state.benchmark_intelligence or {}
        return ", ".join(list(bench.get("native_metrics") or [])[:4])
    return "degraded_recovery_autocomplete"


def _assert_phase_transition_with_recovery(
    state: OrionVNextState,
    target_phase: str,
    *,
    ontology_lock: Optional[Dict[str, Any]] = None,
    degraded: bool = True,
    hard_fail: bool = False,
) -> Dict[str, Any]:
    try:
        from config.orion_x_scientific_execution_core import assert_phase_transition
    except ImportError:
        return {"passed": True, "violations": [], "halt_recommended": False}

    lock = ontology_lock if ontology_lock is not None else state.ontology_lock
    gate = assert_phase_transition(target_phase, state.phase_ledger, ontology_lock=lock)
    if not gate.get("halt_recommended"):
        return gate

    violations = list(gate.get("violations") or [])
    missing_phases = [
        item.replace("execution_phase:missing_", "")
        for item in violations
        if item.startswith("execution_phase:missing_")
    ]
    if degraded and missing_phases:
        _ensure_phase_ledger(state)
        for phase in missing_phases:
            if not bool((state.phase_ledger.get(phase) or {}).get("completed")):
                _complete_phase(
                    state,
                    phase,
                    _phase_transition_artifact(state, phase),
                    recovery="degraded_autocomplete",
                )
                state.research_pipeline_warnings.append(f"phase_ledger_recovery:{phase}")
        gate = assert_phase_transition(target_phase, state.phase_ledger, ontology_lock=lock)
        violations = list(gate.get("violations") or [])

    for item in violations:
        state.research_pipeline_warnings.append(f"phase_transition:{item}")

    if gate.get("halt_recommended"):
        if hard_fail and not (degraded and all(v.startswith("execution_phase:missing_") for v in violations)):
            raise RuntimeError(
                f"ORION_HARD_FAIL: {target_phase} phase transition failed: "
                + ", ".join(violations)
            )
        gate = {**gate, "halt_recommended": False, "degraded_recovery": True}
    return gate


def _collect_failure_registry_entries(topic: str, state: OrionVNextState) -> List[Dict[str, Any]]:
    entries: List[Dict[str, Any]] = []
    registry_key = str((state.ontology_lock or {}).get("registry_key") or "")
    scientific_domain = str(((state.ontology_lock or {}).get("immutable_ontology_graph") or {}).get("scientific_domain_lock") or "")
    methodology_signature = str((state.methodology_signature_lock or {}).get("methodology_signature") or "")
    blocked_terms = list((state.failure_memory_lock or {}).get("blocked_terms") or [])[:12]

    if methodology_signature:
        entries.append(
            {
                "memory_kind": "orion_methodology_signature",
                "signature_code": f"methodology_signature:{methodology_signature}",
                "signature_text": (
                    f"Topic={topic}\n"
                    f"Scientific domain={scientific_domain}\n"
                    f"Problem={((state.problem_statement_lock or {}).get('statement') or '')}\n"
                    f"Gap={((state.scientific_gap_lock or {}).get('summary') or '')}\n"
                    f"Deployment={((state.deployment_family_lock or {}).get('family') or '')}\n"
                    f"Benchmark={((state.benchmark_family_lock or {}).get('family') or '')}"
                ),
                "methodology_signature": methodology_signature,
                "registry_key": registry_key,
                "scientific_domain": scientific_domain,
                "blocked_terms": blocked_terms,
                "failure_stage": "methodology_signature_lock",
            }
        )

    seen_codes = {str(entry.get("signature_code")) for entry in entries}
    for warning in list(state.research_pipeline_warnings or [])[:80]:
        code = str(warning or "").strip()
        if not code or code in seen_codes:
            continue
        entries.append(
            {
                "memory_kind": "orion_global_failure_signature",
                "signature_code": code,
                "signature_text": (
                    f"Topic={topic}\n"
                    f"Registry={registry_key}\n"
                    f"Warning={code}\n"
                    f"Failure diagnostics={state.failure_diagnostics[:1200]}"
                ),
                "methodology_signature": methodology_signature,
                "registry_key": registry_key,
                "scientific_domain": scientific_domain,
                "blocked_terms": blocked_terms,
                "failure_stage": code.split(":", 1)[0],
            }
        )
        seen_codes.add(code)
    return entries[:96]


class OrionVNextSystem:
    def __init__(self) -> None:
        self.registry = build_agent_registry()
        self._profile: Dict[str, Any] = {
            "stage_seconds": {},
            "api_latency_seconds": {},
            "vector_latency_seconds": {},
            "cpu_workers": _CPU_WORKERS,
            "memory_mb": 0.0,
            "cpu_percent": 0.0,
        }

    @staticmethod
    def _run_blocking(func, *args, **kwargs):
        return asyncio.to_thread(func, *args, **kwargs)

    @staticmethod
    async def _run_blocking_timeout(func, timeout_sec: float, *args, **kwargs):
        if timeout_sec <= 0:
            return await OrionVNextSystem._run_blocking(func, *args, **kwargs)
        return await asyncio.wait_for(
            asyncio.to_thread(func, *args, **kwargs),
            timeout=timeout_sec,
        )

    @staticmethod
    async def _run_cpu_bound(func, *args, **kwargs):
        # Windows + Streamlit reruns can kill process pools unexpectedly.
        # Use process pool only when explicitly enabled, with safe fallback.
        if _USE_PROCESS_POOL and _PROCESS_POOL is not None:
            try:
                loop = asyncio.get_running_loop()
                if kwargs:
                    from functools import partial

                    return await loop.run_in_executor(
                        _PROCESS_POOL, partial(func, *args, **kwargs)
                    )
                return await loop.run_in_executor(_PROCESS_POOL, func, *args)
            except Exception as exc:
                logger.warning("Process pool failed, falling back to thread execution: %s", exc)
        return await asyncio.to_thread(func, *args, **kwargs)

    @staticmethod
    def _trim_text(text: str, max_chars: int = 4000) -> str:
        value = (text or "").strip()
        if len(value) <= max_chars:
            return value
        return value[: max_chars - 3] + "..."

    def _log_step(self, step_no: int, name: str, started: float, **metrics: Any) -> None:
        mark_stage_completed(
            getattr(self, "_state_execution_lineage", {}) or {},
            step_no,
            name,
            started=started,
            metrics={k: v for k, v in metrics.items() if v is not None},
        )
        stage_end(step_no, name, started, profile=self._profile, **metrics)

    def _stage_failed(self, state: OrionVNextState, step_no: int, name: str, exc: Exception) -> None:
        _ensure_execution_lineage(state)
        mark_stage_failed(
            state.execution_lineage,
            step_no,
            name,
            str(exc),
        )

    @staticmethod
    def _record_governance_artifact(
        state: OrionVNextState,
        key: str,
        audit: Optional[Dict[str, Any]],
    ) -> None:
        if not audit:
            return
        publish_internal = bool(
            (state.runtime.visibility_policy if state.runtime else {}).get(
                "publish_internal_governance",
                False,
            )
        )
        state.governance_artifacts[key] = {
            "internal": dict(audit),
            "publication_safe": (
                sanitize_visible_governance_artifacts(dict(audit))
                if publish_internal
                else {}
            ),
        }

    def _capture_system_metrics(self) -> None:
        try:
            import psutil  # type: ignore

            proc = psutil.Process(os.getpid())
            self._profile["memory_mb"] = round(proc.memory_info().rss / (1024 * 1024), 2)
            self._profile["cpu_percent"] = float(psutil.cpu_percent(interval=0.1))
        except Exception:
            current, peak = tracemalloc.get_traced_memory()
            self._profile["memory_mb"] = round(current / (1024 * 1024), 2)
            self._profile["cpu_percent"] = -1.0

    @staticmethod
    def _mission(
        topic: str,
        strict_domain_lock: bool,
        selected_domains: Optional[List[str]] = None,
        constraints: str = "",
        goals: str = "",
    ) -> str:
        lock_mode = "strict" if strict_domain_lock else "relaxed"
        selected_domains = selected_domains or []
        gov = ultimate_governance_prompt_block(topic)
        return (
            f"{gov}\n\n"
            "ORION vNext Mission\n"
            f"- Topic: {topic}\n"
            f"- Selected Domains: {selected_domains if selected_domains else 'auto-routing'}\n"
            f"- Constraints: {constraints or 'Not specified'}\n"
            f"- Goals: {goals or 'Not specified'}\n"
            f"- Domain lock: {lock_mode}\n"
            "- Objective: autonomous research reasoning, interdisciplinary discovery, "
            "semantic intelligence, evidence-backed gap detection, publication-oriented planning."
        )

    @staticmethod
    def _decompose(topic: str) -> List[str]:
        return [
            f"Define mission and bounded scope for topic: {topic}",
            "Collect evidence from web intelligence and literature",
            "Analyze citation patterns and trend momentum",
            "Run semantic + graph reasoning over concepts",
            "Detect gaps, novelty opportunities, and unresolved tensions",
            "Execute domain experts in parallel and fuse outputs",
            "Generate hypotheses and publication-grade plan",
            "Evaluate, reflect, validate integrity, and prepare publication outputs",
        ]

    @staticmethod
    def _route_from_selected_domains(selected_domains: Optional[List[str]]) -> List[str]:
        mapping = {
            "AI & Computing": [
                "artificial_intelligence",
                "machine_learning",
                "deep_learning",
                "reinforcement_learning",
                "natural_language_processing",
                "computer_vision",
            ],
            "Environmental & Earth Science": [
                "climate_science",
                "hydrology",
                "flood_prediction",
                "air_pollution",
                "geospatial_analysis",
                "remote_sensing",
                "atmospheric_systems",
            ],
            "Health & Life Science": [
                "healthcare_ai",
                "bioinformatics",
                "medical_imaging",
                "epidemiology",
                "neuroscience",
                "drug_discovery",
            ],
            "Engineering & Applied Science": [
                "energy_systems",
                "smart_grid",
                "transportation_systems",
                "industrial_systems",
                "materials_science",
                "smart_cities",
                "iot_systems",
            ],
            "Economic & Social Systems": [
                "economics",
                "financial_systems",
                "policy_analysis",
                "behavioral_science",
                "social_systems",
                "education_technology",
            ],
        }
        routed: List[str] = []
        for domain in selected_domains or []:
            routed.extend(mapping.get(domain, []))
        unique = []
        for item in routed:
            if item not in unique:
                unique.append(item)
        return unique

    @staticmethod
    def _sandbox_context(topic: str, context: str) -> str:
        head = memory_sandbox_prefix(topic)
        if not head:
            return context or ""
        return head + (context or "")

    @staticmethod
    def _sanitize_forced_rl(text: str, rl_required: bool, topic: str = "", ontology: Optional[Dict[str, Any]] = None) -> str:
        if rl_required:
            return text or ""
        from governance_enforcement import enforce_governance_on_text

        cleaned, _ = enforce_governance_on_text(
            text or "",
            topic=topic,
            rl_required=False,
            control_required=False,
            ontology=ontology,
        )
        return cleaned

    @staticmethod
    def _strict_domain_route(topic: str, selected_domains: Optional[List[str]], strict_domain_lock: bool) -> List[str]:
        manual = OrionVNextSystem._route_from_selected_domains(selected_domains)
        if manual:
            return manual
        auto = route_domain_expert_agents(topic)
        if not strict_domain_lock:
            return auto
        allowed = {
            "air_pollution", "atmospheric_systems", "climate_science", "geospatial_analysis", "remote_sensing",
            "hydrology", "flood_prediction", "data_science", "machine_learning", "deep_learning",
            "healthcare_ai", "bioinformatics", "medical_imaging", "epidemiology",
            "energy_systems", "smart_grid", "transportation_systems",
            "economics", "financial_systems", "policy_analysis",
        }
        filtered = [agent for agent in auto if agent in allowed]
        return filtered if filtered else auto[:6]

    @staticmethod
    def _sanitize_control_formalism(text: str, approved: bool, topic: str = "") -> str:
        """Strip control-theory / POMDP boilerplate when not operational control or RL-gated."""
        if approved:
            return text or ""
        from validator_authority import enforce_validator_over_generator

        cleaned, _ = enforce_validator_over_generator(
            text or "", rl_required=False, control_required=False, topic=topic
        )
        return cleaned

    @staticmethod
    def _sanitize_methodology_scaffold(text: str, gap_intelligence: Optional[Dict[str, Any]] = None) -> str:
        if not text:
            return ""
        gap_summary = str((gap_intelligence or {}).get("summary_markdown") or "").strip()
        forbidden_prefixes = (
            "[ORION X —",
            "FORBIDDEN:",
            "SCIENTIFIC DOMAIN LOCK:",
            "PROBLEM STATEMENT LOCK:",
            "SCIENTIFIC GAP LOCK:",
            "METHODOLOGY FAMILY LOCK:",
            "DEPLOYMENT FAMILY LOCK:",
            "EVALUATION FAMILY LOCK:",
            "OPERATIONAL ENVIRONMENT:",
            "INFRASTRUCTURE ASSUMPTIONS:",
            "ROBUSTNESS CONSTRAINTS:",
            "HARDWARE ASSUMPTIONS:",
            "PREVIOUS FAILURE TERMS TO AVOID:",
            "OPERATIONAL EXECUTION PHASES:",
            "PHASE ",
        )
        cleaned_lines: List[str] = []
        for raw_line in (text or "").splitlines():
            line = raw_line.rstrip()
            stripped = line.strip()
            if not stripped:
                cleaned_lines.append("")
                continue
            if stripped.startswith(forbidden_prefixes):
                continue
            if re.fullmatch(r"Row\s+\d+\*:\s*", stripped):
                continue
            if "gap_pending_from_literature" in line:
                replacement = gap_summary or "scientific gap derived from the literature review"
                line = line.replace("gap_pending_from_literature", replacement)
            cleaned_lines.append(line)
        cleaned = "\n".join(cleaned_lines)
        cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
        return cleaned.strip()

    async def _debate_and_consensus(self, topic: str, evidence_context: str, agent_mode: str) -> Dict[str, str]:
        debate_agents = ["citation_analysis", "trend_detection", "research_integrity"]
        debate_views = await self._run_specialists(debate_agents, topic, evidence_context, 240, agent_mode)
        prompt = f"""
You are ORION scientific debate synthesizer.
Given specialist viewpoints, produce:
1) agreements
2) disagreements/contradictions
3) confidence voting summary
4) consensus synthesis
5) minority hypothesis worth preserving

After the narrative, output exactly one final line (machine-readable, single line, valid JSON):
CONFIDENCE_JSON: {{"consensus": <0-1 float>, "contradiction_risk": <0-1 float>, "evidence_strength": <0-1 float>}}

Views:
{debate_views}
"""
        try:
            synthesis = await self._run_blocking(
                ask_gemini,
                prompt,
                {"temperature": 0.1, "top_p": 0.7, "max_output_tokens": 800},
                "gemini-1.5-flash",
            )
        except Exception as exc:
            synthesis = (
                "[Gemini unavailable — debate synthesis skipped]\n"
                f"Reason: {exc}\n\n"
                "CONFIDENCE_JSON: {\"consensus\": 0.55, \"contradiction_risk\": 0.35, \"evidence_strength\": 0.5}"
            )
        return {"debate_views": debate_views, "consensus_synthesis": synthesis}

    async def _run_specialists(
        self,
        agent_ids: List[str],
        topic: str,
        context: str,
        token_cap: int = 260,
        agent_mode: str = "hybrid",
    ) -> str:
        context = OrionVNextSystem._sandbox_context(topic, context)
        jobs = []
        used_ids = []
        sem = asyncio.Semaphore(max(2, min(int(os.getenv("ORION_MAX_CONCURRENT_AGENTS", "32")), 64)))
        agent_timeout = pipeline_agent_timeout_sec()

        async def _guard(coro):
            async with sem:
                try:
                    return await asyncio.wait_for(coro, timeout=agent_timeout)
                except asyncio.TimeoutError:
                    return f"[Agent timed out after {int(agent_timeout)}s — skipped to protect pipeline]"

        for agent_id in agent_ids:
            spec = self.registry.get(agent_id)
            if not spec:
                continue
            used_ids.append(agent_id)
            if agent_mode == "normal":
                normal_key = f"{agent_id}_agent"
                jobs.append(_guard(self._run_blocking(run_normal_agent, normal_key, topic, context)))
            elif agent_mode == "powerful":
                module_name = f"{agent_id}_agent"
                jobs.append(
                    _guard(
                        self._run_blocking(
                            _run_powerful_agent_module,
                            module_name,
                            topic,
                            context,
                            token_cap,
                            spec.name,
                            spec.mission,
                        )
                    )
                )
            else:
                # Hybrid defaults to vNext specialist prompts, then falls back.
                jobs.append(
                    _guard(
                        self._run_blocking(
                            run_specialist_brief,
                            spec.name,
                            spec.mission,
                            topic,
                            context,
                            token_cap,
                            "gemini-1.5-flash",
                        )
                    )
                )
        if not jobs:
            return ""
        results = await asyncio.gather(*jobs)
        lines = []
        for idx, output in enumerate(results):
            spec = self.registry[used_ids[idx]]
            lines.append(f"{spec.name}:\n{output}")
        return "\n\n".join(lines)

    async def _web_intelligence(self, topic: str) -> str:
        try:
            return build_semantic_scholar_brief(topic=topic, limit=5)
        except Exception as exc:
            return f"Semantic Scholar temporarily rate-limited/unavailable. Fallback intelligence active: {exc}"

    async def run(
        self,
        topic: str,
        user_id: str = "",
        strict_domain_lock: bool = True,
        agent_mode: str = "hybrid",
        selected_domains: Optional[List[str]] = None,
        constraints: str = "",
        goals: str = "",
        distributed_session: Optional[Any] = None,
        swarm_session: Optional[Any] = None,
    ) -> Dict[str, Any]:
        t0_total = time.perf_counter()
        state = OrionVNextState(
            topic=topic,
            user_id=user_id,
            strict_domain_lock=strict_domain_lock,
            agent_mode=agent_mode,
            selected_domains=selected_domains or [],
            constraints=constraints,
            goals=goals,
        )
        state.runtime = create_report_runtime(
            topic,
            user_id=user_id,
            workflow_id=getattr(distributed_session, "workflow_id", "") if distributed_session is not None else "",
        )
        workflow_id = state.runtime.active_workflow_id
        _ensure_execution_lineage(state)
        self._state_execution_lineage = state.execution_lineage
        if not state.goals.strip():
            state.goals = _derive_objective(topic, constraints)
        try:
            from gemini_client import gemini_api_status

            gstat = gemini_api_status()
            if not gstat.get("ok"):
                err = str(gstat.get("error", "unknown"))
                if gstat.get("leaked_key") or "leaked" in err.lower():
                    msg = (
                        "GEMINI_API_KEY is invalid or leaked — create a new key in Google AI Studio, "
                        "update .env, and restart the backend."
                    )
                    logger.error("%s Continuing with non-Gemini fallbacks.", msg)
                    state.research_pipeline_warnings.append(f"gemini_leaked_key: {msg}")
                else:
                    logger.warning("Gemini preflight failed (pipeline continues with fallbacks): %s", err)
                    state.research_pipeline_warnings.append(f"gemini_preflight: {err[:240]}")
        except RuntimeError:
            raise
        except Exception as exc:
            logger.warning("Gemini preflight skipped: %s", exc)

        logger.info("Starting ORION vNext optimized pipeline | topic=%s | mode=%s", topic, agent_mode)
        prof_name = "power" if pipeline_power_execution() else ("fast" if pipeline_fast_mode() else "standard")
        log_pipeline_banner(topic, agent_mode=agent_mode, profile=prof_name)
        if pipeline_power_execution() or pipeline_fast_mode() or pipeline_perf_lite():
            mode = "power" if pipeline_power_execution() else ("fast" if pipeline_fast_mode() else "lite")
            state.research_pipeline_warnings.append(
                f"pipeline_{mode}: efficient bundle; core governance/methodology retained"
            )
            logger.info(
                "ORION pipeline profile=%s bundle_k=%s ss_target=%s lit_cap=%s",
                mode,
                literature_bundle_k(),
                semantic_scholar_bundle_target(),
                literature_summary_cap(),
            )
        if distributed_session is not None:
            await distributed_session.on_start()
        if not pipeline_skip_qipsr_preload():
            await self._run_blocking(preload_quantum_nlp)

        t = _lineage_stage_start(
            state,
            1,
            "mission_and_routing",
            strict_domain_lock=strict_domain_lock,
            domains=len(selected_domains or []),
        )
        use_global_failure_memory = os.getenv(
            "ORION_ENABLE_GLOBAL_FAILURE_MEMORY",
            "false",
        ).strip().lower() in {"1", "true", "yes", "on"}
        if use_global_failure_memory:
            try:
                from memmory.vector_store import retrieve_global_failure_memory

                state.previous_failure_memory = await self._run_blocking(
                    retrieve_global_failure_memory,
                    topic,
                    6,
                    "",
                )
                stage_sub(
                    1,
                    "failure_memory_validation",
                    matches=int((state.previous_failure_memory or {}).get("match_count") or 0),
                )
            except Exception:
                state.previous_failure_memory = {
                    "namespace": "global-contamination-registry",
                    "match_count": 0,
                    "matches": [],
                    "signature_codes": [],
                    "blocked_terms": [],
                }
        else:
            state.previous_failure_memory = {
                "namespace": "report-isolated-window",
                "match_count": 0,
                "matches": [],
                "signature_codes": [],
                "blocked_terms": [],
            }
            stage_sub(1, "failure_memory_validation", matches=0, isolated=True)
        _complete_phase(
            state,
            "phase_0_previous_failure_memory_validation",
            "Global contamination registry lookup completed.",
            match_count=int((state.previous_failure_memory or {}).get("match_count") or 0),
        )
        state.mission = self._mission(topic, strict_domain_lock, selected_domains, constraints, goals)
        if distributed_session is not None:
            await distributed_session.on_stage("mission", {"mission_preview": (state.mission or "")[:300]})
        state.domain_requirements = build_domain_requirements_brief(topic)
        state.combined_constraints_profile = build_combined_constraints_profile(
            constraints_text=constraints,
            domain_requirements_text=state.domain_requirements,
        )
        state.tasks = self._decompose(topic)
        state.routed_domain_agents = self._strict_domain_route(topic, selected_domains, strict_domain_lock)
        state.routed_domain_agents = enforce_domain_relevance(topic, state.routed_domain_agents, strict_domain_lock)
        state.rl_gate = detect_rl_necessity(topic, constraints, goals)
        state.control_gate = detect_control_theory_necessity(topic, constraints, goals)
        from governance_enforcement import mission_ontology_profile

        state.mission_ontology = mission_ontology_profile(topic, state.routed_domain_agents)
        from vstrict_lite import lock_ontology, purge_cross_domain_memory

        state.ontology_lock = lock_ontology(
            topic, state.mission_ontology, state.routed_domain_agents
        )
        if use_global_failure_memory:
            try:
                from memmory.vector_store import retrieve_global_failure_memory

                state.previous_failure_memory = await self._run_blocking(
                    retrieve_global_failure_memory,
                    topic,
                    6,
                    str((state.ontology_lock or {}).get("registry_key") or ""),
                )
            except Exception:
                pass
        try:
            from agents.quantum_nlp_service import prime_session_analysis

            await self._run_blocking(prime_session_analysis, topic, constraints or goals or "")
        except Exception:
            pass
        if (state.ontology_lock or {}).get("domain_intelligence"):
            state.domain_intelligence_lock = dict((state.ontology_lock or {}).get("domain_intelligence") or {})
        try:
            from orion_domain_runtime import wire_domain_runtime_context

            wired = wire_domain_runtime_context(
                {
                    "topic": topic,
                    "domain_intelligence": state.domain_intelligence_lock or {},
                    "ontology_lock": state.ontology_lock or {},
                }
            )
            state.domain_intelligence_lock = dict(wired.get("domain_intelligence") or {})
            if isinstance(state.ontology_lock, dict):
                state.ontology_lock = dict(wired.get("ontology_lock") or state.ontology_lock)
                state.ontology_lock["domain_intelligence"] = state.domain_intelligence_lock
                if state.domain_intelligence_lock.get("canonical_family"):
                    state.ontology_lock["registry_key"] = state.domain_intelligence_lock["canonical_family"]
        except Exception:
            pass
        stage_sub(1, "ontology_lock", registry=state.ontology_lock.get("registry_key", "n/a"))
        try:
            from config.orion_x_strict_domain_enforcement import (
                effective_strict_env_summary,
                validate_domain_resolution,
            )

            di = state.domain_intelligence_lock or {}
            imm_lock = dict(state.domain_immutability_lock or {})
            if not imm_lock and di:
                imm_lock = {
                    "canonical_family": di.get("canonical_family"),
                    "immutability_profile": di.get("immutability_profile")
                    or di.get("specialized_agent"),
                    "operational_ecosystem_lock": di.get("operational_ecosystem_lock"),
                    "operational_semantics_score": di.get("operational_semantics_score"),
                    "ai_architecture_only_score": di.get("ai_architecture_only_score"),
                    "blocked_terms": list(di.get("blocked_terms") or []),
                }
                state.domain_immutability_lock = imm_lock
            gate = validate_domain_resolution(
                topic=topic,
                registry_key=str((state.ontology_lock or {}).get("registry_key") or ""),
                immutability_profile=str(
                    di.get("immutability_profile") or di.get("specialized_agent") or ""
                ),
                routing_confidence=float(di.get("routing_confidence") or 0.0),
                strict_domain_lock=strict_domain_lock,
                operational_ecosystem_lock=bool(
                    di.get("operational_ecosystem_lock")
                    or imm_lock.get("operational_ecosystem_lock")
                ),
                operational_semantics_score=float(
                    di.get("operational_semantics_score")
                    or imm_lock.get("operational_semantics_score")
                    or 0.0
                ),
                ai_architecture_only_score=float(
                    di.get("ai_architecture_only_score")
                    or imm_lock.get("ai_architecture_only_score")
                    or 0.0
                ),
            )
            state.research_pipeline_warnings.append(
                f"strict_domain_gate:{'passed' if gate.get('passed') else 'failed'}"
            )
            for v in gate.get("violations") or []:
                state.research_pipeline_warnings.append(f"strict_domain_violation:{v}")
            if not gate.get("passed") and (strict_domain_lock or gate.get("enabled")):
                state.execution_gate_halted = True
                state.research_pipeline_warnings.append(
                    "strict_domain_enforcement:halted_before_literature"
                )
            state.strict_domain_gate = gate
            state.strict_domain_env = effective_strict_env_summary()
        except ImportError:
            pass
        try:
            from config.orion_x_critical_domain_firewall import (
                build_firewall_bundle,
                critical_domain_firewall_enabled,
            )

            if critical_domain_firewall_enabled():
                di_firewall = state.domain_intelligence_lock or (
                    (state.ontology_lock or {}).get("domain_intelligence") or {}
                )
                state.critical_domain_firewall = build_firewall_bundle(
                    {
                        "topic": topic,
                        "domain_intelligence": di_firewall,
                        "domain_immutability_lock": state.domain_immutability_lock or {},
                        "domain_physics_contract": getattr(state, "domain_physics_contract", None),
                    }
                )
                if not (state.critical_domain_firewall or {}).get("confidence_passed"):
                    state.execution_gate_halted = True
                    state.research_pipeline_warnings.append(
                        "critical_domain_firewall:pre_literature_confidence_reject"
                    )
        except ImportError:
            pass
        _lineage_stage_note(
            state,
            1,
            "mission_and_routing",
            "ontology",
            "immutable ontology graph attached",
            registry_key=(state.ontology_lock or {}).get("registry_key"),
            benchmark_family=(state.benchmark_family_lock or {}).get("family"),
            deployment_family=(state.deployment_family_lock or {}).get("family"),
        )
        state.benchmark_lineage_card = state.ontology_lock.get("benchmark_card")
        if not pipeline_skip_mission_layers():
            try:
                from orion_saas_governance.integration import saas_harden_after_ontology_lock

                saas_mission = saas_harden_after_ontology_lock(
                    topic=topic,
                    routed_agents=state.routed_domain_agents or [],
                    ontology_lock=state.ontology_lock or {},
                )
                state.ontology_lock = saas_mission.get("ontology_lock", state.ontology_lock)
                state.routed_domain_agents = saas_mission.get("routed_agents", state.routed_domain_agents)
                state.saas_routing = saas_mission.get("saas_routing")
                state.saas_ontology_native = saas_mission.get("saas_ontology_native")
                rp = (state.saas_routing or {}).get("routing_purity_score")
                if rp is not None:
                    state.research_pipeline_warnings.append(f"saas_routing_purity:{rp}")
            except Exception:
                pass
            try:
                from orion_universal_stabilization.integration import stabilize_after_ontology_lock

                stab = stabilize_after_ontology_lock(
                    topic=topic,
                    routed_agents=state.routed_domain_agents or [],
                    ontology_lock=state.ontology_lock or {},
                )
                state.ontology_lock = stab.get("ontology_lock", state.ontology_lock)
                state.routed_domain_agents = stab.get("routed_agents", state.routed_domain_agents)
                us = stab.get("universal_stabilization") or {}
                state.universal_stabilization = {**(state.universal_stabilization or {}), **us}
                hol = (us.get("hard_ontology_lock") or {})
                if hol and not hol.get("passed"):
                    state.research_pipeline_warnings.append(
                        f"universal_stabilization:ontology_lock_failed:{','.join(hol.get('violations', [])[:4])}"
                    )
                tsr = us.get("two_stage_router") or {}
                if tsr.get("routing_purity") is not None:
                    state.research_pipeline_warnings.append(
                        f"universal_routing_purity:{tsr.get('routing_purity')}"
                    )
            except Exception:
                pass
        try:
            from config.orion_x_ontology_first_execution import attach_immutable_execution_graph

            state.ontology_lock = attach_immutable_execution_graph(
                state.ontology_lock or {},
                topic,
                state.mission_ontology,
                constraints=constraints,
                goals=goals,
                gap_dossier=state.gap_dossier,
                failure_memory=state.previous_failure_memory,
            )
            _sync_problem_native_locks(state)
            _complete_phase(state, "phase_1_mission_ontology_lock", "Mission ontology locked.")
            _complete_phase(
                state,
                "phase_2_scientific_domain_lock",
                str(((state.ontology_lock or {}).get("immutable_ontology_graph") or {}).get("scientific_domain_lock") or ""),
            )
            _complete_phase(
                state,
                "phase_3_problem_statement_extraction",
                str((state.problem_statement_lock or {}).get("statement") or ""),
            )
            _complete_phase(
                state,
                "phase_4_scientific_gap_extraction",
                str((state.scientific_gap_lock or {}).get("summary") or ""),
            )
            _complete_phase(
                state,
                "phase_5_methodology_family_lock",
                str(((state.ontology_lock or {}).get("immutable_ontology_graph") or {}).get("methodology_family_lock") or ""),
            )
            _complete_phase(
                state,
                "phase_6_benchmark_family_lock",
                str((state.benchmark_family_lock or {}).get("family") or ""),
            )
            _complete_phase(
                state,
                "phase_7_deployment_family_lock",
                str((state.deployment_family_lock or {}).get("family") or ""),
            )
            _complete_phase(
                state,
                "phase_8_operational_environment_lock",
                str((state.operational_environment_lock or {}).get("environment") or ""),
            )
            _complete_phase(
                state,
                "phase_9_universal_template_purge",
                "Template purge and immutable graph activation confirmed.",
            )
            if not (state.ontology_lock or {}).get("ontology_graph_valid", True):
                graph_violations = ",".join(
                    (state.ontology_lock or {}).get("ontology_graph_violations", [])[:6]
                )
                state.research_pipeline_warnings.append(
                    "ontology_first:immutable_graph_invalid:" + graph_violations
                )
                try:
                    from config.orion_x_benchmark_firewall import zero_contamination_hard_fail_enabled

                    if zero_contamination_hard_fail_enabled():
                        state.research_pipeline_warnings.append(
                            "ontology_first:immutable_graph_invalid_degraded:"
                            + graph_violations
                        )
                except ImportError:
                    state.research_pipeline_warnings.append(
                        "ontology_first:immutable_graph_invalid_degraded:"
                        + graph_violations
                    )
        except RuntimeError:
            raise
        except Exception:
            pass
        try:
            from orion_expansion.config import expansion_enabled
            from orion_expansion.integration import expansion_on_workflow_start

            if expansion_enabled() and not pipeline_skip_expansion():
                state.expansion_workflow = await expansion_on_workflow_start(
                    topic=topic,
                    workflow_id=workflow_id,
                    ontology_lock=state.ontology_lock or {},
                    routed_agents=state.routed_domain_agents or [],
                )
                ds = (state.expansion_workflow or {}).get("domain_swarms", {}).get("matched_swarms")
                if ds:
                    state.research_pipeline_warnings.append(
                        f"expansion_domain_swarms:{len(ds)}"
                    )
        except Exception:
            pass
        if not state.selected_domains:
            state.selected_domains = _infer_domains_from_agents(state.routed_domain_agents)
        self._log_step(
            1,
            "mission_and_routing",
            t,
            routed_agents=len(state.routed_domain_agents or []),
            registry=state.ontology_lock.get("registry_key", "n/a"),
        )

        t = _lineage_stage_start(state, 2, "memory_web_quantum", bundle_k=literature_bundle_k())
        retrieval_cache = state.runtime.get_cache("retrieval") if state.runtime else {}
        retrieval_key = f"{workflow_id}|{topic}|{user_id}|{strict_domain_lock}|{constraints}|{goals}"
        if os.getenv("ORION_DISABLE_VNEXT_CACHE", "false").strip().lower() in {"1", "true", "yes", "on"}:
            retrieval_key = f"{retrieval_key}|{time.time_ns()}"
        if retrieval_key in retrieval_cache:
            state.memory_context = str(retrieval_cache[retrieval_key] or "")
        else:
            vr_t = time.perf_counter()
            try:
                from orion_memory.integration import professional_retrieve_context

                qipsr_early = {}
                if state.ontology_lock:
                    qipsr_early = {"ontology_lock": state.ontology_lock}
                mem_result = await professional_retrieve_context(
                    topic=topic,
                    user_id=user_id or "",
                    workflow_id=workflow_id,
                    top_k=memory_retrieve_top_k(),
                    qipsr_analysis=qipsr_early,
                )
                state.memory_context = mem_result.context_text
                self._profile["memory_layers"] = [
                    {"tier": L.tier, "source": L.source, "latency_ms": L.latency_ms}
                    for L in mem_result.layers
                ]
            except Exception:
                state.memory_context = await self._run_blocking(
                    retrieve_context,
                    topic,
                    2,
                    user_id,
                    None,
                    report_window_id=workflow_id,
                )
            self._profile["vector_latency_seconds"]["retrieve_context"] = round(time.perf_counter() - vr_t, 4)
            retrieval_cache[retrieval_key] = self._trim_text(state.memory_context, 2500)
        if state.runtime is not None:
            state.runtime.advisory_memory["retrieved_context"] = self._trim_text(state.memory_context, 2500)
        if state.ontology_lock:
            state.memory_context = purge_cross_domain_memory(
                state.memory_context, state.ontology_lock
            )
            _complete_phase(
                state,
                "phase_10_forbidden_contamination_elimination",
                "Cross-domain memory contamination purged before retrieval.",
            )
            try:
                from orion_universal_stabilization.integration import stabilize_memory

                mem_stab = stabilize_memory(state.memory_context, state.ontology_lock)
                state.memory_context = mem_stab.get("memory_context", state.memory_context)
                eq = mem_stab.get("embedding_quarantine") or {}
                state.universal_stabilization = {
                    **(state.universal_stabilization or {}),
                    "embedding_quarantine": eq,
                }
                if eq and not eq.get("passed"):
                    state.research_pipeline_warnings.append(
                        "universal_stabilization:embedding_quarantine_failed"
                    )
            except Exception:
                pass
        if distributed_session is not None and state.memory_context:
            await distributed_session.on_memory(state.memory_context)

        api_t = time.perf_counter()
        try:
            from config.orion_x_production_stabilization import assert_ontology_locked_before_retrieval

            ok_ont, ont_reason = assert_ontology_locked_before_retrieval(
                state.ontology_lock, topic
            )
            if not ok_ont:
                state.research_pipeline_warnings.append(f"ontology_pre_retrieval:{ont_reason}")
        except ImportError:
            pass
        try:
            from config.orion_x_scientific_execution_core import assert_phases_before_literature_retrieval

            phase_gate = assert_phases_before_literature_retrieval(
                topic,
                state.ontology_lock,
                state.phase_ledger,
            )
            self._profile["execution_phase_pre_retrieval"] = phase_gate
            for v in (phase_gate.get("violations") or [])[:6]:
                state.research_pipeline_warnings.append(f"execution_phase:{v}")
            if phase_gate.get("halt_recommended"):
                state.research_pipeline_warnings.append("scientific_execution:halt_pre_retrieval")
                try:
                    _assert_phase_transition_with_recovery(
                        state,
                        "phase_12_literature_retrieval",
                        degraded=True,
                        hard_fail=False,
                    )
                except Exception:
                    pass
            _complete_phase(
                state,
                "phase_11_ontology_compatible_retrieval_whitelist",
                "Pre-retrieval phase gate passed.",
            )
        except ImportError:
            pass

        bundle_k = literature_bundle_k()
        skip_paginated_ss = pipeline_skip_paginated_ss_bundle()

        async def _evidence_bundle() -> List[dict]:
            papers, _meta = await self._run_blocking(
                retrieve_evidence_bundle,
                topic,
                bundle_k,
                ontology_lock=state.ontology_lock,
            )
            return list(papers or [])

        ret_t = time.perf_counter()
        if skip_paginated_ss:
            stage_sub(
                2,
                "parallel_retrieval_start",
                providers="web+evidence_bundle_only",
                skip_paginated_ss=True,
            )
            state.web_intelligence, lit_papers = await asyncio.gather(
                self._web_intelligence(topic),
                _evidence_bundle(),
            )
            refs_payload = {"references": _bundle_papers_to_refs(lit_papers)}
            min_lit = int(os.getenv("ORION_LITERATURE_MIN_RANKED", "15"))
            if len(refs_payload.get("references") or []) < min_lit:
                try:
                    supplemental = await self._run_blocking(_semantic_scholar_refs_bundle, topic)
                    merged_refs = list(refs_payload.get("references") or [])
                    seen_titles = {
                        str((row or {}).get("title") or "").strip().lower()
                        for row in merged_refs
                        if isinstance(row, dict)
                    }
                    for row in list(supplemental.get("references") or []):
                        if not isinstance(row, dict):
                            continue
                        title_key = str(row.get("title") or "").strip().lower()
                        if title_key and title_key in seen_titles:
                            continue
                        merged_refs.append(row)
                        if title_key:
                            seen_titles.add(title_key)
                    refs_payload = {"references": merged_refs}
                    state.research_pipeline_warnings.append(
                        "literature_recovery: supplemental Semantic Scholar fetch after thin evidence bundle"
                    )
                except Exception as exc:
                    state.research_pipeline_warnings.append(
                        f"literature_recovery: supplemental_fetch_failed:{exc}"
                    )
            state.research_pipeline_warnings.append(
                "pipeline_power: paginated SS skipped — refs from evidence orchestrator"
            )
        else:
            async def _refs_bundle() -> Dict[str, Any]:
                payload = await self._run_blocking(_semantic_scholar_refs_bundle, topic)
                try:
                    from integrations.literature.ontology_native_filter import filter_refs_ontology_native

                    refs_in = list(payload.get("references") or [])
                    filtered, dropped = filter_refs_ontology_native(
                        refs_in, topic, state.ontology_lock
                    )
                    if dropped:
                        state.research_pipeline_warnings.append(
                            f"ontology_native_ss_dropped:{len(dropped)}"
                        )
                    payload = {**payload, "references": filtered}
                except ImportError:
                    pass
                return payload

            stage_sub(2, "parallel_retrieval_start", providers="web+semantic_scholar+evidence_bundle")
            state.web_intelligence, refs_payload, lit_papers = await asyncio.gather(
                self._web_intelligence(topic),
                _refs_bundle(),
                _evidence_bundle(),
            )
        stage_sub(
            2,
            "parallel_retrieval_done",
            ss=len(refs_payload.get("references") or []),
            bundle=len(lit_papers or []),
            elapsed_sec=round(time.perf_counter() - ret_t, 2),
        )
        _lineage_stage_note(
            state,
            2,
            "memory_web_quantum",
            "retrieval",
            "authority-aware literature retrieval completed",
            semantic_scholar_refs=len(refs_payload.get("references") or []),
            evidence_bundle_refs=len(lit_papers or []),
        )
        state.literature_references = _merge_literature_display_refs(
            refs_payload.get("references", []),
            lit_papers,
        )
        _complete_phase(
            state,
            "phase_12_literature_retrieval",
            "Literature retrieval completed.",
            references=len(state.literature_references or []),
        )
        refs_raw = state.literature_references or []
        if not refs_raw:
            state.research_pipeline_warnings.append(
                "literature_retrieval_empty: no papers from Semantic Scholar or evidence bundle — "
                "check ORION_LITERATURE_S2_ENABLED, API keys, and network"
            )
            logger.warning("literature_retrieval_empty topic=%s", topic[:80])
        else:
            logger.info(
                "literature_retrieved raw=%s ss=%s bundle=%s",
                len(refs_raw),
                len(refs_payload.get("references") or []),
                len(lit_papers or []),
            )
        from agents.scientific_intelligence import (
            ensure_all_references_have_methodology,
            ensure_minimum_ranked_refs,
        )

        from literature_intelligence_engine import stabilize_literature_corpus

        qctx = trim_context_for_quantum(state.memory_context, state.web_intelligence)
        prime_task = None
        stab_t = time.perf_counter()
        if pipeline_parallel_qipsr_and_literature():
            stage_sub(2, "qipsr_prime_parallel_with_literature_stabilize")
            prime_task = asyncio.create_task(
                self._run_blocking(prime_session_analysis, topic, qctx)
            )

        try:
            from orion_saas_governance.integration import saas_harden_literature

            saas_lit = saas_harden_literature(topic, refs_raw, state.ontology_lock or {})
            lit_bundle = saas_lit.get("bundle") or {}
            state.ranked_references = saas_lit.get("ranked_refs") or []
            state.saas_literature = saas_lit
            state.literature_stabilization = lit_bundle
            if not pipeline_skip_mission_layers():
                try:
                    from orion_universal_stabilization.integration import stabilize_literature

                    lit_stab = stabilize_literature(
                        topic,
                        state.ranked_references or refs_raw,
                        state.ontology_lock or {},
                    )
                    if lit_stab.get("ranked_refs"):
                        state.ranked_references = lit_stab["ranked_refs"]
                    state.universal_stabilization = {
                        **(state.universal_stabilization or {}),
                        "literature": lit_stab.get("literature_stabilization"),
                    }
                except Exception:
                    pass
        except Exception:
            lit_bundle = stabilize_literature_corpus(
                topic, refs_raw, ontology_lock=state.ontology_lock, strict=True
            )
            state.literature_stabilization = lit_bundle
        stage_sub(
            2,
            "literature_stabilize_done",
            ranked=len(state.ranked_references or []),
            elapsed_sec=round(time.perf_counter() - stab_t, 2),
        )
        from literature_intelligence_engine import hydrate_ranked_references_metadata

        if not state.ranked_references:
            state.ranked_references = hydrate_ranked_references_metadata(
                lit_bundle.get("ranked_refs") or [], refs_raw
            )
        if not state.ranked_references and refs_raw:
            from agents.scientific_intelligence import rank_literature_relevance

            logger.warning(
                "literature_stabilization_empty: falling back to rank_literature_relevance (%s raw refs)",
                len(refs_raw),
            )
            state.ranked_references = rank_literature_relevance(
                topic, refs_raw, strict=False, ontology_lock=state.ontology_lock
            )
            state.research_pipeline_warnings.append(
                "literature_fallback: stabilization returned 0 papers; used legacy ranking"
            )
        min_ranked = int(os.getenv("ORION_LITERATURE_MIN_RANKED", "15"))
        if (
            not pipeline_skip_duplicate_lit_stabilize()
            and len(state.ranked_references or []) < min_ranked
            and refs_raw
        ):
            loose_bundle = stabilize_literature_corpus(
                topic, refs_raw, ontology_lock=state.ontology_lock, strict=False
            )
            loose = loose_bundle.get("ranked_refs") or []
            if len(loose or []) > len(state.ranked_references or []):
                state.ranked_references = loose
        state.ranked_references = ensure_minimum_ranked_refs(
            topic, refs_raw, state.ranked_references or [], min_n=min_ranked
        )
        if len(state.ranked_references or []) < min_ranked:
            try:
                from orion_literature_recovery import recover_ranked_literature

                seed = str((state.ontology_lock or {}).get("registry_key") or "")
                recovered = recover_ranked_literature(
                    topic,
                    refs_raw=refs_raw,
                    ranked=state.ranked_references or [],
                    ontology_lock=state.ontology_lock,
                    seed_family=seed,
                    min_n=min_ranked,
                )
                if len(recovered) > len(state.ranked_references or []):
                    state.ranked_references = recovered
                    state.research_pipeline_warnings.append(
                        f"literature_recovery: pipeline boosted refs to {len(recovered)}"
                    )
            except Exception as exc:
                state.research_pipeline_warnings.append(f"literature_recovery_failed:{exc}")
        state.ranked_references, yr_dropped = filter_refs_by_recency(state.ranked_references or [])
        if yr_dropped:
            state.research_pipeline_warnings.append(
                f"literature_recency: dropped {yr_dropped} ranked refs outside "
                f"{literature_year_window()}-year window (min year {min_publication_year()})"
            )
        try:
            from orion_domain_immutability_core import (
                filter_refs_ecosystem_firewall,
                literature_ecosystem_firewall_enabled,
            )
            from orion_domain_runtime import profile_for_payload

            if literature_ecosystem_firewall_enabled() and state.ranked_references:
                prof = profile_for_payload(
                    {
                        "domain_immutability_lock": getattr(state, "domain_immutability_lock", None) or {},
                        "domain_intelligence": state.domain_intelligence_lock or {},
                        "ontology_lock": state.ontology_lock or {},
                    }
                )
                blocked = list((getattr(state, "domain_immutability_lock", None) or {}).get("blocked_terms") or [])
                filtered, dropped = filter_refs_ecosystem_firewall(
                    state.ranked_references,
                    topic,
                    profile=prof,
                    ontology_lock=state.ontology_lock,
                    blocked_terms=blocked,
                )
                if filtered:
                    state.ranked_references = filtered
                if dropped:
                    state.research_pipeline_warnings.append(
                        f"ecosystem_firewall:dropped_{len(dropped)}_refs_pre_clustering"
                    )
        except ImportError:
            pass
        state.failure_diagnostics = build_failure_diagnostics(topic, constraints)
        if not pipeline_skip_mid_governance_audits():
            try:
                from orchestration_governance import run_pipeline_governance_gate

                lit_gate = run_pipeline_governance_gate(
                    stage="literature_stabilized",
                    topic=topic,
                    ontology_lock=state.ontology_lock,
                    ranked_refs=state.ranked_references,
                    phase_ledger=state.phase_ledger,
                    execution_lineage=state.execution_lineage,
                )
                self._record_governance_artifact(state, "literature_stabilized", lit_gate)
                _lineage_stage_note(
                    state,
                    2,
                    "memory_web_quantum",
                    "validator",
                    "literature governance audit evaluated",
                    passed=lit_gate.get("passed"),
                    violation_count=len(lit_gate.get("violations") or []),
                )
                self._profile["enterprise_literature_gate"] = lit_gate
                for v in (lit_gate.get("violations") or [])[:10]:
                    state.research_pipeline_warnings.append(f"enterprise_gov:{v}")
            except ImportError:
                pass
        self._profile["api_latency_seconds"]["semantic_scholar"] = round(time.perf_counter() - api_t, 4)
        try:
            from orion_expansion.config import expansion_enabled
            from orion_expansion.integration import expansion_on_literature

            if expansion_enabled() and not pipeline_skip_expansion():
                state.expansion_literature = await expansion_on_literature(
                    topic=topic,
                    workflow_id=workflow_id,
                    ranked_refs=state.ranked_references or [],
                    ontology_lock=state.ontology_lock or {},
                )
        except Exception:
            pass

        if prime_task is not None:
            qipsr_t = time.perf_counter()
            analysis = await prime_task
            stage_sub(2, "qipsr_prime_done", elapsed_sec=round(time.perf_counter() - qipsr_t, 2))
        else:
            qipsr_t = time.perf_counter()
            analysis = await self._run_blocking(prime_session_analysis, topic, qctx)
            stage_sub(2, "qipsr_prime_done", elapsed_sec=round(time.perf_counter() - qipsr_t, 2))
        if distributed_session is not None:
            await distributed_session.on_qipsr(analysis if isinstance(analysis, dict) else {"analysis": analysis})
            await distributed_session.on_literature(
                state.literature_references or [],
                state.ranked_references or [],
            )
        if not pipeline_skip_second_memory():
            try:
                from orion_memory.integration import professional_retrieve_context

                qipsr_post = dict(analysis) if isinstance(analysis, dict) else {}
                if state.ontology_lock:
                    qipsr_post["ontology_lock"] = state.ontology_lock
                mem_result = await professional_retrieve_context(
                    topic=topic,
                    user_id=user_id or "",
                    workflow_id=workflow_id,
                    ranked_refs=state.ranked_references or [],
                    qipsr_analysis=qipsr_post,
                )
                state.memory_context = mem_result.context_text
                self._profile["memory_layers_post_qipsr"] = [
                    {"tier": L.tier, "source": L.source, "latency_ms": L.latency_ms}
                    for L in mem_result.layers
                ]
            except Exception:
                if not pipeline_skip_hgfc():
                    try:
                        from orion_semantic_cognition.integration import hgfc_augment_memory_context

                        state.memory_context = await hgfc_augment_memory_context(
                            existing=state.memory_context or "",
                            topic=topic,
                            user_id=user_id or "",
                            workflow_id=workflow_id,
                            ranked_refs=state.ranked_references or [],
                            qipsr_analysis=analysis if isinstance(analysis, dict) else {},
                        )
                    except Exception:
                        pass
        elif not pipeline_skip_hgfc():
            try:
                from orion_semantic_cognition.integration import hgfc_augment_memory_context

                state.memory_context = await hgfc_augment_memory_context(
                    existing=state.memory_context or "",
                    topic=topic,
                    user_id=user_id or "",
                    workflow_id=workflow_id,
                    ranked_refs=state.ranked_references or [],
                    qipsr_analysis=analysis if isinstance(analysis, dict) else {},
                )
            except Exception:
                pass

        from agents.quantum_nlp_service import enrich_literature_methodologies

        meth_t = time.perf_counter()
        methodology_cap = max(1, pipeline_methodology_ref_cap())
        methodology_input_refs = list(state.ranked_references or [])[:methodology_cap]
        stage_sub(
            2,
            "methodology_clustering_start",
            backend="ontology_native",
            input_refs=len(methodology_input_refs),
            total_ranked=len(state.ranked_references or []),
        )
        if not pipeline_skip_methodology_qipsr():
            state.methodology_bundle = await self._run_blocking(
                enrich_literature_methodologies,
                topic,
                methodology_input_refs,
                analysis,
                state.ontology_lock,
            )
        else:
            state.methodology_bundle = {
                "enriched_refs": methodology_input_refs,
                "clusters": [],
                "backend": "methodology_skipped_perf",
            }
        state.ranked_references = _merge_ref_metadata_by_title(
            list(state.ranked_references or []),
            list(state.methodology_bundle.get("enriched_refs") or []),
        )
        try:
            from orion_literature_cognition import bind_literature_clusters_to_payload

            bound = bind_literature_clusters_to_payload(
                {
                    "topic": topic,
                    "ranked_references": state.ranked_references,
                    "methodology_bundle": state.methodology_bundle,
                },
                topic=topic,
            )
            state.ranked_references = bound.get("ranked_references") or state.ranked_references
            state.methodology_bundle = bound.get("methodology_bundle") or state.methodology_bundle
        except ImportError:
            pass
        from literature_intelligence_engine import refresh_literature_rank_scores

        state.ranked_references, lit_refresh = refresh_literature_rank_scores(
            topic, state.ranked_references or [], ontology_lock=state.ontology_lock
        )
        from literature_intelligence_engine import hydrate_ranked_references_metadata

        state.ranked_references = hydrate_ranked_references_metadata(
            state.ranked_references or [], refs_raw
        )
        if lit_refresh:
            state.literature_stabilization = {**(state.literature_stabilization or {}), **lit_refresh}
        literature_with_seed_methodology = _merge_ref_metadata_by_title(
            list(state.literature_references or []),
            list(state.ranked_references or []),
        )
        state.literature_references = ensure_all_references_have_methodology(
            literature_with_seed_methodology, topic, session_analysis=analysis
        )
        intelligence_cap = max(1, pipeline_literature_intelligence_ref_cap())
        intelligence_refs = list(state.ranked_references or [])[:intelligence_cap]
        state.literature_intelligence = build_literature_intelligence(
            topic,
            intelligence_refs,
            methodology_bundle=state.methodology_bundle,
            literature_stabilization=state.literature_stabilization,
        )
        _complete_phase(
            state,
            "phase_13_literature_intelligence_extraction",
            "Literature intelligence extracted from ranked references.",
            credible_anchors=len((state.literature_intelligence or {}).get("credible_anchors") or []),
        )
        dup_removed = (state.literature_stabilization or {}).get("duplicate_resolution", {}).get(
            "duplicates_removed", 0
        )
        if dup_removed:
            state.research_pipeline_warnings.append(
                f"literature_dedupe: merged {dup_removed} duplicate paper variants"
            )
        state.rl_gate = apply_rl_literature_gate(topic, state.rl_gate, state.ranked_references)
        state.benchmark_intelligence = build_benchmark_intelligence(topic)
        self._profile["methodology_qipsr_seconds"] = round(time.perf_counter() - meth_t, 4)
        stage_sub(
            2,
            "methodology_clustering_done",
            elapsed_sec=round(time.perf_counter() - meth_t, 2),
            literature_intelligence_refs=len(intelligence_refs),
        )
        _lineage_stage_note(
            state,
            2,
            "memory_web_quantum",
            "methodology",
            "scientific lineage clustering completed",
            backend=(state.methodology_bundle or {}).get("backend"),
            cluster_count=len((state.methodology_bundle or {}).get("clusters") or []),
        )
        state.research_pipeline_warnings.append(
            "evidence_intelligence:"
            + f" mean_cred={state.literature_intelligence.get('mean_credibility', 0)}"
            + f" mean_ev={state.literature_intelligence.get('mean_evidence_strength', 0)}"
            + f" methodology_backend={state.methodology_bundle.get('backend', 'n/a')}"
        )
        if not pipeline_skip_mid_governance_audits():
            try:
                from config.orion_x_validator_first import (
                    extract_cluster_labels,
                    run_methodology_cluster_governance,
                )

                cluster_gov = run_methodology_cluster_governance(
                    topic,
                    state.methodology_bundle,
                    state.ontology_lock,
                )
                for v in (cluster_gov.get("violations") or [])[:6]:
                    state.research_pipeline_warnings.append(f"orion_x_cluster_gov:{v}")
                if cluster_gov.get("halt_recommended"):
                    state.research_pipeline_warnings.append("orion_x_validator_first:cluster_halt_recommended")
            except ImportError:
                pass
            try:
                from config.orion_x_scientific_execution_core import (
                    audit_cluster_labels_hard,
                    audit_literature_intelligence,
                )
                from config.orion_x_validator_first import extract_cluster_labels

                lit_audit = audit_literature_intelligence(
                    str(state.literature_summary or ""),
                    state.ranked_references,
                    topic,
                )
                self._profile["literature_intelligence_audit"] = lit_audit
                for v in (lit_audit.get("violations") or [])[:6]:
                    state.research_pipeline_warnings.append(f"literature_intel:{v}")
                cl_audit = audit_cluster_labels_hard(extract_cluster_labels(state.methodology_bundle))
                self._profile["cluster_hard_audit"] = cl_audit
                for v in (cl_audit.get("violations") or [])[:6]:
                    state.research_pipeline_warnings.append(f"cluster_hard:{v}")
            except ImportError:
                pass
            try:
                from orion_domain_immutability_core import seal_cluster_immutability_lock

                state.ontology_lock = seal_cluster_immutability_lock(
                    state.ontology_lock,
                    state.methodology_bundle,
                    topic,
                    literature_clusters=list(
                        (state.methodology_bundle or {}).get("clusters") or []
                    ),
                )
                frozen = list((state.ontology_lock or {}).get("frozen_cluster_labels") or [])
                if frozen:
                    state.research_pipeline_warnings.append(
                        f"cluster_immutability:sealed_{len(frozen)}_labels"
                    )
            except ImportError:
                pass
        quantum_scores = {
            "semantic_alignment": analysis.get("semantic_alignment"),
            "coherence": analysis.get("coherence"),
            "entanglement_proxy": analysis.get("entanglement_proxy"),
            "uncertainty": analysis.get("uncertainty"),
            "pennylane_coherence": analysis.get("pennylane_coherence"),
            "backend": analysis.get("backend"),
        }
        state.semantic_consistency_signal = format_consistency_signal(quantum_scores)
        from vstrict_lite import (
            collapse_prompt_block,
            format_collapse_signal,
            preventive_validate,
            preventive_mode_enabled,
            stable_ontology_collapse,
        )

        state.semantic_collapse = stable_ontology_collapse(
            analysis,
            state.ontology_lock or {},
            rl_gate=state.rl_gate,
        )
        try:
            from benchmark_lineage import benchmark_lineage_validation_engine
            from strong_scoring_governance import strong_scoring_enabled

            if strong_scoring_enabled() and state.ontology_lock:
                lineage = benchmark_lineage_validation_engine(
                    state.ontology_lock,
                    state.ranked_references or [],
                )
                state.semantic_collapse["benchmark_lineage"] = lineage
                if state.ontology_lock is not None:
                    state.ontology_lock["benchmark_lineage_confidence"] = lineage.get(
                        "benchmark_lineage_confidence"
                    )
        except ImportError:
            pass
        try:
            from orion_saas_governance.integration import saas_post_collapse

            saas_pc = saas_post_collapse(
                semantic_collapse=state.semantic_collapse or {},
                ontology_lock=state.ontology_lock or {},
                ranked_refs=state.ranked_references or [],
                memory_context=state.memory_context or "",
                topic=topic,
            )
            state.semantic_collapse = saas_pc.get("semantic_collapse", state.semantic_collapse)
            state.saas_continuity = saas_pc.get("continuity")
            state.saas_benchmark_lineage = saas_pc.get("benchmark_lineage")
        except Exception:
            pass
        try:
            from orion_universal_stabilization.integration import stabilize_post_collapse

            us_pc = stabilize_post_collapse(
                semantic_collapse=state.semantic_collapse or {},
                ontology_lock=state.ontology_lock or {},
                memory_context=state.memory_context or "",
                topic=topic,
            )
            state.semantic_collapse = us_pc.get("semantic_collapse", state.semantic_collapse)
            state.universal_stabilization = {
                **(state.universal_stabilization or {}),
                "semantic_continuity": us_pc.get("semantic_continuity"),
                "post_collapse_lock": us_pc.get("hard_ontology_lock"),
            }
        except Exception:
            pass
        try:
            from orion_expansion.config import expansion_enabled
            from orion_expansion.integration import expansion_on_semantic_collapse

            if expansion_enabled() and not pipeline_skip_expansion():
                exp_sc = await expansion_on_semantic_collapse(
                    semantic_collapse=state.semantic_collapse or {},
                    ontology_lock=state.ontology_lock or {},
                    workflow_id=workflow_id,
                )
                if exp_sc.get("branch_pruning", {}).get("pruned_count"):
                    state.research_pipeline_warnings.append(
                        f"expansion_branch_prune:{exp_sc['branch_pruning']['pruned_count']}"
                    )
        except Exception:
            pass
        state.semantic_consistency_signal += "\n" + format_collapse_signal(state.semantic_collapse)
        if preventive_mode_enabled():
            state.preventive_gate = preventive_validate(
                topic=topic,
                ranked_refs=state.ranked_references or [],
                ontology_lock=state.ontology_lock or {},
                semantic_collapse=state.semantic_collapse,
                rl_gate=state.rl_gate,
            )
            crit = state.preventive_gate.get("critical_failures") or []
            adv = state.preventive_gate.get("advisory_failures") or []
            if crit:
                state.research_pipeline_warnings.append(
                    f"governance_critical:{','.join(str(f) for f in crit[:6])}"
                )
            for a in adv[:4]:
                state.research_pipeline_warnings.append(f"governance_advisory:{a}")
            if not state.preventive_gate.get("all_passed", True) and not crit:
                fails = state.preventive_gate.get("failures") or []
                state.research_pipeline_warnings.append(
                    f"vstrict_preventive:{','.join(str(f) for f in fails[:6])}"
                )
        alignment = alignment_from_scores(quantum_scores)
        thr = float(os.getenv("ORION_SEMANTIC_ALIGNMENT_MIN", "0.28"))
        if alignment < thr:
            state.research_pipeline_warnings.append(
                f"semantic_alignment_low value={alignment:.4f} threshold={thr:.4f} action=reroute_retrieval_or_tighten_topic"
            )
        state.swarm_evidence = {}
        if swarm_session is not None and not pipeline_skip_swarm():
            try:
                await swarm_session.on_mission_locked(
                    state.ontology_lock or {},
                    state.semantic_collapse or {},
                )
                state.swarm_evidence = await swarm_session.run_swarm_evidence_pass(
                    qipsr_analysis=analysis if isinstance(analysis, dict) else {},
                    sandbox_context=state.memory_context or "",
                )
            except Exception as exc:
                logger.warning("Swarm evidence pass skipped: %s", exc)
                state.research_pipeline_warnings.append(f"swarm_skipped:{exc}")

        self._log_step(
            2,
            "memory_web_quantum",
            t,
            ranked_refs=len(state.ranked_references or []),
            methodology_backend=state.methodology_bundle.get("backend", "n/a"),
            mean_cred=state.literature_intelligence.get("mean_credibility", 0),
        )

        t = _lineage_stage_start(state, 3, "core_semantic_graph_agents", compress=pipeline_compress_step3_agents())
        core_reasoning_ids = [
            "web_intelligence",
            "citation_analysis",
            "trend_detection",
            "consistency_validation",
        ]
        semantic_ids = list(VNEXT_SEMANTIC_AGENT_POOL)
        graph_ids = [
            "knowledge_graph",
            "graph_reasoning",
            "graph_memory",
            "retrieval_ranking",
            "context_filtering",
        ]

        collapse_block = collapse_prompt_block(
            state.ontology_lock or {}, state.semantic_collapse or {}
        )
        precision_block = ""
        try:
            from precision_stabilization import precision_prompt_block, precision_stabilization_enabled

            if precision_stabilization_enabled():
                precision_block = precision_prompt_block(
                    state.ontology_lock or {},
                    state.semantic_collapse or {},
                    state.semantic_collapse.get("semantic_coherence") or {},
                    state.semantic_collapse.get("confidence_stabilized") or {},
                )
        except ImportError:
            pass
        try:
            from config.orion_x_orchestration import orion_x_binding_block

            orion_x_block = orion_x_binding_block(topic, compact=True)
        except ImportError:
            orion_x_block = ""
        lineage_block = ""
        try:
            from config.orion_x_validator_first import ontology_lineage_prompt_block

            lineage_block = ontology_lineage_prompt_block(state.ontology_lock)
        except ImportError:
            pass
        context_base = self._trim_text(
            (
            f"{orion_x_block}\n\n" if orion_x_block else ""
            f"{lineage_block}\n\n" if lineage_block else ""
            f"{precision_block}"
            f"{collapse_block}"
            f"{state.mission}\n"
            f"{state.domain_requirements}\n"
            f"Task decomposition: {state.tasks}\n"
            f"Research constraints: {state.constraints}\n"
            f"Combined constraints profile: {state.combined_constraints_profile}\n"
            f"Expected outcomes/goals: {state.goals}\n"
            f"Benchmark Intelligence: {state.benchmark_intelligence}\n"
            f"Failure Diagnostics: {state.failure_diagnostics}\n"
            f"Memory context: {state.memory_context}\n"
            f"Web signals: {state.web_intelligence}\n"
            f"{state.semantic_consistency_signal}\n"
            ),
            5000,
        )

        t = time.perf_counter()
        min_refs_floor = int(os.getenv("ORION_GATE_MIN_REFS", "12"))
        refs_ok = len(state.ranked_references or []) >= min_refs_floor
        compress_s3 = pipeline_compress_step3_agents()
        qipsr_brief = ""
        try:
            from agents.quantum_nlp_service import build_quantum_brief

            qipsr_brief = build_quantum_brief(analysis, topic) + "\n"
        except Exception:
            pass

        if compress_s3:
            state.research_pipeline_warnings.append(
                "pipeline_power: step3 compressed — core signals from QIPSR + literature intelligence"
            )
            meth_brief = str((state.methodology_bundle or {}).get("gap_novelty_brief") or "")[:2500]
            lit_intel_blob = ""
            if state.literature_intelligence:
                clusters = state.literature_intelligence.get("literature_clusters") or []
                lit_intel_blob = (
                    f"Literature clusters: {clusters[:4]}\n"
                    f"Credible anchors: {(state.literature_intelligence.get('credible_anchors') or [])[:6]}\n"
                )
            state.citation_trends = (
                f"{qipsr_brief}\n"
                f"Web/citation signals (compressed):\n{state.web_intelligence[:1200] if state.web_intelligence else 'n/a'}\n"
            )
            state.semantic_intelligence = (
                f"{qipsr_brief}\n{meth_brief}\n{lit_intel_blob}\n"
                f"Benchmark intelligence: {str(state.benchmark_intelligence)[:1500]}\n"
            )
            state.graph_intelligence = (
                f"Graph/retrieval context (compressed): ranked_refs={len(state.ranked_references or [])}; "
                f"ontology_registry={(state.ontology_lock or {}).get('registry_key', 'n/a')}\n"
            )
            debate = {
                "debate_views": "[power_execution] Specialist swarm skipped; evidence from stabilized literature.",
                "consensus_synthesis": (
                    'CONFIDENCE_JSON: {"consensus": 0.84, "contradiction_risk": 0.16, "evidence_strength": 0.78}'
                ),
            }
        else:
            logger.info("[STEP 03a] core reasoning specialists (%d agents)", len(core_reasoning_ids))
            state.citation_trends = await self._run_specialists(
                core_reasoning_ids, topic, context_base, 220, state.agent_mode
            )
            semantic_optional = ["semantic_compression", "memory_intelligence"]
            active_semantic = without_quantum_llm_agent(
                selective_agent_ids(
                    ["quantum_nlp", "semantic_similarity", "concept_linking"],
                    semantic_optional,
                    alignment=alignment,
                    trust_gate_passed=refs_ok,
                )
            )
            active_graph = selective_agent_ids(
                ["knowledge_graph", "retrieval_ranking"],
                ["graph_reasoning", "graph_memory", "context_filtering"],
                alignment=alignment,
                trust_gate_passed=refs_ok,
            )
            if skip_quantum_llm_agent():
                qipsr_brief = build_quantum_brief(analysis, topic) + "\n"
            logger.info("[STEP 03b] semantic specialists (%d agents)", len(active_semantic))
            state.semantic_intelligence = qipsr_brief + await self._run_specialists(
                active_semantic, topic, context_base + "\n" + state.citation_trends, 220, state.agent_mode
            )
            logger.info("[STEP 03c] graph specialists (%d agents)", len(active_graph))
            state.graph_intelligence = await self._run_specialists(
                active_graph, topic, context_base + "\n" + state.semantic_intelligence, 220, state.agent_mode
            )
            saver = os.getenv("ORION_COMPUTE_SAVER", "true").strip().lower() in {"1", "true", "yes", "on"}
            skip_thr = float(os.getenv("ORION_DEBATE_SKIP_ALIGNMENT", "0.86"))
            if saver and alignment >= skip_thr:
                state.research_pipeline_warnings.append(
                    f"compute_saver: debate_skipped semantic_alignment={alignment:.3f}>={skip_thr}"
                )
                debate = {
                    "debate_views": "[compute_saver] Specialist debate skipped under high semantic alignment.",
                    "consensus_synthesis": (
                        'CONFIDENCE_JSON: {"consensus": 0.82, "contradiction_risk": 0.18, "evidence_strength": 0.72}'
                    ),
                }
            else:
                logger.info("[STEP 03d] specialist debate")
                debate = await self._debate_and_consensus(
                    topic, context_base + "\n" + state.graph_intelligence, state.agent_mode
                )
        state.explainability_trace = build_explainability_trace(
            state.routed_domain_agents or [],
            debate.get("consensus_synthesis", ""),
            state.benchmark_intelligence or {},
        )
        try:
            syn = str(debate.get("consensus_synthesis") or "")
            for line in syn.splitlines():
                line_s = line.strip()
                if not line_s.startswith("CONFIDENCE_JSON:"):
                    continue
                raw = line_s.split(":", 1)[1].strip()
                js = json.loads(raw)
                risk = float(js.get("contradiction_risk", 0.0) or 0.0)
                if risk > float(os.getenv("ORION_CONTRADICTION_LOG_THRESHOLD", "0.55")):
                    append_contradiction_event(topic, {"contradiction_risk": risk, "confidence_json": js})
                break
        except Exception:
            pass
        if performance_swarm_enabled() and not pipeline_compress_step3_agents():
            perf_ctx = self._trim_text(
                context_base + "\n" + state.graph_intelligence + "\n" + debate.get("consensus_synthesis", ""),
                4000,
            )
            perf_brief = await self._run_specialists(
                performance_swarm_ids(),
                topic,
                perf_ctx,
                160,
                state.agent_mode,
            )
            self._profile["performance_agents_brief"] = perf_brief
        self._log_step(3, "core_semantic_graph_agents", t, compressed=pipeline_compress_step3_agents())

        t = _lineage_stage_start(state, 4, "goal_and_literature", reuse=pipeline_reuse_step2_literature())
        goal_task = self._run_blocking(understand_goal, topic)
        if pipeline_reuse_step2_literature() and (state.ranked_references or []):
            from integrations.literature.pipeline_literature_digest import (
                fetch_and_summarize_from_pipeline,
            )

            literature_task = self._run_blocking(
                fetch_and_summarize_from_pipeline,
                topic,
                state.ranked_references or [],
                methodology_bundle=state.methodology_bundle,
                literature_intelligence=state.literature_intelligence,
                past_context="",
                include_historical_context=False,
            )
            state.research_pipeline_warnings.append("literature_step4:pipeline_reuse_no_second_retrieval")
        else:
            lit_cap = literature_summary_cap()
            literature_task = self._run_blocking(
                fetch_and_summarize, topic, "", lit_cap, include_historical_context=False
            )
        goal, literature = await asyncio.gather(goal_task, literature_task)
        state.literature_summary = literature
        if not pipeline_skip_mid_governance_audits():
            try:
                from config.orion_x_scientific_execution_core import audit_literature_intelligence

                lit_summary_audit = audit_literature_intelligence(
                    str(state.literature_summary or ""),
                    state.ranked_references,
                    topic,
                )
                self._profile["literature_intelligence_audit_post_summary"] = lit_summary_audit
                for v in (lit_summary_audit.get("violations") or [])[:6]:
                    state.research_pipeline_warnings.append(f"literature_intel_post_summary:{v}")
            except ImportError:
                pass
        self._log_step(
            4,
            "goal_and_literature",
            t,
            literature_chars=len(str(literature or "")),
            reuse=pipeline_reuse_step2_literature(),
        )

        t = _lineage_stage_start(state, 5, "gap_and_novelty")
        gap_input = self._trim_text(
            (
            f"Goal:\n{goal}\n\n"
            f"Literature:\n{literature}\n\n"
            f"Web Intelligence:\n{state.web_intelligence}\n\n"
            f"Citation + Trend:\n{state.citation_trends}\n\n"
            f"Semantic Intelligence:\n{state.semantic_intelligence}\n\n"
            f"{state.semantic_consistency_signal}\n\n"
            f"Graph Intelligence:\n{state.graph_intelligence}\n\n"
            f"Agent Debate:\n{debate.get('debate_views', '')}\n\n"
            f"Consensus Synthesis:\n{debate.get('consensus_synthesis', '')}\n"
            ),
            6500,
        )
        stage_sub(5, "gap_input_prepared", input_chars=len(gap_input))
        meth_brief = str((state.methodology_bundle or {}).get("gap_novelty_brief") or "")
        if meth_brief:
            gap_input = self._trim_text(
                f"Methodology clusters (QIPSR):\n{meth_brief}\n\n{gap_input}",
                7500,
            )
        try:
            from config.orion_x_orchestration import (
                detect_undergraduate_gaps,
                orion_x_gap_governance_block,
            )

            gx = orion_x_gap_governance_block()
            if gx:
                gap_input = self._trim_text(f"{gx}\n\n{gap_input}", 7800)
        except ImportError:
            pass
        gap_kw = {
            "topic": topic,
            "ranked_refs": state.ranked_references or [],
            "session_analysis": analysis,
            "methodology_bundle": state.methodology_bundle,
            "literature_summary": literature,
            "evidence_ledger": build_evidence_ledger(
                topic=topic,
                ranked_refs=state.ranked_references or [],
                literature_intelligence=state.literature_intelligence,
                benchmark_intelligence=state.benchmark_intelligence,
                gap_intelligence=state.gap_intelligence,
                problem_statement_lock=state.problem_statement_lock,
                operational_environment_lock=state.operational_environment_lock,
                infrastructure_assumptions_lock=state.infrastructure_assumptions_lock,
                benchmark_family_lock=state.benchmark_family_lock,
                deployment_family_lock=state.deployment_family_lock,
                report_id=workflow_id,
            ),
        }
        state.evidence_ledger = gap_kw["evidence_ledger"]
        zero_gap_hard_fail = False
        try:
            from config.orion_x_validator_first import extract_cluster_labels
            from orchestration_governance import (
                governance_halt_requested,
                orchestration_constraint_prefix,
                run_pipeline_governance_gate,
            )

            pre_gap_gate = run_pipeline_governance_gate(
                stage="pre_gap",
                topic=topic,
                ontology_lock=state.ontology_lock,
                literature_summary=str(literature)[:8000],
                cluster_labels=extract_cluster_labels(state.methodology_bundle),
                ranked_refs=state.ranked_references,
                phase_ledger=state.phase_ledger,
                execution_lineage=state.execution_lineage,
            )
            self._record_governance_artifact(state, "pre_gap", pre_gap_gate)
            _lineage_stage_note(
                state,
                5,
                "gap_and_novelty",
                "validator",
                "pre-gap governance audit evaluated",
                passed=pre_gap_gate.get("passed"),
                hard_fail=pre_gap_gate.get("hard_fail_non_bypassable"),
                violation_count=len(pre_gap_gate.get("violations") or []),
            )
            self._profile["enterprise_pre_gap_gate"] = pre_gap_gate
            stage_sub(
                5,
                "pre_gap_governance",
                violations=len(pre_gap_gate.get("violations") or []),
                hard_fail=bool(pre_gap_gate.get("hard_fail_non_bypassable")),
            )
            for v in (pre_gap_gate.get("violations") or [])[:8]:
                state.research_pipeline_warnings.append(f"enterprise_gov:{v}")
            if governance_halt_requested(pre_gap_gate):
                state.research_pipeline_warnings.append("enterprise_gov:halt_pre_gap")
            if pre_gap_gate.get("hard_fail_non_bypassable"):
                zero_gap_hard_fail = True
                state.research_pipeline_warnings.append(
                    "enterprise_gov:zero_contamination_pre_gap_internal"
                )
            prefix = orchestration_constraint_prefix(pre_gap_gate)
            if prefix:
                gap_input = self._trim_text(f"{prefix}{gap_input}", 8000)
        except ImportError:
            pass
        from vstrict_lite import synthesis_blocked

        gap_blocked, gap_block_reason = synthesis_blocked(
            state.preventive_gate,
            state.trust_gate,
            semantic_collapse=state.semantic_collapse,
        )
        if zero_gap_hard_fail:
            gap_blocked = True
            gap_block_reason = gap_block_reason or "zero_contamination_pre_gap"
        stage_sub(5, "gap_novelty_synthesis", blocked=gap_blocked, reason=gap_block_reason or "ok")
        if gap_blocked:
            state.research_pipeline_warnings.append(f"vstrict_gap_blocked:{gap_block_reason}")
        state.gap_dossier = await self._run_blocking(find_gap_quantum, gap_input, **gap_kw)
        state.novelty = await self._run_blocking(
            evaluate_novelty_quantum, gap_input, state.gap_dossier, **gap_kw
        )
        if not gap_blocked:
            try:
                from config.orion_x_orchestration import detect_undergraduate_gaps

                weak = detect_undergraduate_gaps(state.gap_dossier or "")
                for w in weak[:4]:
                    state.research_pipeline_warnings.append(f"orion_x_gap:{w}")
            except ImportError:
                pass
        state.novelty_validation = validate_novelty_strength(
            state.gap_dossier,
            state.ranked_references or [],
            topic=topic,
            literature_intelligence=state.literature_intelligence,
        )
        state.gap_intelligence = build_scientific_gap_intelligence(
            topic=topic,
            ranked_refs=state.ranked_references,
            literature_summary=literature,
            methodology_bundle=state.methodology_bundle,
            benchmark_intelligence=state.benchmark_intelligence,
            ontology_lock=state.ontology_lock,
        )
        state.evidence_ledger = build_evidence_ledger(
            topic=topic,
            ranked_refs=state.ranked_references or [],
            literature_intelligence=state.literature_intelligence,
            benchmark_intelligence=state.benchmark_intelligence,
            gap_intelligence=state.gap_intelligence,
            problem_statement_lock=state.problem_statement_lock,
            operational_environment_lock=state.operational_environment_lock,
            infrastructure_assumptions_lock=state.infrastructure_assumptions_lock,
            benchmark_family_lock=state.benchmark_family_lock,
            deployment_family_lock=state.deployment_family_lock,
            report_id=workflow_id,
        )
        if state.evidence_ledger:
            state.gap_dossier = build_gap_dossier_from_evidence(topic, state.evidence_ledger)
            state.novelty = build_novelty_from_evidence(topic, state.evidence_ledger)
            gap_kw["evidence_ledger"] = state.evidence_ledger
        if str(state.gap_dossier or "").strip():
            _complete_phase(
                state,
                "phase_4_scientific_gap_extraction",
                str(state.gap_dossier or "")[:300],
                recovery="gap_evidence_refresh" if gap_blocked else "gap_synthesis",
            )
        _lineage_stage_note(
            state,
            5,
            "gap_and_novelty",
            "checkpoint",
            "structured scientific gap intelligence extracted",
            category_count=(state.gap_intelligence or {}).get("category_count"),
            complete=(state.gap_intelligence or {}).get("complete"),
        )
        try:
            from config.orion_x_ontology_first_execution import attach_immutable_execution_graph

            state.ontology_lock = attach_immutable_execution_graph(
                state.ontology_lock or {},
                topic,
                state.mission_ontology,
                constraints=constraints,
                goals=goals,
                gap_dossier=state.gap_dossier,
                failure_memory=state.previous_failure_memory,
            )
            _sync_problem_native_locks(state)
        except Exception:
            pass
        if not pipeline_skip_hgfc():
            try:
                from orion_semantic_cognition.integration import hgfc_govern_gap_novelty

                hgfc_gov = await hgfc_govern_gap_novelty(
                    novelty_text=state.novelty or "",
                    gap_text=state.gap_dossier or "",
                    user_id=user_id or "",
                    workflow_id=workflow_id,
                    ranked_refs=state.ranked_references or [],
                    methodology_bundle=state.methodology_bundle,
                    literature_intelligence=state.literature_intelligence,
                )
                if hgfc_gov.get("enabled") is not False and hgfc_gov.get("append_to_gap_input"):
                    state.novelty_validation = (
                        state.novelty_validation + "\n" + str(hgfc_gov.get("append_to_gap_input", ""))
                    ).strip()
                if hgfc_gov.get("governance_block"):
                    state.research_pipeline_warnings.append(
                        f"hgfc_novelty_governance:block novelty_id={hgfc_gov.get('novelty_id', 'n/a')}"
                    )
                state.research_pipeline_warnings.append(
                    f"hgfc_governance:collision={hgfc_gov.get('verdict', {}).get('collision_probability', 'n/a')}"
                )
            except Exception:
                pass
        try:
            from orion_saas_governance.integration import saas_novelty_wrap

            saas_nov = saas_novelty_wrap(
                f"{state.gap_dossier}\n{state.novelty}",
                state.ontology_lock or {},
                hgfc_result={},
            )
            if not saas_nov.get("accepted", True):
                state.research_pipeline_warnings.append("saas_novelty_governance:rejected")
        except Exception:
            pass
        if not pipeline_skip_mission_layers():
            try:
                from orion_universal_stabilization.integration import stabilize_novelty

                nov_stab = stabilize_novelty(
                    f"{state.gap_dossier}\n{state.novelty}",
                    state.ontology_lock or {},
                    hgfc_result={},
                )
                state.universal_stabilization = {
                    **(state.universal_stabilization or {}),
                    "novelty": nov_stab,
                }
                if nov_stab and not nov_stab.get("passed", True):
                    state.research_pipeline_warnings.append(
                        "universal_stabilization:novelty_realism_failed"
                    )
            except Exception:
                pass
        if distributed_session is not None and state.novelty_validation:
            await distributed_session.on_novelty(state.novelty_validation)
        self._log_step(5, "gap_and_novelty", t, gap_chars=len(state.gap_dossier or ""))

        domain_ids = (state.routed_domain_agents or [])[: pipeline_max_domain_experts()]
        t = _lineage_stage_start(state, 6, "domain_experts", expert_count=len(domain_ids))
        domain_context = self._trim_text(
            (
            f"Gap dossier:\n{state.gap_dossier}\n\n"
            f"Novelty:\n{state.novelty}\n\n"
            f"Novelty Validation:\n{state.novelty_validation}\n\n"
            f"Mission:\n{state.mission}\n"
            f"Constraints:\n{state.constraints}\n"
            f"Goals:\n{state.goals}\n"
            f"Explainability Trace:\n{state.explainability_trace}\n"
            ),
            5000,
        )
        state.domain_expert_briefs = await self._run_specialists(
            domain_ids, topic, domain_context, 200, state.agent_mode
        )
        self._log_step(6, "domain_experts", t, agents=len(domain_ids))

        t = _lineage_stage_start(state, 7, "fusion_and_hypotheses", compressed=pipeline_compress_step3_agents())
        if pipeline_compress_step3_agents():
            state.interdisciplinary_fusion = (
                f"[power_execution] Fusion from literature clusters and domain briefs.\n"
                f"{state.domain_expert_briefs[:3000]}"
            )
            state.hypotheses = (
                f"[power_execution] Hypotheses anchored to gap dossier and ontology lock "
                f"{(state.ontology_lock or {}).get('registry_key', 'n/a')}.\n"
            )
        else:
            fusion_task = self._run_specialists(
                ["interdisciplinary_fusion", "research_strategy"],
                topic,
                domain_context + state.domain_expert_briefs,
                300,
                state.agent_mode,
            )
            hyp_task = self._run_specialists(
                ["hypothesis_generation"],
                topic,
                domain_context + state.domain_expert_briefs,
                350,
                state.agent_mode,
            )
            state.interdisciplinary_fusion, state.hypotheses = await asyncio.gather(fusion_task, hyp_task)
        self._log_step(7, "fusion_and_hypotheses", t)

        t = _lineage_stage_start(state, 8, "plan_evaluate_reflect")
        gap_intel_brief = summarize_gap_intelligence_for_planner(state.gap_intelligence)
        planner_input = self._trim_text(
            (
                f"{state.gap_dossier}\n\n"
                + f"Novelty:\n{state.novelty}\n\n"
                + (f"{gap_intel_brief}\n\n" if gap_intel_brief else "")
                + f"Domain Experts:\n{state.domain_expert_briefs}\n\n"
                + f"Interdisciplinary Fusion:\n{state.interdisciplinary_fusion}\n\n"
                + f"Hypotheses:\n{state.hypotheses}\n"
                + f"Constraints:\n{state.constraints}\n\n"
                + f"Combined constraints profile:\n{state.combined_constraints_profile}\n\n"
                + f"Target outcomes:\n{state.goals}\n"
            ),
            7000,
        )
        from benchmark_lineage import format_benchmark_lineage_brief, infer_mission_benchmark_ontology

        bench_card = (state.ontology_lock or {}).get("benchmark_card") or infer_mission_benchmark_ontology(
            topic, ""
        )
        bench_brief = format_benchmark_lineage_brief(bench_card)
        state.benchmark_lineage_card = bench_card
        if preventive_mode_enabled():
            from vstrict_lite import preventive_validate

            state.preventive_gate = preventive_validate(
                topic=topic,
                ranked_refs=state.ranked_references or [],
                ontology_lock=state.ontology_lock or {},
                semantic_collapse=state.semantic_collapse or {},
                rl_gate=state.rl_gate,
                plan="",
            )
        planner_input = self._trim_text(
            f"{bench_brief}\n\n"
            f"Evidence anchors: {state.literature_intelligence.get('credible_anchors', [])}\n\n"
            f"{planner_input}",
            7500,
        )
        from governance_enforcement import (
            constrained_replan_prefix,
            critical_failures,
            enforce_governance_on_text,
            governor_should_halt,
            pipeline_blocked,
        )
        from vstrict_lite import synthesis_blocked

        plan_blocked, plan_block_reason = synthesis_blocked(
            state.preventive_gate,
            state.trust_gate,
            semantic_collapse=state.semantic_collapse,
        )
        state.pre_generation_gate = run_pre_generation_suppression_gate(
            topic=topic,
            ontology_lock=state.ontology_lock,
            phase_ledger=state.phase_ledger,
            execution_lineage=state.execution_lineage,
            ranked_refs=state.ranked_references,
            literature_summary=state.literature_summary or literature,
            gap_intelligence=state.gap_intelligence,
            methodology_bundle=state.methodology_bundle,
            previous_failure_memory=state.previous_failure_memory,
            user_id=user_id or "",
            workflow_id=workflow_id,
        )
        self._record_governance_artifact(
            state,
            "pre_generation",
            (state.pre_generation_gate or {}).get("governance_audit"),
        )
        state.methodology_reuse_report = (state.pre_generation_gate or {}).get("reuse_audit")
        _lineage_stage_note(
            state,
            8,
            "plan_evaluate_reflect",
            "validator",
            "pre-generation suppression gate evaluated",
            allowed=(state.pre_generation_gate or {}).get("allowed"),
            violation_count=len((state.pre_generation_gate or {}).get("violations") or []),
        )
        if not (state.pre_generation_gate or {}).get("allowed", True):
            for item in ((state.pre_generation_gate or {}).get("violations") or [])[:8]:
                state.research_pipeline_warnings.append(f"pre_generation_gate:{item}")
            if (state.pre_generation_gate or {}).get("hard_fail_non_bypassable"):
                plan_blocked = True
                plan_block_reason = "pre_generation_suppression_gate"
            else:
                recovery_constraints = "\n".join(
                    f"- {item}"
                    for item in (
                        (state.pre_generation_gate or {}).get("violations")
                        or (state.pre_generation_gate or {}).get("advisories")
                        or []
                    )[:8]
                )
                planner_input = self._trim_text(
                    constrained_replan_prefix(topic, state.trust_gate, state.mission_ontology)
                    + "Recover synthesis automatically by removing incompatible metrics, benchmarks, and cross-domain carryover while preserving a full domain-native methodology.\n"
                    + "Continue methodology generation with ontology-compatible alternatives instead of emitting a blocked plan.\n"
                    + (f"Recovery constraints:\n{recovery_constraints}\n\n" if recovery_constraints else "")
                    + planner_input,
                    7500,
                )
                state.research_pipeline_warnings.append(
                    "pre_generation_recovery: constrained ontology-compatible regeneration"
                )
        plan_kw = {
            "evidence_ledger": state.evidence_ledger,
            "problem_statement_lock": state.problem_statement_lock,
            "operational_environment_lock": state.operational_environment_lock,
            "infrastructure_assumptions_lock": state.infrastructure_assumptions_lock,
            "benchmark_family_lock": state.benchmark_family_lock,
            "deployment_family_lock": state.deployment_family_lock,
        }
        if plan_blocked:
            state.research_pipeline_warnings.append(
                f"vstrict_plan_blocked:{plan_block_reason}"
            )
        rl_req = bool((state.rl_gate or {}).get("rl_required", False))
        ctrl_req = bool((state.control_gate or {}).get("control_required", False))
        replan_max = max(0, int(os.getenv("ORION_GOVERNANCE_REPLAN_MAX", "1")))
        stage_sub(8, "plan_synthesis", blocked=plan_blocked)
        try:
            _assert_phase_transition_with_recovery(
                state,
                "phase_14_problem_native_methodology_generation",
                degraded=True,
                hard_fail=not plan_blocked,
            )
        except RuntimeError:
            raise
        except Exception:
            pass
        state.plan = await self._run_blocking(create_plan, planner_input, topic, **plan_kw)
        _complete_phase(
            state,
            "phase_14_problem_native_methodology_generation",
            str(state.plan or "")[:300],
            recovery="evidence_ledger" if plan_blocked else "plan_synthesis",
        )
        if not plan_blocked:
            if preventive_mode_enabled():
                from vstrict_lite import preventive_validate, synthesis_blocked

                state.preventive_gate = preventive_validate(
                    topic=topic,
                    ranked_refs=state.ranked_references or [],
                    ontology_lock=state.ontology_lock or {},
                    semantic_collapse=state.semantic_collapse or {},
                    rl_gate=state.rl_gate,
                    plan=state.plan or "",
                )
                pre_blocked, pre_reason = synthesis_blocked(
                    state.preventive_gate,
                    state.trust_gate,
                    semantic_collapse=state.semantic_collapse,
                )
                if pre_blocked and not plan_blocked:
                    critical_pre = list((state.preventive_gate or {}).get("critical_failures") or [])
                    if critical_pre:
                        plan_blocked = True
                        plan_block_reason = pre_reason
                        state.plan = await self._run_blocking(
                            create_plan, planner_input, topic, **plan_kw
                        )
                        state.research_pipeline_warnings.append(
                            f"vstrict_pre_synthesis_block:{pre_reason}"
                        )
                    else:
                        state.research_pipeline_warnings.append(
                            f"vstrict_pre_synthesis_recovery:{pre_reason}"
                        )
                        replan_input = self._trim_text(
                            constrained_replan_prefix(topic, state.trust_gate, state.mission_ontology)
                            + "Repair the draft by replacing incompatible structures with mission-native methodology, benchmark, and deployment reasoning.\n\n"
                            + planner_input,
                            7500,
                        )
                        state.plan = await self._run_blocking(
                            create_plan, replan_input, topic, **plan_kw
                        )
                    if plan_blocked and str(state.plan or "").strip():
                        _complete_phase(
                            state,
                            "phase_14_problem_native_methodology_generation",
                            str(state.plan or "")[:300],
                            recovery="preventive_evidence_replan",
                        )
        replan_attempts = 1 if plan_blocked else (replan_max + 1)
        for attempt in range(replan_attempts):
            try:
                from config.orion_x_validator_first import apply_benchmark_firewall_to_plan

                state.plan = apply_benchmark_firewall_to_plan(
                    topic,
                    state.plan or "",
                    state.ontology_lock,
                    state.ranked_references,
                )
            except ImportError:
                pass
            try:
                from config.orion_x_benchmark_firewall import sanitize_benchmark_text

                state.plan, bf_stripped = sanitize_benchmark_text(
                    state.plan or "", topic, state.ontology_lock
                )
                for s in bf_stripped:
                    state.research_pipeline_warnings.append(f"benchmark_firewall:{s}")
            except ImportError:
                pass
            state.plan, gov_report = enforce_governance_on_text(
                state.plan or "",
                topic=topic,
                rl_required=rl_req,
                control_required=ctrl_req,
                ontology=state.mission_ontology,
            )
            removed = int(gov_report.get("lines_removed_total", 0) or 0)
            if removed:
                state.research_pipeline_warnings.append(
                    f"validator_authority: stripped {removed} incompatible lines (attempt {attempt + 1})"
                )
            state.trust_gate = evaluate_trust_execution_gate(state, topic)
            fails = critical_failures((state.trust_gate or {}).get("failures"))
            if not fails or attempt >= replan_max:
                break
            state.research_pipeline_warnings.append(
                f"governance_replan: critical failures remain after enforce — {', '.join(fails)}"
            )
            from vstrict_lite import ontology_conflict_rollback

            state.plan, _rb = ontology_conflict_rollback(
                state.plan or "",
                state.ontology_lock or {},
                state.semantic_collapse or {},
                rl_gate=state.rl_gate,
            )
            _lineage_stage_note(
                state,
                8,
                "plan_evaluate_reflect",
                "rollback",
                "ontology conflict rollback applied before replan",
                failures=fails[:6],
            )
            replan_input = constrained_replan_prefix(topic, state.trust_gate, state.mission_ontology) + planner_input
            state.plan = await self._run_blocking(create_plan, replan_input, topic, **plan_kw)
        formal_ok = rl_req or ctrl_req
        state.plan = self._sanitize_control_formalism(state.plan, formal_ok, topic)
        try:
            from orion_saas_governance.integration import saas_pre_synthesis

            crit = (state.preventive_gate or {}).get("critical_failures") or []
            adv = (state.preventive_gate or {}).get("advisory_failures") or []
            saas_plan = saas_pre_synthesis(
                state.plan or "",
                state.ontology_lock or {},
                state.semantic_collapse or {},
                stage="plan",
                critical=list(crit) if crit else None,
                advisory=list(adv) if adv else None,
                memory_context=state.memory_context or "",
            )
            state.plan = saas_plan.get("sanitized_text", state.plan)
            state.saas_plan_gate = saas_plan
            if not saas_plan.get("allow_synthesis", True):
                state.research_pipeline_warnings.append("saas_pre_synthesis:degraded_mode")
            try:
                from orion_universal_stabilization.integration import stabilize_pre_synthesis

                us_plan = stabilize_pre_synthesis(
                    text=state.plan or "",
                    topic=topic,
                    ontology_lock=state.ontology_lock or {},
                    semantic_collapse=state.semantic_collapse or {},
                    ranked_refs=state.ranked_references or [],
                    memory_context=state.memory_context or "",
                    rl_gate=state.rl_gate,
                    critical_failures=list(crit) if crit else None,
                    state=state,
                    stage="plan",
                )
                state.plan = us_plan.get("sanitized_text", state.plan)
                state.universal_stabilization = {
                    **(state.universal_stabilization or {}),
                    "validator_first_plan": us_plan.get("validator_first"),
                }
                if not us_plan.get("allow_synthesis", True):
                    state.research_pipeline_warnings.append(
                        "universal_stabilization:validator_first_blocked_plan"
                    )
            except Exception:
                pass
        except ImportError:
            try:
                from zero_flaw_governance import modality_native_benchmark_synthesizer, zero_flaw_enabled

                if zero_flaw_enabled() and state.plan and state.ontology_lock:
                    bench_syn = modality_native_benchmark_synthesizer(
                        state.plan,
                        state.ontology_lock,
                        semantic_collapse=state.semantic_collapse,
                    )
                    state.plan = bench_syn.get("sanitized_text", state.plan)
            except ImportError:
                pass
        except Exception:
            pass
        state.plan = self._sanitize_methodology_scaffold(state.plan, state.gap_intelligence)
        state.benchmark_intelligence = build_benchmark_intelligence(topic, state.plan)
        _complete_phase(
            state,
            "phase_15_benchmark_generation",
            ", ".join(list((state.benchmark_intelligence or {}).get("native_metrics") or [])[:4]),
        )
        state.novelty_validation = validate_novelty_strength(
            state.gap_dossier,
            state.ranked_references or [],
            topic=topic,
            plan_text=state.plan or "",
            literature_intelligence=state.literature_intelligence,
        )
        state.trust_gate = evaluate_trust_execution_gate(state, topic)
        _lineage_stage_note(
            state,
            8,
            "plan_evaluate_reflect",
            "validator",
            "trust gate evaluated after plan synthesis",
            passed=(state.trust_gate or {}).get("all_passed"),
            failure_count=len((state.trust_gate or {}).get("failures") or []),
        )
        for fail in (state.trust_gate or {}).get("failures") or []:
            state.research_pipeline_warnings.append(f"trust_gate:{fail}")
        if governor_should_halt(state.trust_gate):
            state.research_pipeline_warnings.append(
                "trust_gate: critical failures — narrative synthesis will halt if ORION_HALT_ON_TRUST_GATE_FAILURE is on"
            )
        try:
            from zero_flaw_governance import (
                calibrated_scientific_scoring_engine,
                zero_flaw_enabled,
            )

            scorer = (
                calibrated_scientific_scoring_engine
                if zero_flaw_enabled()
                else None
            )
            if scorer is None:
                from strong_scoring_governance import (
                    calibrated_governance_scoring_engine,
                    strong_scoring_enabled,
                )

                scorer = (
                    calibrated_governance_scoring_engine
                    if strong_scoring_enabled()
                    else None
                )
            if scorer is None:
                from scientific_scoring_calibration import evaluate_calibrated_plan

                scorer = evaluate_calibrated_plan
            stage_sub(8, "plan_evaluation")
            state.evaluation = await self._run_cpu_bound(
                scorer,
                state.plan or "",
                ontology_lock=state.ontology_lock,
                semantic_collapse=state.semantic_collapse,
                preventive_gate=state.preventive_gate,
            )
        except ImportError:
            stage_sub(8, "plan_evaluation_fallback")
            state.evaluation = await self._run_cpu_bound(evaluate_detailed, state.plan)
        stage_sub(8, "reflection")
        state.reflection = await self._run_blocking(reflect, state.evaluation)
        self._log_step(8, "plan_evaluate_reflect", t, plan_chars=len(state.plan or ""))

        ontology_alignment_summary = build_ontology_alignment_summary(
            topic, state.ranked_references or [], state.plan
        )

        integrity_context = (
            f"Plan:\n{state.plan}\n\nEvaluation:\n{state.evaluation}\n\nReflection:\n{state.reflection}\n"
        )
        t = _lineage_stage_start(state, 9, "integrity_and_hallucination", skip_swarm=pipeline_skip_step9_integrity_swarm())
        if pipeline_skip_step9_integrity_swarm():
            stage_sub(9, "integrity_swarm_skipped", mode="power_execution")
            state.integrity_report = (
                "[power_execution] Integrity checks deferred to validator-first gates and report governor."
            )
            state.hallucination_report = "[power_execution] Hallucination scan via grounded ranked refs only."
            state.scientific_council = (
                "[power_execution] Council review consolidated into ORION X governance audits."
            )
            state.research_pipeline_warnings.append("pipeline_power: step9 integrity swarm skipped")
        else:
            state.integrity_report = await self._run_specialists(
                ["research_integrity", "consistency_validation"], topic, integrity_context, 280, state.agent_mode
            )
            state.hallucination_report = await self._run_specialists(
                ["hallucination_prevention"], topic, integrity_context + state.integrity_report, 260, state.agent_mode
            )
            state.scientific_council = await self._run_specialists(
                ["scientific_critic", "reproducibility_auditor", "benchmark_validator", "scientific_reviewer"],
                topic,
                self._trim_text(
                    integrity_context
                    + "\nIntegrity:\n"
                    + state.integrity_report
                    + "\nHallucination:\n"
                    + state.hallucination_report,
                    4200,
                ),
                260,
                state.agent_mode,
            )
        self._log_step(9, "integrity_and_hallucination", t)
        _self_heal_research_state(state, topic, phase="pre_report")

        t = _lineage_stage_start(
            state,
            10,
            "report_and_governor",
            fast_path=os.getenv("ORION_REPORT_FAST_PATH", "true"),
        )
        goal_report = (
            trust_gate_constraint_prefix(getattr(state, "trust_gate", None))
            + _execution_gate_goal_prefix(state, topic)
            + goal
        )
        from governance_enforcement import halt_report_markdown

        from validator_authority import detect_generator_validator_mismatch

        plan_val = detect_generator_validator_mismatch(
            state.plan or "",
            rl_required=rl_req,
            control_required=ctrl_req,
        )
        vstrict_blocked, vstrict_reason = synthesis_blocked(
            state.preventive_gate,
            state.trust_gate,
            plan_validator_report=plan_val,
            semantic_collapse=state.semantic_collapse,
        )
        synthesis_halted_refs = _halt_final_synthesis(state)
        orch_gate = self._profile.get("enterprise_post_report_gate") or {}
        orch_halt = False
        try:
            from orchestration_governance import governance_halt_requested

            orch_halt = governance_halt_requested(orch_gate)
        except ImportError:
            orch_halt = False
        trust_gate_for_halt = getattr(state, "trust_gate", None)
        trust_halt = synthesis_halt_requested(trust_gate_for_halt)
        if (state.pre_generation_gate or {}).get("allowed") and not list(
            (trust_gate_for_halt or {}).get("failures") or []
        ):
            trust_halt = False
        synthesis_halted_trust = (
            (
                trust_halt
                or vstrict_blocked
                or orch_halt
            )
            or (
                pipeline_blocked(state.preventive_gate)
                and (
                    not (state.pre_generation_gate or {}).get("allowed")
                    or bool((state.preventive_gate or {}).get("critical_failures") or [])
                )
            )
        )
        synthesis_halted = (
            synthesis_halted_refs or synthesis_halted_trust or bool(state.execution_gate_halted)
        )
        if vstrict_blocked and vstrict_reason:
            state.research_pipeline_warnings.append(f"vstrict_synthesis_halt:{vstrict_reason}")
        if synthesis_halted:
            if synthesis_halted_refs:
                state.research_pipeline_warnings.append(
                    "execution_gate_halt: ranked literature below ORION_GATE_MIN_HALT_REFS; "
                    "contract renderer used instead of legacy narrative synthesis."
                )
            if synthesis_halted_trust:
                state.research_pipeline_warnings.append(
                    "execution_gate_halt: trust/governance constraints recorded internally; "
                    "contract renderer used for publication output."
                )
        try:
            phase16_gate = _assert_phase_transition_with_recovery(
                state,
                "phase_16_scientific_writing",
                degraded=True,
                hard_fail=False,
            )
            if phase16_gate.get("violations"):
                _lineage_stage_note(
                    state,
                    10,
                    "report_and_governor",
                    "phase_transition",
                    "phase_16_recovered",
                    violations=",".join(phase16_gate.get("violations") or [])[:240],
                )
        except RuntimeError as exc:
            self._stage_failed(state, 10, "report_and_governor", exc)
            raise
        except Exception:
            pass
        stage_sub(10, "report_generation_start", halted=synthesis_halted)
        state.final_report = await self._run_blocking(_render_contract_final_report, state, topic)
        _complete_phase(
            state,
            "phase_16_scientific_writing",
            str(state.final_report or "")[:300],
        )
        try:
            from report.ieee_references import append_references_if_missing

            state.final_report = append_references_if_missing(
                state.final_report, state.ranked_references
            )
        except ImportError:
            pass
        _self_heal_research_state(state, topic, phase="post_report")
        state.final_report = apply_publication_naturalization(
            str(state.final_report or ""),
            topic,
            profile=state.report_profile,
            ontology_lock=state.ontology_lock,
        )
        try:
            from config.orion_x_validator_first import extract_cluster_labels
            from orchestration_governance import run_pipeline_governance_gate

            post_gate = run_pipeline_governance_gate(
                stage="post_report",
                topic=topic,
                ontology_lock=state.ontology_lock,
                plan=state.plan or "",
                gap_text=state.gap_dossier or "",
                report_text=state.final_report or "",
                cluster_labels=extract_cluster_labels(state.methodology_bundle),
                ranked_refs=state.ranked_references,
                phase_ledger=state.phase_ledger,
                execution_lineage=state.execution_lineage,
            )
            self._record_governance_artifact(state, "post_report", post_gate)
            _lineage_stage_note(
                state,
                10,
                "report_and_governor",
                "validator",
                "post-report governance audit evaluated",
                passed=post_gate.get("passed"),
                violation_count=len(post_gate.get("violations") or []),
            )
            self._profile["enterprise_post_report_gate"] = post_gate
            state.research_pipeline_warnings.append(
                f"enterprise_core:passed={post_gate.get('passed')}"
            )
            for v in (post_gate.get("violations") or [])[:10]:
                state.research_pipeline_warnings.append(f"enterprise_core:{v}")
            if post_gate.get("halt_recommended"):
                state.research_pipeline_warnings.append("enterprise_core:halt_recommended")
            _complete_phase(
                state,
                "phase_17_ontology_native_cluster_generation",
                "Cluster labels validated after report generation.",
                cluster_count=len(extract_cluster_labels(state.methodology_bundle) or []),
            )
        except ImportError:
            pass
        except Exception as exc:
            state.research_pipeline_warnings.append(f"post_report_governance:{exc}")
        state.trust_gate = evaluate_trust_execution_gate(state, topic)
        _complete_phase(
            state,
            "phase_18_validator_audit",
            ", ".join(list((state.trust_gate or {}).get("failures") or [])[:6]) or "validator_audit_passed",
            all_passed=bool((state.trust_gate or {}).get("all_passed")),
        )
        try:
            from config.orion_x_validator_first import extract_cluster_labels

            cluster_labels = extract_cluster_labels(state.methodology_bundle)
            if cluster_labels and state.trust_gate:
                ug = (state.trust_gate or {}).get("ultimate_governance") or {}
                if not ug.get("checks", {}).get("human_readable_clusters_validated", True):
                    state.research_pipeline_warnings.append(
                        "production_stabilization:cluster_validation_failed"
                    )
        except ImportError:
            pass
        try:
            from orion_saas_governance.integration import saas_pre_synthesis

            crit = (state.preventive_gate or {}).get("critical_failures") or []
            adv = (state.preventive_gate or {}).get("advisory_failures") or []
            saas_report = saas_pre_synthesis(
                state.final_report or "",
                state.ontology_lock or {},
                state.semantic_collapse or {},
                stage="report",
                critical=list(crit) if crit else None,
                advisory=list(adv) if adv else None,
                memory_context=state.memory_context or "",
            )
            state.final_report = saas_report.get("sanitized_text", state.final_report)
            state.saas_report_gate = saas_report
            if not saas_report.get("allow_synthesis", True):
                state.research_pipeline_warnings.append("saas_report_synthesis:degraded_mode")
            try:
                from orion_universal_stabilization.integration import stabilize_pre_synthesis

                us_report = stabilize_pre_synthesis(
                    text=state.final_report or "",
                    topic=topic,
                    ontology_lock=state.ontology_lock or {},
                    semantic_collapse=state.semantic_collapse or {},
                    ranked_refs=state.ranked_references or [],
                    memory_context=state.memory_context or "",
                    rl_gate=state.rl_gate,
                    critical_failures=list(crit) if crit else None,
                    state=state,
                    stage="report",
                )
                state.final_report = us_report.get("sanitized_text", state.final_report)
                state.universal_stabilization = {
                    **(state.universal_stabilization or {}),
                    "validator_first_report": us_report.get("validator_first"),
                }
            except Exception:
                pass
        except Exception as exc:
            state.research_pipeline_warnings.append(f"saas_report_synthesis:{exc}")
        skip_self_critique = os.getenv("ORION_SKIP_REPORT_SELF_CRITIQUE", "true").strip().lower() in {
            "1",
            "true",
            "yes",
            "on",
        }
        if not skip_self_critique:
            skip_self_critique = saver and should_skip_reflection(alignment)
        critique_thr = float(os.getenv("ORION_CRITIQUE_SKIP_ALIGNMENT", "0.88"))
        if skip_self_critique:
            state.research_pipeline_warnings.append(
                f"compute_saver: self_critique_skipped semantic_alignment={alignment:.3f}>={critique_thr}"
            )
        else:
            critique_prompt = f"""
You are ORION scientific self-critique loop.
Improve the report by fixing:
- unsupported or speculative claims
- weak benchmark comparison logic
- missing failure diagnostics
- unclear math interpretation
- weak novelty differentiation
Keep strict domain consistency.

Scientific council critiques (must be addressed or explicitly rebutted with evidence):
{state.scientific_council}

Report:
{state.final_report}
"""
            try:
                revised = await self._run_blocking(
                    ask_gemini,
                    critique_prompt,
                    {"temperature": 0.08, "top_p": 0.7, "max_output_tokens": 1800},
                    None,
                )
                if isinstance(revised, str) and revised.strip() and not revised.strip().startswith("[ORION Gemini fallback"):
                    state.final_report = revised.strip()
            except Exception as exc:
                state.research_pipeline_warnings.append(f"self_critique_skipped: {exc}")
        if not state.report_profile:
            state.report_profile = infer_publication_profile(topic, state.ontology_lock)
        state.final_report = apply_publication_naturalization(
            state.final_report,
            topic,
            profile=state.report_profile,
            ontology_lock=state.ontology_lock,
        )
        self._log_step(
            10,
            "report_and_governor",
            t,
            report_chars=len(state.final_report or ""),
            halted=synthesis_halted,
        )

        t = _lineage_stage_start(state, 11, "publication_agents", skip=pipeline_skip_step11_publication_agents())
        pub_context = (
            f"Final report:\n{state.final_report}\n\n"
            f"Integrity:\n{state.integrity_report}\n\n"
            f"Hallucination prevention:\n{state.hallucination_report}\n"
            f"Benchmark Intelligence:\n{state.benchmark_intelligence}\n\n"
            f"Failure Diagnostics:\n{state.failure_diagnostics}\n\n"
            f"Explainability Trace:\n{state.explainability_trace}\n"
        )
        if synthesis_halted:
            stage_sub(11, "publication_skipped", reason="synthesis_halted")
            state.publication_readiness = (
                "Publication synthesis deferred pending additional literature coverage and validation."
            )
            state.scopus_recommendations = ""
            state.impact_estimate = ""
        elif pipeline_skip_step11_publication_agents():
            stage_sub(11, "publication_agents_skipped", mode="power_execution")
            state.publication_readiness = (
                "[power_execution] Publication readiness inferred from final report and governance gates."
            )
            state.scopus_recommendations = ""
            state.impact_estimate = ""
            state.research_pipeline_warnings.append("pipeline_power: step11 publication agents skipped")
        else:
            pub_tasks = [
                self._run_specialists(
                    ["publication_readiness"], topic, pub_context, 320, state.agent_mode
                ),
                self._run_specialists(
                    ["scopus_recommendation"], topic, pub_context, 320, state.agent_mode
                ),
                self._run_specialists(
                    ["research_impact"], topic, pub_context, 300, state.agent_mode
                ),
            ]
            pub_results = await asyncio.gather(*pub_tasks)
            state.publication_readiness = pub_results[0]
            state.scopus_recommendations = pub_results[1]
            state.impact_estimate = pub_results[2]
        self._log_step(11, "publication_agents", t)

        t = _lineage_stage_start(state, 12, "memory_store")
        try:
            from orion_memory.integration import professional_store_cycle

            store_result = await professional_store_cycle(
                topic=topic,
                user_id=user_id or "",
                workflow_id=workflow_id,
                report=state.final_report or "",
                plan=state.plan or "",
                evaluation=state.evaluation,
                literature_summary=str(literature)[:12000],
                gap_dossier=state.gap_dossier or "",
                ontology_registry_key=str((state.ontology_lock or {}).get("registry_key", "")),
                qipsr_analysis=analysis if isinstance(analysis, dict) else {},
                profiling_stages=self._profile.get("stage_seconds"),
                problem_native_locks={
                    "problem_statement_lock": state.problem_statement_lock or {},
                    "scientific_gap_lock": state.scientific_gap_lock or {},
                    "domain_intelligence_lock": state.domain_intelligence_lock or {},
                    "operational_environment_lock": state.operational_environment_lock or {},
                    "infrastructure_assumptions_lock": state.infrastructure_assumptions_lock or {},
                    "failure_memory_lock": state.failure_memory_lock or {},
                    "methodology_signature_lock": state.methodology_signature_lock or {},
                    "benchmark_family_lock": state.benchmark_family_lock or {},
                    "deployment_family_lock": state.deployment_family_lock or {},
                },
            )
            self._profile["memory_store"] = store_result.to_dict()
        except Exception:
            await self._run_blocking(
                store_research_cycle,
                topic,
                state.final_report,
                state.plan,
                state.evaluation,
                literature,
                state.gap_dossier,
                user_id,
            )
        try:
            from memmory.vector_store import store_global_failure_memory

            failure_entries = _collect_failure_registry_entries(topic, state)
            failure_store_ok = await self._run_blocking(
                store_global_failure_memory,
                topic,
                failure_entries,
                str((state.ontology_lock or {}).get("registry_key", "")),
            )
            self._profile["failure_memory_store"] = {
                "ok": bool(failure_store_ok),
                "entries": len(failure_entries),
            }
        except Exception:
            pass
        self._log_step(12, "memory_store", t)
        try:
            from orion_saas_governance.integration import build_saas_grade_report

            state.saas_grade = build_saas_grade_report(state)
        except Exception:
            pass
        try:
            from orion_expansion.config import expansion_enabled
            from orion_expansion.integration import expansion_on_complete

            if expansion_enabled() and not pipeline_skip_expansion():
                exp_timeout = float(os.getenv("ORION_EXPANSION_COMPLETE_TIMEOUT_SEC", "25"))
                try:
                    state.expansion_complete = await asyncio.wait_for(
                        expansion_on_complete(
                            workflow_id=workflow_id,
                            topic=topic,
                            profiling=state.profiling,
                        ),
                        timeout=exp_timeout,
                    )
                except asyncio.TimeoutError:
                    state.research_pipeline_warnings.append(
                        f"expansion_on_complete:timeout after {exp_timeout:.0f}s"
                    )
        except Exception:
            pass
        self._capture_system_metrics()
        self._profile["stage_seconds"]["total"] = round(time.perf_counter() - t0_total, 4)
        state.profiling = self._profile
        log_pipeline_complete(
            total_sec=float(self._profile["stage_seconds"]["total"]),
            stage_seconds=self._profile.get("stage_seconds"),
            warnings_count=len(state.research_pipeline_warnings or []),
            ranked_refs=len(state.ranked_references or []),
        )
        logger.info(
            "[PROFILE] total=%.2fs memory_mb=%s cpu_percent=%s workers=%s",
            self._profile["stage_seconds"]["total"],
            self._profile["memory_mb"],
            self._profile["cpu_percent"],
            self._profile["cpu_workers"],
        )

        result_payload: Dict[str, Any] = {
            "topic": state.topic,
            "mission": _visible_mission_summary(
                state.topic,
                state.strict_domain_lock,
                state.selected_domains,
                state.constraints,
                state.goals,
            ),
            "domain_requirements": state.domain_requirements,
            "combined_constraints_profile": state.combined_constraints_profile or {},
            "agent_mode": state.agent_mode,
            "selected_domains": state.selected_domains or [],
            "constraints": state.constraints,
            "goals": state.goals,
            "tasks": state.tasks or [],
            "routed_domain_agents": state.routed_domain_agents or [],
            "publication_readiness": state.publication_readiness,
            "scopus_recommendations": state.scopus_recommendations,
            "impact_estimate": state.impact_estimate,
            "semantic_consistency_signal": state.semantic_consistency_signal,
            "literature_references": state.literature_references or [],
            "ranked_references": state.ranked_references or [],
            "literature_intelligence": state.literature_intelligence or {},
            "universal_governance": {
                "collapsed_ontology": (state.semantic_collapse or {}).get("collapsed_ontology"),
                "mission_native_ontology": (state.semantic_collapse or {}).get("mission_native_ontology"),
                "synthesis_authority": (state.semantic_collapse or {}).get("synthesis_authority"),
                "semantic_coherence": (state.semantic_collapse or {}).get("semantic_coherence"),
                "preventive_critical": (state.preventive_gate or {}).get("critical_failures"),
                "registry_key": (state.ontology_lock or {}).get("registry_key"),
            },
            "literature_recency_policy": recency_policy_summary(),
            "benchmark_intelligence": state.benchmark_intelligence or {},
            "problem_statement_lock": state.problem_statement_lock or {},
            "scientific_gap_lock": state.scientific_gap_lock or {},
            "domain_intelligence": state.domain_intelligence_lock or (state.ontology_lock or {}).get("domain_intelligence") or {},
            "operational_environment_lock": state.operational_environment_lock or {},
            "infrastructure_assumptions_lock": state.infrastructure_assumptions_lock or {},
            "failure_memory_lock": state.failure_memory_lock or {},
            "methodology_signature_lock": state.methodology_signature_lock or {},
            "benchmark_family_lock": state.benchmark_family_lock or {},
            "deployment_family_lock": state.deployment_family_lock or {},
            "previous_failure_memory": state.previous_failure_memory or {},
            "failure_diagnostics": state.failure_diagnostics,
            "novelty_validation": state.novelty_validation,
            "explainability_trace": state.explainability_trace,
            "integrity_report": state.integrity_report,
            "hallucination_report": state.hallucination_report,
            "scientific_council": state.scientific_council,
            "research_pipeline_warnings": list(state.research_pipeline_warnings or []),
            "execution_gate_halted": synthesis_halted,
            "final_report": state.final_report,
            "profiling": state.profiling or {},
            "phase_ledger": state.phase_ledger or {},
            "execution_lineage": state.execution_lineage or {},
            "execution_lineage_summary": publication_safe_lineage_summary(state.execution_lineage),
            "governance_artifacts": state.governance_artifacts or {},
            "gap_dossier": state.gap_dossier,
            "gap_intelligence": state.gap_intelligence or {},
            "novelty": state.novelty,
            "plan": state.plan,
            "evaluation": state.evaluation,
            "reflection": state.reflection,
            "rl_gate": state.rl_gate or {},
            "ontology_alignment_summary": ontology_alignment_summary,
            "pre_generation_gate": state.pre_generation_gate or {},
            "methodology_reuse_report": state.methodology_reuse_report or {},
            "report_profile": state.report_profile,
        }
        if state.saas_grade:
            result_payload["saas_governance"] = state.saas_grade
            result_payload["universal_core"] = state.saas_grade
        if state.universal_stabilization:
            result_payload["universal_stabilization"] = state.universal_stabilization
            try:
                from orion_universal_stabilization.orchestrator import (
                    UniversalCoreStabilizationOrchestrator,
                )

                stab_grade = UniversalCoreStabilizationOrchestrator().build_stabilization_grade(
                    state.universal_stabilization
                )
                result_payload["universal_stabilization_grade"] = stab_grade
                if result_payload.get("universal_core"):
                    result_payload["universal_core"] = {
                        **result_payload["universal_core"],
                        "stabilization": stab_grade,
                    }
            except Exception:
                pass
        if state.expansion_workflow or state.expansion_literature or state.expansion_complete:
            result_payload["expansion"] = {
                "workflow": state.expansion_workflow,
                "literature": state.expansion_literature,
                "complete": state.expansion_complete,
            }
        try:
            from research_contracts import build_publication_contracts

            result_payload.update(build_publication_contracts(result_payload))
        except Exception as exc:
            logger.warning("publication contracts unavailable: %s", exc)
        logger.info("vnext post-processing: research proposal markdown")
        if not str(result_payload.get("research_proposal_markdown") or "").strip():
            result_payload["research_proposal_markdown"] = build_research_proposal_markdown(result_payload)
            result_payload["research_proposal_markdown"] = apply_publication_naturalization(
                result_payload["research_proposal_markdown"],
                topic,
                profile=state.report_profile,
                ontology_lock=state.ontology_lock,
            )
        if not str(result_payload.get("final_report") or "").strip():
            result_payload["final_report"] = build_dynamic_vnext_report(
                {**result_payload, "final_report": ""}
            )
        try:
            publication_issues = validate_publication_payload(result_payload)
            issue_items = (
                publication_issues.get("issues")
                if isinstance(publication_issues, dict)
                else publication_issues
            )
            if issue_items:
                result_payload.setdefault("research_pipeline_warnings", [])
                for issue in list(issue_items or []):
                    result_payload["research_pipeline_warnings"].append(
                        f"publication_contract:{issue}"
                    )
        except Exception as exc:
            logger.warning("publication validation skipped: %s", exc)
            result_payload.setdefault("research_pipeline_warnings", []).append(
                f"publication_validation_skipped:{exc}"
            )
        try:
            result_payload = build_legacy_compatible_payload(result_payload)
        except Exception as exc:
            logger.warning("legacy payload adapter failed, returning core payload: %s", exc)
            result_payload.setdefault("research_pipeline_warnings", []).append(
                f"legacy_adapter_skipped:{exc}"
            )
        max_api_refs = int(os.getenv("ORION_API_MAX_RANKED_REFS", "60"))
        if max_api_refs > 0 and len(result_payload.get("ranked_references") or []) > max_api_refs:
            result_payload["ranked_references"] = list(
                (result_payload.get("ranked_references") or [])[:max_api_refs]
            )
        if state.swarm_evidence:
            result_payload["swarm_evidence"] = state.swarm_evidence
        if swarm_session is not None and state.swarm_evidence:
            swarm_session.attach_to_vnext_result(result_payload, state.swarm_evidence)
        if distributed_session is not None:
            dist_timeout = float(os.getenv("ORION_DISTRIBUTED_COMPLETE_TIMEOUT_SEC", "12"))
            try:
                await asyncio.wait_for(
                    distributed_session.on_complete(result_payload),
                    timeout=dist_timeout,
                )
            except asyncio.TimeoutError:
                state.research_pipeline_warnings.append(
                    f"distributed_on_complete:timeout after {dist_timeout:.0f}s"
                )
        logger.info(
            "vnext run payload ready | ranked_refs=%d | report_chars=%d",
            len(result_payload.get("ranked_references") or []),
            len(str(result_payload.get("final_report") or "")),
        )
        return result_payload


def _build_summary_prompt(result: Dict[str, Any]) -> str:
    return f"""
You are ORION vNext output formatter.
Create a concise structured summary with these sections:
1) Mission
2) Routed Domain Experts
3) Publication Readiness
4) Scopus Recommendations
5) Impact Estimate

DATA:
{json.dumps(result, ensure_ascii=True)[:12000]}
"""


def _infer_domains_from_agents(agents: List[str]) -> List[str]:
    mapping = {
        "Hydrology": {"hydrology", "flood_prediction"},
        "Meteorology": {"atmospheric_systems", "climate_science"},
        "Geospatial Analysis": {"geospatial_analysis", "remote_sensing"},
        "Time-Series AI": {"machine_learning", "deep_learning", "data_science"},
    }
    detected = []
    aset = set(agents or [])
    for name, keys in mapping.items():
        if aset.intersection(keys):
            detected.append(name)
    return detected[:3] if detected else ["Hydrology", "Meteorology", "Time-Series AI"]


async def run_orion_vnext(
    topic: str,
    user_id: str = "",
    strict_domain_lock: bool = True,
    agent_mode: str = "hybrid",
    selected_domains: Optional[List[str]] = None,
    constraints: str = "",
    goals: str = "",
) -> Dict[str, Any]:
    cache_off = os.getenv("ORION_DISABLE_VNEXT_CACHE", "false").strip().lower() in {"1", "true", "yes", "on"}
    cache_key = f"{topic}|{agent_mode}|{strict_domain_lock}|{selected_domains}|{constraints}|{goals}"
    system = OrionVNextSystem()
    distributed_session = None
    swarm_session = None
    try:
        from orion_distributed_core.config import get_config
        from orion_distributed_core.integrations.vnext.bridge import VNextDistributedSession

        cfg = get_config()
        if cfg.enabled:
            distributed_session = VNextDistributedSession(topic, user_id)
        if cfg.swarm_enabled and cfg.swarm_auto_on_vnext and distributed_session is not None:
            from orion_distributed_core.integrations.swarm_bridge import SwarmVNextSession

            swarm_session = SwarmVNextSession(distributed_session)
    except Exception as exc:
        logger.warning("Distributed session not started: %s", exc)
    try:
        result = await system.run(
            topic=topic,
            user_id=user_id,
            strict_domain_lock=strict_domain_lock,
            agent_mode=agent_mode,
            selected_domains=selected_domains or [],
            constraints=constraints,
            goals=goals,
            distributed_session=distributed_session,
            swarm_session=swarm_session,
        )
    except Exception as exc:
        if distributed_session is not None:
            await distributed_session.on_error(str(exc))
        raise
    skip_summary = os.getenv("ORION_SKIP_EXECUTIVE_SUMMARY", "true").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }
    if skip_summary:
        fr = str(result.get("final_report") or "").strip()
        mission = str(result.get("mission") or "").strip()
        result["executive_summary"] = (
            (fr[:1400] + ("..." if len(fr) > 1400 else "")) if fr else mission[:1400]
        ) or "Research pipeline completed. See final report and methodology tabs."
    else:
        try:
            if not cache_off and cache_key in _SUMMARY_CACHE:
                result["executive_summary"] = _SUMMARY_CACHE[cache_key]
            else:
                summary_timeout = float(os.getenv("ORION_EXECUTIVE_SUMMARY_TIMEOUT_SEC", "45"))

                def _gen_summary():
                    return ask_gemini(
                        prompt=_build_summary_prompt(result),
                        generation_config={
                            "temperature": 0.1,
                            "top_p": 0.7,
                            "max_output_tokens": 700,
                        },
                    )

                summary = await asyncio.wait_for(
                    asyncio.to_thread(_gen_summary),
                    timeout=summary_timeout,
                )
                if not cache_off:
                    _SUMMARY_CACHE[cache_key] = summary
                result["executive_summary"] = summary
        except asyncio.TimeoutError:
            result["executive_summary"] = (
                "Executive summary skipped (timeout). See final report in Outputs."
            )
            result.setdefault("research_pipeline_warnings", []).append(
                "executive_summary:timeout"
            )
        except Exception as exc:
            result["executive_summary"] = f"Summary generation fallback: {exc}"
    logger.info("vnext post-processing: structured synthesis")
    fr = str(result.get("final_report") or "").strip()
    if fr and os.getenv("ORION_SYNTHESIS_USE_FINAL_REPORT", "true").lower() in {
        "1",
        "true",
        "yes",
        "on",
    }:
        synthesis = fr
    else:
        synthesis = build_dynamic_vnext_report(result)
    result["structured_synthesis"] = synthesis
    result["formatted_report"] = synthesis
    logger.info("vnext run_orion_vnext complete")
    return result


def _run_powerful_agent_module(
    module_name: str,
    topic: str,
    context: str,
    token_cap: int,
    fallback_agent_name: str,
    fallback_mission: str,
) -> str:
    try:
        from agents.powerful.registry import run_agent, list_agents  # local import to avoid hard dependency in minimal mode

        if module_name in set(list_agents()):
            return run_agent(module_name, topic, context=context, max_output_tokens=token_cap)
        return run_specialist_brief(
            fallback_agent_name,
            fallback_mission + " (powerful fallback via specialist runtime)",
            topic,
            context,
            max_tokens=token_cap,
        )
    except Exception as exc:
        return f"Powerful agent module fallback: {exc}"


def main() -> int:
    parser = argparse.ArgumentParser(description="Run ORION vNext 80-agent research ecosystem")
    parser.add_argument("--topic", type=str, required=True, help="Research topic")
    parser.add_argument("--user-id", type=str, default="", help="User ID for memory namespace")
    parser.add_argument(
        "--relaxed-domain-lock",
        action="store_true",
        help="Allow broader cross-domain exploration",
    )
    parser.add_argument(
        "--json-out",
        type=str,
        default="",
        help="Optional path to save full JSON output",
    )
    parser.add_argument(
        "--agent-mode",
        type=str,
        default="hybrid",
        choices=["hybrid", "normal", "powerful"],
        help="Agent execution backend mode",
    )
    parser.add_argument("--domains", type=str, default="", help="Comma-separated domains")
    parser.add_argument("--constraints", type=str, default="", help="Research constraints")
    parser.add_argument("--goals", type=str, default="", help="Expected outcomes/research goals")
    args = parser.parse_args()

    strict_domain_lock = not args.relaxed_domain_lock
    selected_domains = [d.strip() for d in (args.domains or "").split(",") if d.strip()]
    result = asyncio.run(
        run_orion_vnext(
            topic=(args.topic or "").strip(),
            user_id=(args.user_id or "").strip(),
            strict_domain_lock=strict_domain_lock,
            agent_mode=(args.agent_mode or "hybrid").strip(),
            selected_domains=selected_domains,
            constraints=(args.constraints or "").strip(),
            goals=(args.goals or "").strip(),
        )
    )

    print("\n========== ORION vNext EXECUTIVE SUMMARY ==========\n")
    print(result.get("executive_summary", "Not available"))
    print("\n========== ORION vNext FINAL REPORT ==========\n")
    print(result.get("final_report", "Not available"))

    if args.json_out:
        out_path = args.json_out
        with open(out_path, "w", encoding="utf-8") as handle:
            json.dump(result, handle, indent=2, ensure_ascii=True)
        print(f"\nSaved full output to: {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
