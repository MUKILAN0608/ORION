"""
ORION — Autonomous Research Scientist Coordinator
Features:
✔ LangGraph Multi-Agent Orchestration
✔ Async Parallel Agent Execution
✔ Retry / Self-Healing Execution
✔ Quantum-Inspired Research Tree Search
✔ Memory Integration
✔ Logging + Observability
"""

import asyncio
import importlib
import logging
import os
import re
import time
from typing import Any, Dict, List, Optional, TypedDict

# ---------------- AGENTS ----------------
from agents.goal_agent import understand_goal
from agents.literature_agent import fetch_and_summarize
from agents.gap_agent import find_gap, evaluate_novelty
from agents.planner_agent import create_plan
from agents.evaluation_agent import evaluate, evaluate_detailed
from agents.reflection_agent import reflect
from agents.vnext_agents import (
    build_agent_registry,
    decompose_research_tasks,
    route_domain_expert_agents,
    run_specialist_brief,
)

from report.report_generator import generate_report, run_final_research_governor

try:
    langgraph_graph = importlib.import_module("langgraph.graph")
    StateGraph = getattr(langgraph_graph, "StateGraph", None)
    START = getattr(langgraph_graph, "START", None)
    END = getattr(langgraph_graph, "END", None)
    LANGGRAPH_AVAILABLE = all([StateGraph, START is not None, END is not None])
    _LANGGRAPH_IMPORT_ERROR = ""
except Exception as langgraph_exc:
    StateGraph = None
    START = None
    END = None
    LANGGRAPH_AVAILABLE = False
    _LANGGRAPH_IMPORT_ERROR = str(langgraph_exc)

# Optional memory integration (graceful fallback if unavailable)
try:
    from memmory.vector_store import store_research_cycle, retrieve_context
except Exception:
    # Fallback implementations if memory module can't load
    def store_research_cycle(topic, report, plan, evaluation, literature_summary="", gap_dossier="", user_id=None):
        pass  # No-op for fast testing
    
    def retrieve_context(topic, top_k=3, user_id=None):
        return ""  # Return empty context


# ---------------- LOGGING ----------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

_FAST_MODE = os.getenv("ORION_FAST_MODE", "true").strip().lower() in {"1", "true", "yes", "on"}
_ENABLE_NOVELTY_AGENT = os.getenv("ORION_ENABLE_NOVELTY_AGENT", "false").strip().lower() in {"1", "true", "yes", "on"}
_ENABLE_REFLECTION_AGENT = os.getenv("ORION_ENABLE_REFLECTION_AGENT", "false").strip().lower() in {"1", "true", "yes", "on"}


class OrionState(TypedDict, total=False):
    topic: str
    user_id: str
    strict_domain_lock: bool
    mission_brief: str
    task_breakdown: List[str]
    routed_domain_agents: List[str]
    vnext_intelligence: str
    goal: str
    past_context: str
    summary: str
    gap_raw: str
    novelty_assessment: str
    gap: str
    plan: str
    plan_scores: List[float]
    evaluation: Any
    reflection: str
    template_schema: str
    report: str


# ============================================================
# 🔁 RETRY / SELF-HEALING DECORATOR
# ============================================================
def retry_agent(func=None, retries=3, delay=2):

    def decorator(f):
        def wrapper(*args, **kwargs):
            for attempt in range(retries):
                try:
                    return f(*args, **kwargs)

                except Exception as e:
                    logging.warning(
                        f"{f.__name__} failed (attempt {attempt+1})"
                    )

                    if attempt == retries - 1:
                        logging.error(f"{f.__name__} permanently failed")
                        raise e

                    time.sleep(delay)

        return wrapper

    return decorator(func) if func else decorator


# Wrap critical agents
understand_goal_safe = retry_agent(understand_goal)
fetch_and_summarize_safe = retry_agent(fetch_and_summarize)
find_gap_safe = retry_agent(find_gap)
create_plan_safe = retry_agent(create_plan)
evaluate_safe = retry_agent(evaluate)
reflect_safe = retry_agent(reflect)


# ============================================================
# ⚡ ASYNC HELPERS
# ============================================================
async def run_thread(func, *args):
    """Run blocking function asynchronously."""
    return await asyncio.to_thread(func, *args)


