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
    literature_summary_cap,
    memory_retrieve_top_k,
    pipeline_fast_mode,
    pipeline_skip_expansion,
    pipeline_skip_hgfc,
    pipeline_skip_methodology_qipsr,
    pipeline_skip_mission_layers,
    pipeline_skip_second_memory,
    pipeline_skip_swarm,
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
from orion_strict_mode import task_invokes_canonical_forecast_math
from report.dynamic_vnext_report import build_dynamic_vnext_report
from report.research_proposal_format import build_research_proposal_markdown
from report.report_generator import (
    _build_raw_report,
    generate_report,
    run_final_research_governor,
)
from scientific_memory_ledger import append_contradiction_event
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
    if len(refs) < max(40, target - 20):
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
                "venue": str(p.get("source") or p.get("venue") or ""),
                "citations": str(p.get("citations") or "0"),
                "url": str(p.get("url") or ""),
                "summary": str(p.get("summary") or p.get("abstract") or ""),
                "abstract": str(p.get("abstract") or p.get("summary") or ""),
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
    literature_references: Optional[List[Dict[str, str]]] = None
    citation_trends: str = ""
    semantic_intelligence: str = ""
    semantic_consistency_signal: str = ""
    rl_gate: Optional[Dict[str, object]] = None
    control_gate: Optional[Dict[str, object]] = None
    mission_ontology: Optional[Dict[str, Any]] = None
    ontology_lock: Optional[Dict[str, Any]] = None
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
    gap_dossier: str = ""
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
    scientific_council: str = ""
    research_pipeline_warnings: List[str] = field(default_factory=list)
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
        "# ORION — synthesis halted (execution gate)\n\n"
        "Final narrative synthesis was blocked because ranked literature fell below the configured threshold.\n\n"
        f"- **Topic:** {topic}\n"
        f"- **Ranked references:** {n}\n"
        f"- **Threshold (ORION_GATE_MIN_HALT_REFS):** {thr}\n\n"
        "Recommended actions: refine retrieval, adjust ORION_LITERATURE_MIN_RANKED / ranking thresholds if appropriate, "
        "or narrow the mission so domain-specific queries return enough independent papers.\n"
    )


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

    def _log_step(self, step_no: int, name: str, started: float) -> None:
        elapsed = time.perf_counter() - started
        self._profile["stage_seconds"][name] = round(elapsed, 4)
        logger.info("[STEP %02d] %s completed in %.2fs", step_no, name, elapsed)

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
        agent_timeout = float(os.getenv("ORION_AGENT_TIMEOUT_SEC", "90"))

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
        if pipeline_fast_mode():
            state.research_pipeline_warnings.append(
                "pipeline_fast_mode: reduced literature bundle, skipped expansion/swarm/HGFC layers"
            )
            logger.info(
                "ORION fast pipeline | bundle_k=%s ss_target=%s",
                literature_bundle_k(),
                semantic_scholar_bundle_target(),
            )
        if distributed_session is not None:
            await distributed_session.on_start()
        await self._run_blocking(preload_quantum_nlp)

        t = time.perf_counter()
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
        state.benchmark_lineage_card = state.ontology_lock.get("benchmark_card")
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
            from orion_expansion.config import expansion_enabled
            from orion_expansion.integration import expansion_on_workflow_start

            if expansion_enabled():
                wf = getattr(distributed_session, "workflow_id", "") if distributed_session else ""
                state.expansion_workflow = await expansion_on_workflow_start(
                    topic=topic,
                    workflow_id=wf,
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
        self._log_step(1, "mission_and_routing", t)

        t = time.perf_counter()
        retrieval_key = f"{topic}|{user_id}|{strict_domain_lock}"
        if os.getenv("ORION_DISABLE_VNEXT_CACHE", "false").strip().lower() in {"1", "true", "yes", "on"}:
            retrieval_key = f"{retrieval_key}|{time.time_ns()}"
        if retrieval_key in _RETRIEVAL_CACHE:
            state.memory_context = _RETRIEVAL_CACHE[retrieval_key]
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
                    workflow_id=getattr(distributed_session, "workflow_id", "") or "",
                    top_k=int(os.getenv("ORION_MEMORY_RETRIEVE_TOP_K", "4")),
                    qipsr_analysis=qipsr_early,
                )
                state.memory_context = mem_result.context_text
                self._profile["memory_layers"] = [
                    {"tier": L.tier, "source": L.source, "latency_ms": L.latency_ms}
                    for L in mem_result.layers
                ]
            except Exception:
                state.memory_context = await self._run_blocking(
                    retrieve_context, topic, 2, user_id, None
                )
            self._profile["vector_latency_seconds"]["retrieve_context"] = round(time.perf_counter() - vr_t, 4)
            _RETRIEVAL_CACHE[retrieval_key] = self._trim_text(state.memory_context, 2500)
        if state.ontology_lock:
            state.memory_context = purge_cross_domain_memory(
                state.memory_context, state.ontology_lock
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

        async def _refs_bundle() -> Dict[str, Any]:
            return await self._run_blocking(_semantic_scholar_refs_bundle, topic)

        bundle_k = int(os.getenv("ORION_VNEXT_LITERATURE_BUNDLE_K", "80"))

        async def _evidence_bundle() -> List[dict]:
            papers, _meta = await self._run_blocking(retrieve_evidence_bundle, topic, bundle_k)
            return list(papers or [])

        state.web_intelligence, refs_payload, lit_papers = await asyncio.gather(
            self._web_intelligence(topic),
            _refs_bundle(),
            _evidence_bundle(),
        )
        state.literature_references = _merge_literature_display_refs(
            refs_payload.get("references", []),
            lit_papers,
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

        try:
            from orion_saas_governance.integration import saas_harden_literature

            saas_lit = saas_harden_literature(topic, refs_raw, state.ontology_lock or {})
            lit_bundle = saas_lit.get("bundle") or {}
            state.ranked_references = saas_lit.get("ranked_refs") or []
            state.saas_literature = saas_lit
            state.literature_stabilization = lit_bundle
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
        if len(state.ranked_references or []) < min_ranked and refs_raw:
            loose_bundle = stabilize_literature_corpus(
                topic, refs_raw, ontology_lock=state.ontology_lock, strict=False
            )
            loose = loose_bundle.get("ranked_refs") or []
            if len(loose or []) > len(state.ranked_references or []):
                state.ranked_references = loose
        state.ranked_references = ensure_minimum_ranked_refs(
            topic, refs_raw, state.ranked_references or [], min_n=min_ranked
        )
        state.ranked_references, yr_dropped = filter_refs_by_recency(state.ranked_references or [])
        if yr_dropped:
            state.research_pipeline_warnings.append(
                f"literature_recency: dropped {yr_dropped} ranked refs outside "
                f"{literature_year_window()}-year window (min year {min_publication_year()})"
            )
        state.failure_diagnostics = build_failure_diagnostics(topic, constraints)
        self._profile["api_latency_seconds"]["semantic_scholar"] = round(time.perf_counter() - api_t, 4)
        try:
            from orion_expansion.config import expansion_enabled
            from orion_expansion.integration import expansion_on_literature

            if expansion_enabled():
                wf = getattr(distributed_session, "workflow_id", "") if distributed_session else ""
                state.expansion_literature = await expansion_on_literature(
                    topic=topic,
                    workflow_id=wf,
                    ranked_refs=state.ranked_references or [],
                    ontology_lock=state.ontology_lock or {},
                )
        except Exception:
            pass

        qctx = trim_context_for_quantum(state.memory_context, state.web_intelligence)
        analysis = await self._run_blocking(prime_session_analysis, topic, qctx)
        if distributed_session is not None:
            await distributed_session.on_qipsr(analysis if isinstance(analysis, dict) else {"analysis": analysis})
            await distributed_session.on_literature(
                state.literature_references or [],
                state.ranked_references or [],
            )
        try:
            from orion_memory.integration import professional_retrieve_context

            wf = getattr(distributed_session, "workflow_id", "") if distributed_session is not None else ""
            qipsr_post = dict(analysis) if isinstance(analysis, dict) else {}
            if state.ontology_lock:
                qipsr_post["ontology_lock"] = state.ontology_lock
            mem_result = await professional_retrieve_context(
                topic=topic,
                user_id=user_id or "",
                workflow_id=wf,
                ranked_refs=state.ranked_references or [],
                qipsr_analysis=qipsr_post,
            )
            state.memory_context = mem_result.context_text
            self._profile["memory_layers_post_qipsr"] = [
                {"tier": L.tier, "source": L.source, "latency_ms": L.latency_ms}
                for L in mem_result.layers
            ]
        except Exception:
            try:
                from orion_semantic_cognition.integration import hgfc_augment_memory_context

                wf = getattr(distributed_session, "workflow_id", "") if distributed_session is not None else ""
                state.memory_context = await hgfc_augment_memory_context(
                    existing=state.memory_context or "",
                    topic=topic,
                    user_id=user_id or "",
                    workflow_id=wf,
                    ranked_refs=state.ranked_references or [],
                    qipsr_analysis=analysis if isinstance(analysis, dict) else {},
                )
            except Exception:
                pass

        from agents.quantum_nlp_service import enrich_literature_methodologies

        meth_t = time.perf_counter()
        state.methodology_bundle = await self._run_blocking(
            enrich_literature_methodologies,
            topic,
            state.ranked_references or [],
            analysis,
        )
        state.ranked_references = list(state.methodology_bundle.get("enriched_refs") or state.ranked_references or [])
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
        state.literature_references = ensure_all_references_have_methodology(
            state.literature_references or [], topic, session_analysis=analysis
        )
        state.literature_intelligence = build_literature_intelligence(
            topic,
            state.ranked_references or [],
            methodology_bundle=state.methodology_bundle,
            literature_stabilization=state.literature_stabilization,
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
        state.research_pipeline_warnings.append(
            "evidence_intelligence:"
            + f" mean_cred={state.literature_intelligence.get('mean_credibility', 0)}"
            + f" mean_ev={state.literature_intelligence.get('mean_evidence_strength', 0)}"
            + f" methodology_backend={state.methodology_bundle.get('backend', 'n/a')}"
        )
        try:
            from config.orion_x_validator_first import run_methodology_cluster_governance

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

            if expansion_enabled():
                wf = getattr(distributed_session, "workflow_id", "") if distributed_session else ""
                exp_sc = await expansion_on_semantic_collapse(
                    semantic_collapse=state.semantic_collapse or {},
                    ontology_lock=state.ontology_lock or {},
                    workflow_id=wf,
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
        if swarm_session is not None:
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

        self._log_step(2, "memory_web_quantum", t)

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
        logger.info("[STEP 03a] core reasoning specialists (%d agents)", len(core_reasoning_ids))
        state.citation_trends = await self._run_specialists(core_reasoning_ids, topic, context_base, 220, state.agent_mode)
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
        qipsr_brief = ""
        if skip_quantum_llm_agent():
            from agents.quantum_nlp_service import build_quantum_brief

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
        if performance_swarm_enabled():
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
        self._log_step(3, "core_semantic_graph_agents", t)

        t = time.perf_counter()
        goal_task = self._run_blocking(understand_goal, topic)
        lit_cap = int(os.getenv("ORION_LITERATURE_SUMMARY_MAX", "15"))
        literature_task = self._run_blocking(fetch_and_summarize, topic, state.memory_context, lit_cap)
        goal, literature = await asyncio.gather(goal_task, literature_task)
        self._log_step(4, "goal_and_literature", t)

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
        t = time.perf_counter()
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
        }
        from vstrict_lite import synthesis_blocked

        gap_blocked, gap_block_reason = synthesis_blocked(
            state.preventive_gate,
            state.trust_gate,
            semantic_collapse=state.semantic_collapse,
        )
        if gap_blocked:
            state.research_pipeline_warnings.append(f"vstrict_gap_blocked:{gap_block_reason}")
            state.gap_dossier = (
                f"[GAP SYNTHESIS BLOCKED — {gap_block_reason}]\n\n"
                "Resolve ontology/benchmark contamination before gap discovery.\n"
            )
            state.novelty = "[NOVELTY BLOCKED — preventive governance]"
        else:
            state.gap_dossier = await self._run_blocking(find_gap_quantum, gap_input, **gap_kw)
            state.novelty = await self._run_blocking(
                evaluate_novelty_quantum, gap_input, state.gap_dossier, **gap_kw
            )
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
        try:
            from orion_semantic_cognition.integration import hgfc_govern_gap_novelty

            wf = getattr(distributed_session, "workflow_id", "") if distributed_session is not None else ""
            hgfc_gov = await hgfc_govern_gap_novelty(
                novelty_text=state.novelty or "",
                gap_text=state.gap_dossier or "",
                user_id=user_id or "",
                workflow_id=wf,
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
            try:
                from orion_saas_governance.integration import saas_novelty_wrap

                saas_nov = saas_novelty_wrap(
                    f"{state.gap_dossier}\n{state.novelty}",
                    state.ontology_lock or {},
                    hgfc_result=hgfc_gov,
                )
                if not saas_nov.get("accepted", True):
                    state.research_pipeline_warnings.append("saas_novelty_governance:rejected")
            except Exception:
                pass
            try:
                from orion_universal_stabilization.integration import stabilize_novelty

                nov_stab = stabilize_novelty(
                    f"{state.gap_dossier}\n{state.novelty}",
                    state.ontology_lock or {},
                    hgfc_result=hgfc_gov,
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
        except Exception:
            pass
        if distributed_session is not None and state.novelty_validation:
            await distributed_session.on_novelty(state.novelty_validation)
        self._log_step(5, "gap_and_novelty", t)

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
        domain_ids = state.routed_domain_agents[:10] if state.routed_domain_agents else []
        t = time.perf_counter()
        state.domain_expert_briefs = await self._run_specialists(
            domain_ids, topic, domain_context, 200, state.agent_mode
        )
        self._log_step(6, "domain_experts", t)

        t = time.perf_counter()
        state.interdisciplinary_fusion = await self._run_specialists(
            ["interdisciplinary_fusion", "research_strategy"],
            topic,
            domain_context + state.domain_expert_briefs,
            300,
            state.agent_mode,
        )
        state.hypotheses = await self._run_specialists(
            ["hypothesis_generation"], topic, state.interdisciplinary_fusion + "\n" + domain_context, 350, state.agent_mode
        )
        self._log_step(7, "fusion_and_hypotheses", t)

        planner_input = self._trim_text(
            (
            f"{state.gap_dossier}\n\n"
            f"Novelty:\n{state.novelty}\n\n"
            f"Domain Experts:\n{state.domain_expert_briefs}\n\n"
            f"Interdisciplinary Fusion:\n{state.interdisciplinary_fusion}\n\n"
            f"Hypotheses:\n{state.hypotheses}\n"
            f"Constraints:\n{state.constraints}\n\n"
            f"Combined constraints profile:\n{state.combined_constraints_profile}\n\n"
            f"Target outcomes:\n{state.goals}\n"
            ),
            7000,
        )
        t = time.perf_counter()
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
        if plan_blocked:
            state.research_pipeline_warnings.append(
                f"vstrict_plan_blocked:{plan_block_reason}"
            )
            state.plan = (
                f"[PLAN SYNTHESIS BLOCKED — {plan_block_reason}]\n\n"
                + constrained_replan_prefix(topic, state.trust_gate, state.mission_ontology)
                + "Regenerate plan using ontology-native benchmarks only.\n"
            )
        rl_req = bool((state.rl_gate or {}).get("rl_required", False))
        ctrl_req = bool((state.control_gate or {}).get("control_required", False))
        replan_max = max(0, int(os.getenv("ORION_GOVERNANCE_REPLAN_MAX", "1")))
        if not plan_blocked:
            state.plan = await self._run_blocking(create_plan, planner_input, topic)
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
                    plan_blocked = True
                    plan_block_reason = pre_reason
                    state.plan = (
                        f"[PLAN SYNTHESIS BLOCKED — {pre_reason}]\n\n"
                        "Regenerate using ontology-native benchmarks only; "
                        "remove template boilerplate and cross-domain baselines.\n"
                    )
                    state.research_pipeline_warnings.append(
                        f"vstrict_pre_synthesis_block:{pre_reason}"
                    )
        for attempt in range(replan_max + 1):
            if plan_blocked:
                break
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
            replan_input = constrained_replan_prefix(topic, state.trust_gate, state.mission_ontology) + planner_input
            state.plan = await self._run_blocking(create_plan, replan_input, topic)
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
        state.benchmark_intelligence = build_benchmark_intelligence(topic, state.plan)
        state.novelty_validation = validate_novelty_strength(
            state.gap_dossier,
            state.ranked_references or [],
            topic=topic,
            plan_text=state.plan or "",
            literature_intelligence=state.literature_intelligence,
        )
        state.trust_gate = evaluate_trust_execution_gate(state, topic)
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
            state.evaluation = await self._run_cpu_bound(
                scorer,
                state.plan or "",
                ontology_lock=state.ontology_lock,
                semantic_collapse=state.semantic_collapse,
                preventive_gate=state.preventive_gate,
            )
        except ImportError:
            state.evaluation = await self._run_cpu_bound(evaluate_detailed, state.plan)
        state.reflection = await self._run_blocking(reflect, state.evaluation)
        self._log_step(8, "plan_evaluate_reflect", t)

        ontology_alignment_summary = build_ontology_alignment_summary(
            topic, state.ranked_references or [], state.plan
        )

        integrity_context = (
            f"Plan:\n{state.plan}\n\nEvaluation:\n{state.evaluation}\n\nReflection:\n{state.reflection}\n"
        )
        t = time.perf_counter()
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

        t = time.perf_counter()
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
        synthesis_halted_trust = (
            synthesis_halt_requested(getattr(state, "trust_gate", None))
            or vstrict_blocked
            or pipeline_blocked(state.preventive_gate)
        )
        synthesis_halted = synthesis_halted_refs or synthesis_halted_trust
        if vstrict_blocked and vstrict_reason:
            state.research_pipeline_warnings.append(f"vstrict_synthesis_halt:{vstrict_reason}")
        if synthesis_halted:
            if synthesis_halted_refs:
                state.research_pipeline_warnings.append(
                    "execution_gate_halt: ranked literature below ORION_GATE_MIN_HALT_REFS; "
                    "skipped Gemini narrative synthesis and self-critique loop."
                )
            if synthesis_halted_trust:
                state.research_pipeline_warnings.append(
                    "execution_gate_halt: hard governance / trust gate blocked narrative synthesis."
                )
            if synthesis_halted_trust and not synthesis_halted_refs:
                state.final_report = halt_report_markdown(
                    topic,
                    ranked_count=len(state.ranked_references or []),
                    trust_gate=state.trust_gate,
                    reason="trust_or_ontology_violation",
                )
            else:
                state.final_report = _halt_report_markdown(topic, state)
        else:
            gap_blob = state.gap_dossier + "\n\nNovelty:\n" + state.novelty
            report_timeout = float(os.getenv("ORION_REPORT_GENERATION_TIMEOUT_SEC", "90"))
            governor_timeout = float(os.getenv("ORION_REPORT_GOVERNOR_TIMEOUT_SEC", "60"))
            try:
                report = await self._run_blocking_timeout(
                    generate_report,
                    report_timeout,
                    goal_report,
                    gap_blob,
                    state.plan,
                    state.evaluation,
                    state.reflection,
                    topic,
                    strict_domain_lock,
                    "orion-journal-v1",
                    state.rl_gate,
                    state.control_gate,
                )
            except asyncio.TimeoutError:
                state.research_pipeline_warnings.append(
                    f"report_generation_timeout: exceeded {report_timeout:.0f}s; "
                    "using structured ORION X raw report (refinement skipped)"
                )
                report = await self._run_blocking(
                    _build_raw_report,
                    goal_report,
                    gap_blob,
                    state.plan,
                    state.evaluation,
                    state.reflection,
                    topic,
                )
            try:
                report = await self._run_blocking_timeout(
                    run_final_research_governor,
                    governor_timeout,
                    report,
                    topic,
                    state.plan,
                    state.evaluation,
                    "orion-journal-v1",
                    strict_domain_lock,
                    state.rl_gate,
                    state.control_gate,
                )
            except asyncio.TimeoutError:
                state.research_pipeline_warnings.append(
                    f"report_governor_timeout: exceeded {governor_timeout:.0f}s; "
                    "continuing with pre-governor report"
                )
            report, _ = enforce_governance_on_text(
                report,
                topic=topic,
                rl_required=rl_req,
                control_required=ctrl_req,
                ontology=state.mission_ontology,
            )
            state.final_report = report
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
            except Exception:
                pass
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
        self._log_step(10, "report_and_governor", t)

        pub_context = (
            f"Final report:\n{state.final_report}\n\n"
            f"Integrity:\n{state.integrity_report}\n\n"
            f"Hallucination prevention:\n{state.hallucination_report}\n"
            f"Benchmark Intelligence:\n{state.benchmark_intelligence}\n\n"
            f"Failure Diagnostics:\n{state.failure_diagnostics}\n\n"
            f"Explainability Trace:\n{state.explainability_trace}\n"
        )
        t = time.perf_counter()
        if synthesis_halted:
            state.publication_readiness = "Skipped: execution gate halted before narrative synthesis."
            state.scopus_recommendations = ""
            state.impact_estimate = ""
        else:
            state.publication_readiness = await self._run_specialists(
                ["publication_readiness"], topic, pub_context, 320, state.agent_mode
            )
            state.scopus_recommendations = await self._run_specialists(
                ["scopus_recommendation"], topic, pub_context + state.publication_readiness, 320, state.agent_mode
            )
            state.impact_estimate = await self._run_specialists(
                ["research_impact"], topic, pub_context + state.publication_readiness, 300, state.agent_mode
            )
        self._log_step(11, "publication_agents", t)

        t = time.perf_counter()
        try:
            from orion_memory.integration import professional_store_cycle

            wf_id = distributed_session.workflow_id if distributed_session is not None else ""
            store_result = await professional_store_cycle(
                topic=topic,
                user_id=user_id or "",
                workflow_id=wf_id,
                report=state.final_report or "",
                plan=state.plan or "",
                evaluation=state.evaluation,
                literature_summary=str(literature)[:12000],
                gap_dossier=state.gap_dossier or "",
                ontology_registry_key=str((state.ontology_lock or {}).get("registry_key", "")),
                qipsr_analysis=analysis if isinstance(analysis, dict) else {},
                profiling_stages=self._profile.get("stage_seconds"),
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
        self._log_step(12, "memory_store", t)
        try:
            from orion_saas_governance.integration import build_saas_grade_report

            state.saas_grade = build_saas_grade_report(state)
        except Exception:
            pass
        try:
            from orion_expansion.config import expansion_enabled
            from orion_expansion.integration import expansion_on_complete

            if expansion_enabled():
                wf = distributed_session.workflow_id if distributed_session is not None else ""
                exp_timeout = float(os.getenv("ORION_EXPANSION_COMPLETE_TIMEOUT_SEC", "25"))
                try:
                    state.expansion_complete = await asyncio.wait_for(
                        expansion_on_complete(
                            workflow_id=wf,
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
        logger.info(
            "[PROFILE] total=%.2fs memory_mb=%s cpu_percent=%s workers=%s",
            self._profile["stage_seconds"]["total"],
            self._profile["memory_mb"],
            self._profile["cpu_percent"],
            self._profile["cpu_workers"],
        )

        result_payload: Dict[str, Any] = {
            "topic": state.topic,
            "mission": state.mission,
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
            "gap_dossier": state.gap_dossier,
            "novelty": state.novelty,
            "plan": state.plan,
            "evaluation": state.evaluation,
            "reflection": state.reflection,
            "rl_gate": state.rl_gate or {},
            "ontology_alignment_summary": ontology_alignment_summary,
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
        logger.info("vnext post-processing: research proposal markdown")
        result_payload["research_proposal_markdown"] = build_research_proposal_markdown(result_payload)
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
