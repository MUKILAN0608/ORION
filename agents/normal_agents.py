from __future__ import annotations

from typing import Callable, Dict

from agents.evaluation_agent import evaluate_detailed
from agents.gap_agent import evaluate_novelty, find_gap
from agents.goal_agent import understand_goal
from agents.literature_agent import fetch_and_summarize
from agents.planner_agent import create_plan
from agents.reflection_agent import reflect


NORMAL_AGENT_HANDLERS: Dict[str, Callable[..., str]] = {
    "goal_agent": understand_goal,
    "literature_agent": fetch_and_summarize,
    "gap_agent": find_gap,
    "novelty_agent": evaluate_novelty,
    "planner_agent": create_plan,
    "evaluation_agent": lambda text: str(evaluate_detailed(text)),
    "reflection_agent": lambda payload: reflect(payload),
}


def list_normal_agents():
    return list(NORMAL_AGENT_HANDLERS.keys())


def run_normal_agent(agent_name: str, topic: str, context: str = "") -> str:
    handler = NORMAL_AGENT_HANDLERS.get(agent_name)
    if handler is None:
        return f"Normal agent '{agent_name}' unavailable."
    try:
        if agent_name == "literature_agent":
            return str(handler(topic, context, 5))
        if agent_name == "novelty_agent":
            return str(handler(context, topic))
        if agent_name in {"gap_agent", "planner_agent", "evaluation_agent", "reflection_agent"}:
            payload = context if context else topic
            return str(handler(payload))
        return str(handler(topic))
    except Exception as exc:
        return f"Normal agent '{agent_name}' fallback: {exc}"