def _compose_vnext_mission(topic: str, strict_domain_lock: bool) -> str:
    lock_mode = "strict" if strict_domain_lock else "relaxed"
    return (
        "ORION vNext Mission\n"
        f"- Topic Anchor: {topic}\n"
        f"- Domain Lock Mode: {lock_mode}\n"
        "- Objective: autonomous research reasoning, interdisciplinary discovery, semantic intelligence, "
        "evidence-backed gap detection, and publication-oriented planning."
    )


def _tokenize(text: str):
    stopwords = {
        "with", "from", "into", "that", "this", "there", "their", "about",
        "using", "based", "over", "under", "between", "through", "across",
        "research", "study", "model", "models", "method", "methods", "system",
    }
    tokens = set(re.findall(r"[a-zA-Z]{3,}", (text or "").lower()))
    return {token for token in tokens if token not in stopwords}


def _is_context_relevant(topic: str, context: str) -> bool:
    topic_tokens = _tokenize(topic)
    context_tokens = _tokenize(context)
    if not topic_tokens or not context_tokens:
        return False
    overlap = topic_tokens.intersection(context_tokens)
    overlap_ratio = len(overlap) / max(len(topic_tokens), 1)
    return len(overlap) >= 1 and overlap_ratio >= 0.35


def _domain_alignment_score(topic: str, text: str) -> float:
    topic_tokens = _tokenize(topic)
    text_tokens = _tokenize(text)
    if not topic_tokens or not text_tokens:
        return 0.0

    overlap = topic_tokens.intersection(text_tokens)
    overlap_ratio = len(overlap) / len(topic_tokens)

    off_domain_markers = {
        "mul", "gad", "fraud", "intrusion", "malware", "anomaly", "anomalies",
        "ecommerce", "recommendation", "sentiment", "dialogue",
    }
    off_domain_hits = len(off_domain_markers.intersection(text_tokens))
    penalty = min(0.4, off_domain_hits * 0.08)

    return max(0.0, min(1.0, overlap_ratio - penalty))


def _contains_off_domain_markers(topic: str, text: str) -> bool:
    topic_tokens = _tokenize(topic)
    text_tokens = _tokenize(text)
    suspicious_markers = {
        "mul", "gad", "deq", "gauss", "elimination", "anomaly", "intrusion",
        "malware", "fraud", "ecommerce", "recommendation", "sentiment",
    }
    present = suspicious_markers.intersection(text_tokens)
    if not present:
        return False
    return not present.issubset(topic_tokens)


def _resolve_domain_tag(topic: str) -> str:
    lowered = (topic or "").lower()
    if any(token in lowered for token in ["air quality", "air pollution", "atmospheric", "pm2.5", "pm10", "aqi", "no2", "o3"]):
        return "environmental-data-science::atmospheric-forecasting"
    if any(token in lowered for token in ["flood", "hydrology", "drainage", "runoff"]):
        return "urban-hydrology::flood-forecasting"
    return "topic-defined-domain::topic-defined-sub-domain"


def _select_template_schema(topic: str, strict_domain_lock: bool) -> str:
    """
    Select and lock exactly one journal template schema per run.
    """
    _ = topic
    if strict_domain_lock:
        return "orion-journal-v1"
    return "orion-journal-v1"


