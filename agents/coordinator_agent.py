"""
ORION — Autonomous Research Scientist Coordinator
Features:
✔ Async Parallel Agents
✔ Retry / Self-Healing Execution
✔ Quantum-Inspired Research Tree Search
✔ Memory Integration
✔ Logging + Observability
"""

import asyncio
import logging
import random
import time

# ---------------- AGENTS ----------------
from agents.goal_agent import understand_goal
from agents.literature_agent import fetch_and_summarize
from agents.gap_agent import find_gap
from agents.planner_agent import create_plan
from agents.evaluation_agent import evaluate
from agents.reflection_agent import reflect

from workflows.n8n_client import send_to_n8n
from report.report_generator import generate_report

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
# 🧠 MAIN ORION PIPELINE
# ============================================================
async def run_research_pipeline(topic: str):

    logging.info(f"Starting Orion pipeline for topic: {topic}")

    # ---------------- PARALLEL START ----------------
    goal_task = run_thread(understand_goal_safe, topic)
    memory_task = run_thread(retrieve_context, topic)

    goal, past_context = await asyncio.gather(
        goal_task,
        memory_task
    )

    # ---------------- LITERATURE ----------------
    summary = await run_thread(
        fetch_and_summarize_safe,
        topic,
        past_context
    )

    # ---------------- GAP ANALYSIS ----------------
    gap = await run_thread(find_gap_safe, summary)

    # ---------------- TREE SEARCH (NOVEL PART) ----------------
    plan, scores = await research_tree_search(gap)

    # ---------------- EXECUTION ----------------
    workflow_result = await run_thread(send_to_n8n, plan)
    
    if "Error" in str(workflow_result):
        logging.warning(f"n8n workflow warning: {workflow_result}")
    else:
        logging.info(f"n8n workflow executed: {workflow_result[:100]}")

    # ---------------- FINAL EVALUATION ----------------
    evaluation = await run_thread(evaluate_safe, plan)

    # ---------------- REFLECTION ----------------
    reflection = await run_thread(reflect_safe, evaluation)

    # ---------------- REPORT ----------------
    report = await run_thread(
        generate_report,
        goal,
        gap,
        plan,
        evaluation,
        reflection
    )

    # ---------------- MEMORY STORE ----------------
    await run_thread(store_research_cycle, topic, report, plan, evaluation)

    logging.info("Orion pipeline completed successfully.")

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