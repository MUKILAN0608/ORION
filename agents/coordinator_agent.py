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
import time
from typing import Any, Dict, List, Optional, TypedDict

# ---------------- AGENTS ----------------
from agents.goal_agent import understand_goal
from agents.literature_agent import fetch_and_summarize
from agents.gap_agent import find_gap
from agents.planner_agent import create_plan
from agents.evaluation_agent import evaluate
from agents.reflection_agent import reflect

from workflows.n8n_client import send_to_n8n
from report.report_generator import generate_report

try:
    langgraph_graph = importlib.import_module("langgraph.graph")
    StateGraph = getattr(langgraph_graph, "StateGraph", None)
    START = getattr(langgraph_graph, "START", None)
    END = getattr(langgraph_graph, "END", None)
    LANGGRAPH_AVAILABLE = all([StateGraph, START is not None, END is not None])
except Exception:
    StateGraph = None
    START = None
    END = None
    LANGGRAPH_AVAILABLE = False

# Optional memory integration (graceful fallback if unavailable)
try:
    from memmory.vector_store import store_research_cycle, retrieve_context
except Exception:
    # Fallback implementations if memory module can't load
    def store_research_cycle(topic, report, plan, evaluation):
        pass  # No-op for fast testing
    
    def retrieve_context(topic):
        return ""  # Return empty context


# ---------------- LOGGING ----------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)


class OrionState(TypedDict, total=False):
    topic: str
    use_n8n: bool
    goal: str
    past_context: str
    summary: str
    gap: str
    plan: str
    plan_scores: List[float]
    workflow_result: str
    evaluation: Any
    reflection: str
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


# ============================================================
# 🌌 QUANTUM-INSPIRED RESEARCH TREE SEARCH
# ============================================================
async def research_tree_search(gap, branches=3):
    """
    Explore multiple research hypotheses in parallel
    and select the best plan.
    """

    logging.info("Running quantum-inspired research tree search...")

    hypotheses = [
        f"{gap} | hypothesis_variant_{i}"
        for i in range(branches)
    ]

    # Create plans in parallel (superposition)
    plans = await asyncio.gather(*[
        run_thread(create_plan_safe, h)
        for h in hypotheses
    ])

    # Evaluate each plan
    scores = await asyncio.gather(*[
        run_thread(evaluate_safe, p)
        for p in plans
    ])

    best_index = scores.index(max(scores))

    logging.info(f"Best hypothesis selected: {best_index}")

    return plans[best_index], scores


# ============================================================
# 🧩 LANGGRAPH NODES
# ============================================================
async def node_goal(state: OrionState) -> Dict[str, Any]:
    topic = state["topic"]
    goal = await run_thread(understand_goal_safe, topic)
    return {"goal": goal}


async def node_memory_retrieve(state: OrionState) -> Dict[str, Any]:
    topic = state["topic"]
    past_context = await run_thread(retrieve_context, topic)
    return {"past_context": past_context}


async def node_literature(state: OrionState) -> Dict[str, Any]:
    summary = await run_thread(
        fetch_and_summarize_safe,
        state["topic"],
        state.get("past_context", ""),
    )
    return {"summary": summary}


async def node_gap(state: OrionState) -> Dict[str, Any]:
    gap = await run_thread(find_gap_safe, state["summary"])
    return {"gap": gap}


async def node_plan_select(state: OrionState) -> Dict[str, Any]:
    plan, scores = await research_tree_search(state["gap"])
    return {
        "plan": plan,
        "plan_scores": scores,
    }


def route_after_plan(state: OrionState) -> str:
    return "n8n_exec" if state.get("use_n8n", True) else "evaluate"


async def node_n8n_exec(state: OrionState) -> Dict[str, Any]:
    workflow_result = await run_thread(send_to_n8n, state["plan"])

    if "Error" in str(workflow_result):
        logging.warning(f"n8n workflow warning: {workflow_result}")
    else:
        logging.info(f"n8n workflow executed: {str(workflow_result)[:100]}")

    return {"workflow_result": str(workflow_result)}


async def node_evaluate(state: OrionState) -> Dict[str, Any]:
    evaluation = await run_thread(evaluate_safe, state["plan"])
    return {"evaluation": evaluation}