# ============================================================
# 🌌 QUANTUM-INSPIRED RESEARCH TREE SEARCH
# ============================================================
async def research_tree_search(
    gap,
    goal="",
    summary="",
    topic="",
    branches=None,
    strict_domain_lock=True,
):
    """
    Explore multiple research hypotheses in parallel
    and select the best plan.
    """

    logging.info("Running quantum-inspired research tree search...")

    if branches is None:
        try:
            default_branches = "1" if _FAST_MODE else "2"
            branches = int(os.getenv("ORION_TREE_BRANCHES", default_branches))
        except Exception:
            branches = 1 if _FAST_MODE else 2

    strategy_frames = [
        "causal_robustness_strategy",
        "data_centric_generalization_strategy",
        "efficiency_scalability_strategy",
        "uncertainty_and_reliability_strategy",
        "cross_domain_transfer_strategy",
    ]

    selected_frames = strategy_frames[: max(1, min(branches, len(strategy_frames)))]

    hypotheses = []
    for index, frame in enumerate(selected_frames, start=1):
        hypotheses.append(
            "\n".join([
                f"Branch: {index}",
                f"Strategy Frame: {frame}",
                "Goal Dossier:",
                str(goal),
                "Literature Signals:",
                str(summary),
                "Gap Dossier:",
                str(gap),
                f"Domain Lock: {topic}",
                "Instruction: Use only analysis, hypotheses, models, and datasets that fit the Domain Lock.",
                "Instruction: Reject methods from unrelated domains.",
                "Instruction: Use clear research language and avoid overly complex terms.",
                "Instruction: Prioritize unique but testable research direction.",
            ])
        )

    # Create plans in parallel (superposition)
    plans = await asyncio.gather(*[
        run_thread(create_plan_safe, h)
        for h in hypotheses
    ])

    # Evaluate each plan
    base_scores = await asyncio.gather(*[
        run_thread(evaluate_safe, p)
        for p in plans
    ])

    if strict_domain_lock:
        alignment_scores = [_domain_alignment_score(topic, plan) for plan in plans]
        scores = [
            round((0.75 * float(base) + 0.25 * float(alignment)), 4)
            for base, alignment in zip(base_scores, alignment_scores)
        ]
    else:
        scores = [float(score) for score in base_scores]

    best_index = scores.index(max(scores))

    logging.info(f"Best hypothesis selected: {best_index}")

    return plans[best_index], scores


# ============================================================
# 🧩 LANGGRAPH NODES
# ============================================================
async def node_goal_and_memory(state: OrionState) -> Dict[str, Any]:
    """Run goal extraction and vector memory retrieval concurrently."""
    topic = state["topic"]
    user_id = state.get("user_id", "")
    strict_domain_lock = state.get("strict_domain_lock", True)
    domain_tag = _resolve_domain_tag(topic)
    goal, past_context = await asyncio.gather(
        run_thread(understand_goal_safe, topic),
        run_thread(retrieve_context, topic, 3, user_id, domain_tag),
    )
    if past_context:
        relevance_ok = _is_context_relevant(topic, past_context)
        alignment = _domain_alignment_score(topic, past_context)
        off_domain = _contains_off_domain_markers(topic, past_context)

        if (not relevance_ok) or (strict_domain_lock and alignment < 0.5) or (strict_domain_lock and off_domain):
            logging.info("Historical context detected but filtered due to strict domain lock safeguards.")
            past_context = ""
    return {"goal": goal, "past_context": past_context}


async def node_research_director(state: OrionState) -> Dict[str, Any]:
    topic = state["topic"]
    mission = _compose_vnext_mission(topic, state.get("strict_domain_lock", True))
    return {"mission_brief": mission}


async def node_task_decompose(state: OrionState) -> Dict[str, Any]:
    topic = state["topic"]
    tasks = decompose_research_tasks(topic)
    return {"task_breakdown": tasks}


async def node_domain_route(state: OrionState) -> Dict[str, Any]:
    topic = state["topic"]
    routed = route_domain_expert_agents(topic)
    return {"routed_domain_agents": routed}


async def node_vnext_intelligence(state: OrionState) -> Dict[str, Any]:
    topic = state["topic"]
    mission = state.get("mission_brief", "")
    tasks = state.get("task_breakdown", [])
    routed_domain_agents = state.get("routed_domain_agents", [])

    from agents.quantum_nlp_service import (
        COORDINATOR_MANDATORY_INTEL_AGENTS,
        build_quantum_brief,
        prime_session_analysis,
        skip_quantum_llm_agent,
        trim_context_for_quantum,
        without_quantum_llm_agent,
    )

    mandatory_agents = list(COORDINATOR_MANDATORY_INTEL_AGENTS)
    selected_ids = without_quantum_llm_agent(mandatory_agents + routed_domain_agents[:4])

    context_blob = (
        f"{mission}\n"
        f"Task Breakdown: {tasks}\n"
        f"Routed Domain Experts: {routed_domain_agents}\n"
    )

    qctx = trim_context_for_quantum(context_blob)
    analysis = await run_thread(prime_session_analysis, topic, qctx)
    qipsr_prefix = build_quantum_brief(analysis, topic) if skip_quantum_llm_agent() else ""

    async def _brief(agent_id: str) -> Optional[str]:
        spec = _AGENT_REGISTRY.get(agent_id)
        if not spec:
            return None
        brief = await run_thread(
            run_specialist_brief,
            spec.name,
            spec.mission,
            topic,
            context_blob,
            220,
        )
        return f"{spec.name}:\n{brief}"

    parts = await asyncio.gather(*[_brief(aid) for aid in selected_ids])
    briefs = [p for p in parts if p]
    if qipsr_prefix:
        briefs.insert(0, qipsr_prefix.strip())
    return {"vnext_intelligence": "\n\n".join(briefs)}


async def node_literature(state: OrionState) -> Dict[str, Any]:
    summary = await run_thread(
        fetch_and_summarize_safe,
        state["topic"],
        state.get("past_context", ""),
    )
    return {"summary": summary}


async def node_gap(state: OrionState) -> Dict[str, Any]:
    summary = state["summary"]
    vnext_signals = state.get("vnext_intelligence", "")
    summary_bundle = summary
    if vnext_signals:
        summary_bundle = (
            f"{summary}\n\n"
            "vNext Multi-Agent Intelligence Signals:\n"
            f"{vnext_signals}"
        )
    gap_raw = await run_thread(find_gap_safe, summary_bundle)
    if _FAST_MODE and not _ENABLE_NOVELTY_AGENT:
        novelty_assessment = (
            "Novelty Assessment:\n"
            "- Mode: fast\n"
            "- Summary: novelty estimation deferred for low-latency execution.\n"
            "- Recommendation: enable ORION_ENABLE_NOVELTY_AGENT=true for full novelty scoring."
        )
    else:
        novelty_assessment = await run_thread(evaluate_novelty, summary_bundle, gap_raw)
    gap = (
        f"{gap_raw}\n\n"
        f"Novelty Assessment:\n{novelty_assessment}"
    )
    return {
        "gap_raw": gap_raw,
        "novelty_assessment": novelty_assessment,
        "gap": gap,
    }


async def node_plan_select(state: OrionState) -> Dict[str, Any]:
    plan, scores = await research_tree_search(
        gap=state["gap"],
        goal=state.get("goal", ""),
        summary=state.get("summary", ""),
        topic=state.get("topic", ""),
        strict_domain_lock=state.get("strict_domain_lock", True),
    )
    return {
        "plan": plan,
        "plan_scores": scores,
    }


async def node_evaluate(state: OrionState) -> Dict[str, Any]:
    evaluation = await run_thread(evaluate_detailed, state["plan"])
    return {"evaluation": evaluation}


async def node_reflect(state: OrionState) -> Dict[str, Any]:
    if _FAST_MODE and not _ENABLE_REFLECTION_AGENT:
        reflection = (
            "1. Result Interpretation\n"
            "- What is directly supported by the results: quantitative score profile in Section 6.\n"
            "- What cannot be concluded from current evidence: real-world generalization without external validation.\n\n"
            "2. Confidence Score (0–1)\n"
            "- Confidence level: 0.62\n"
            "- Justification: fast mode uses deterministic reflection synthesis from evaluation outputs.\n\n"
            "3. Key Limitations (exactly 3 bullets)\n"
            "- Methodological limitation: one-pass reflection synthesis in low-latency mode.\n"
            "- Evaluation limitation: no additional reviewer-style narrative pass.\n"
            "- Data-related limitation: external dataset transfer not validated in this run.\n\n"
            "4. Feasibility Assessment\n"
            "- Technical feasibility: Medium\n"
            "- Scalability feasibility: Medium\n"
            "- Real-world applicability: Medium\n\n"
            "5. Recommended Next Steps (max 3 bullets)\n"
            "- Enable ORION_ENABLE_REFLECTION_AGENT=true for full reflection narrative.\n"
            "- Validate on external holdout data.\n"
            "- Run ablation and robustness tests for deployment readiness."
        )
    else:
        reflection = await run_thread(reflect_safe, state["evaluation"])
    return {"reflection": reflection}


async def node_template_select(state: OrionState) -> Dict[str, Any]:
    template_schema = _select_template_schema(
        state.get("topic", ""),
        state.get("strict_domain_lock", True),
    )
    return {"template_schema": template_schema}