async def node_reflect(state: OrionState) -> Dict[str, Any]:
    reflection = await run_thread(reflect_safe, state["evaluation"])
    return {"reflection": reflection}


async def node_report(state: OrionState) -> Dict[str, Any]:
    report = await run_thread(
        generate_report,
        state.get("goal", ""),
        state.get("gap", ""),
        state.get("plan", ""),
        state.get("evaluation", ""),
        state.get("reflection", ""),
    )
    return {"report": report}


async def node_memory_store(state: OrionState) -> Dict[str, Any]:
    await run_thread(
        store_research_cycle,
        state["topic"],
        state.get("report", ""),
        state.get("plan", ""),
        state.get("evaluation", ""),
    )
    return {}


_compiled_graph = None


def _build_langgraph():
    if not LANGGRAPH_AVAILABLE:
        return None

    graph = StateGraph(OrionState)

    graph.add_node("goal", node_goal)
    graph.add_node("memory_retrieve", node_memory_retrieve)
    graph.add_node("literature", node_literature)
    graph.add_node("gap", node_gap)
    graph.add_node("plan_select", node_plan_select)
    graph.add_node("n8n_exec", node_n8n_exec)
    graph.add_node("evaluate", node_evaluate)
    graph.add_node("reflect", node_reflect)
    graph.add_node("report", node_report)
    graph.add_node("memory_store", node_memory_store)

    graph.add_edge(START, "goal")
    graph.add_edge(START, "memory_retrieve")

    graph.add_edge("goal", "literature")
    graph.add_edge("memory_retrieve", "literature")

    graph.add_edge("literature", "gap")
    graph.add_edge("gap", "plan_select")

    graph.add_conditional_edges(
        "plan_select",
        route_after_plan,
        {
            "n8n_exec": "n8n_exec",
            "evaluate": "evaluate",
        },
    )

    graph.add_edge("n8n_exec", "evaluate")
    graph.add_edge("evaluate", "reflect")
    graph.add_edge("reflect", "report")
    graph.add_edge("report", "memory_store")
    graph.add_edge("memory_store", END)

    return graph.compile()


async def _run_linear_pipeline(topic: str, use_n8n: bool = True) -> str:
    """
    Fallback pipeline for environments without LangGraph.
    """
    goal_task = run_thread(understand_goal_safe, topic)
    memory_task = run_thread(retrieve_context, topic)

    goal, past_context = await asyncio.gather(goal_task, memory_task)

    summary = await run_thread(fetch_and_summarize_safe, topic, past_context)
    gap = await run_thread(find_gap_safe, summary)
    plan, _ = await research_tree_search(gap)

    if use_n8n:
        workflow_result = await run_thread(send_to_n8n, plan)
        if "Error" in str(workflow_result):
            logging.warning(f"n8n workflow warning: {workflow_result}")
    else:
        logging.info("n8n execution disabled for this run")

    evaluation = await run_thread(evaluate_safe, plan)
    reflection = await run_thread(reflect_safe, evaluation)
    report = await run_thread(generate_report, goal, gap, plan, evaluation, reflection)
    await run_thread(store_research_cycle, topic, report, plan, evaluation)
    return report


# ============================================================
# 🧠 MAIN ORION PIPELINE
# ============================================================
async def run_research_pipeline(topic: str, use_n8n: bool = True):
    logging.info(f"Starting Orion pipeline for topic: {topic}")
    global _compiled_graph

    if LANGGRAPH_AVAILABLE:
        if _compiled_graph is None:
            _compiled_graph = _build_langgraph()

        initial_state: OrionState = {
            "topic": topic,
            "use_n8n": use_n8n,
        }
        final_state = await _compiled_graph.ainvoke(initial_state)
        report = final_state.get("report", "")
        logging.info("Orion pipeline completed successfully via LangGraph.")
        return report

    logging.warning("LangGraph unavailable; using linear fallback pipeline.")
    report = await _run_linear_pipeline(topic=topic, use_n8n=use_n8n)
    logging.info("Orion pipeline completed successfully via fallback pipeline.")
    return report


# ============================================================
# ▶ RUN ENTRY POINT
# ============================================================
if __name__ == "__main__":

    topic = input("Enter research topic: ")

    final_report = asyncio.run(
        run_research_pipeline(topic)
    )

    print("\n========== FINAL REPORT ==========\n")
    print(final_report)