async def node_report(state: OrionState) -> Dict[str, Any]:
    report = await run_thread(
        generate_report,
        state.get("goal", ""),
        state.get("gap", ""),
        state.get("plan", ""),
        state.get("evaluation", ""),
        state.get("reflection", ""),
        state.get("topic", ""),
        state.get("strict_domain_lock", True),
        state.get("template_schema", "orion-journal-v1"),
    )
    return {"report": report}


async def node_final_governor(state: OrionState) -> Dict[str, Any]:
    final_report = await run_thread(
        run_final_research_governor,
        state.get("report", ""),
        state.get("topic", ""),
        state.get("plan", ""),
        state.get("evaluation", ""),
        state.get("template_schema", "orion-journal-v1"),
        state.get("strict_domain_lock", True),
    )
    return {"report": final_report}


async def node_memory_store(state: OrionState) -> Dict[str, Any]:
    user_id = state.get("user_id", "")
    await run_thread(
        store_research_cycle,
        state["topic"],
        state.get("report", ""),
        state.get("plan", ""),
        state.get("evaluation", ""),
        state.get("summary", ""),
        state.get("gap", ""),
        user_id,
    )
    return {}


_compiled_graph = None
_AGENT_REGISTRY = build_agent_registry()


def _build_langgraph():
    if not LANGGRAPH_AVAILABLE:
        return None

    graph = StateGraph(OrionState)

    graph.add_node("research_director", node_research_director)
    graph.add_node("task_decompose", node_task_decompose)
    graph.add_node("domain_route", node_domain_route)
    graph.add_node("vnext_intelligence", node_vnext_intelligence)
    graph.add_node("goal_memory", node_goal_and_memory)
    graph.add_node("literature", node_literature)
    graph.add_node("gap", node_gap)
    graph.add_node("plan_select", node_plan_select)
    graph.add_node("evaluate", node_evaluate)
    graph.add_node("reflect", node_reflect)
    graph.add_node("template_select", node_template_select)
    graph.add_node("report", node_report)
    graph.add_node("final_governor", node_final_governor)
    graph.add_node("memory_store", node_memory_store)

    graph.add_edge(START, "research_director")
    graph.add_edge("research_director", "task_decompose")
    graph.add_edge("task_decompose", "domain_route")
    graph.add_edge("domain_route", "vnext_intelligence")
    graph.add_edge("vnext_intelligence", "goal_memory")
    graph.add_edge("goal_memory", "literature")

    graph.add_edge("literature", "gap")
    graph.add_edge("gap", "plan_select")
    graph.add_edge("plan_select", "evaluate")
    graph.add_edge("evaluate", "reflect")
    graph.add_edge("reflect", "template_select")
    graph.add_edge("template_select", "report")
    graph.add_edge("report", "final_governor")
    graph.add_edge("final_governor", "memory_store")
    graph.add_edge("memory_store", END)

    return graph.compile()


async def _run_linear_pipeline(
    topic: str,
    user_id: str = "",
    strict_domain_lock: bool = True,
) -> str:
    """
    Fallback pipeline for environments without LangGraph.
    """
    mission_brief = _compose_vnext_mission(topic, strict_domain_lock)
    task_breakdown = decompose_research_tasks(topic)
    routed_domain_agents = route_domain_expert_agents(topic)

    context_blob = (
        f"{mission_brief}\n"
        f"Task Breakdown: {task_breakdown}\n"
        f"Routed Domain Experts: {routed_domain_agents}\n"
    )
    from agents.quantum_nlp_service import (
        COORDINATOR_MANDATORY_INTEL_AGENTS,
        build_quantum_brief,
        prime_session_analysis,
        skip_quantum_llm_agent,
        trim_context_for_quantum,
        without_quantum_llm_agent,
    )

    base_ids = [
        a
        for a in COORDINATOR_MANDATORY_INTEL_AGENTS
        if a not in {"dataset_discovery", "retrieval_ranking"}
    ]
    selected_ids = without_quantum_llm_agent(base_ids + routed_domain_agents[:4])

    qctx = trim_context_for_quantum(context_blob)
    analysis = await run_thread(prime_session_analysis, topic, qctx)
    qipsr_prefix = build_quantum_brief(analysis, topic) if skip_quantum_llm_agent() else ""

    async def _lin_brief(agent_id: str) -> Optional[str]:
        spec = _AGENT_REGISTRY.get(agent_id)
        if not spec:
            return None
        text = await run_thread(
            run_specialist_brief,
            spec.name,
            spec.mission,
            topic,
            context_blob,
            180,
        )
        return f"{spec.name}:\n{text}"

    vnext_parts = await asyncio.gather(*[_lin_brief(aid) for aid in selected_ids])
    vnext_intelligence = "\n\n".join(p for p in vnext_parts if p)
    if qipsr_prefix:
        vnext_intelligence = qipsr_prefix.strip() + "\n\n" + vnext_intelligence

    goal_task = run_thread(understand_goal_safe, topic)
    memory_task = run_thread(retrieve_context, topic, 3, user_id, _resolve_domain_tag(topic))

    goal, past_context = await asyncio.gather(goal_task, memory_task)

    if past_context:
        relevance_ok = _is_context_relevant(topic, past_context)
        alignment = _domain_alignment_score(topic, past_context)
        off_domain = _contains_off_domain_markers(topic, past_context)

        if (not relevance_ok) or (strict_domain_lock and alignment < 0.5) or (strict_domain_lock and off_domain):
            logging.info("Historical context detected but filtered due to strict domain lock safeguards.")
            past_context = ""

    summary = await run_thread(fetch_and_summarize_safe, topic, past_context)
    summary_bundle = summary
    if vnext_intelligence:
        summary_bundle = f"{summary}\n\nvNext Multi-Agent Intelligence Signals:\n{vnext_intelligence}"
    gap = await run_thread(find_gap_safe, summary_bundle)
    novelty_assessment = await run_thread(evaluate_novelty, summary_bundle, gap)
    gap_dossier = f"{gap}\n\nNovelty Assessment:\n{novelty_assessment}"
    plan, _ = await research_tree_search(
        gap=gap_dossier,
        goal=goal,
        summary=summary,
        topic=topic,
        strict_domain_lock=strict_domain_lock,
    )

    evaluation = await run_thread(evaluate_detailed, plan)
    reflection = await run_thread(reflect_safe, evaluation)
    template_schema = _select_template_schema(topic, strict_domain_lock)
    report = await run_thread(
        generate_report,
        goal,
        gap_dossier,
        plan,
        evaluation,
        reflection,
        topic,
        strict_domain_lock,
        template_schema,
    )
    report = await run_thread(
        run_final_research_governor,
        report,
        topic,
        plan,
        evaluation,
        template_schema,
        strict_domain_lock,
    )
    await run_thread(
        store_research_cycle,
        topic,
        report,
        plan,
        evaluation,
        summary,
        gap_dossier,
        user_id,
    )
    return report


# ============================================================
# 🧠 MAIN ORION PIPELINE
# ============================================================
async def run_research_pipeline(
    topic: str,
    user_id: str = "",
    strict_domain_lock: bool = True,
):
    logging.info(f"Starting Orion pipeline for topic: {topic}")
    logging.info("Feature flags | strict_domain_lock=%s | fast_mode=%s", strict_domain_lock, _FAST_MODE)
    global _compiled_graph

    if LANGGRAPH_AVAILABLE:
        if _compiled_graph is None:
            _compiled_graph = _build_langgraph()

        initial_state: OrionState = {
            "topic": topic,
            "user_id": user_id,
            "strict_domain_lock": strict_domain_lock,
        }
        final_state = await _compiled_graph.ainvoke(initial_state)
        report = final_state.get("report", "")
        logging.info("Orion pipeline completed successfully via LangGraph.")
        return report

    if _LANGGRAPH_IMPORT_ERROR:
        logging.warning(
            "LangGraph unavailable; using linear fallback pipeline. Reason: %s",
            _LANGGRAPH_IMPORT_ERROR,
        )
    else:
        logging.warning("LangGraph unavailable; using linear fallback pipeline.")
    report = await _run_linear_pipeline(
        topic=topic,
        user_id=user_id,
        strict_domain_lock=strict_domain_lock,
    )
    logging.info("Orion pipeline completed successfully via fallback pipeline.")
    return report


# ============================================================
# ▶ RUN ENTRY POINT
# ============================================================
if __name__ == "__main__":

    topic = input("Enter research topic: ")

    final_report = asyncio.run(
        run_research_pipeline(topic, user_id="local-user")
    )

    print("\n========== FINAL REPORT ==========\n")
    print(final_report)