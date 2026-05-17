"""Register existing ORION agents with MCP contracts."""

from __future__ import annotations

import logging
from typing import Any, Dict

from orion_distributed_core.mcp.orchestration.contracts import CallableAgentContract
from orion_distributed_core.mcp.orchestration.coordinator import MCPCoordinator

logger = logging.getLogger("orion.mcp.agents.registry")


def _wrap_gap_agent(payload: Dict[str, Any]) -> Dict[str, Any]:
    from agents.gap_agent import find_gap

    topic = str(payload.get("topic", payload.get("semantic_context", {}).get("topic", "")))
    text = find_gap(topic)
    return {
        "semantic_context": {"gap_dossier": text},
        "uncertainty": 0.35,
        "metadata": {"agent": "gap"},
    }


def _wrap_planner(payload: Dict[str, Any]) -> Dict[str, Any]:
    from agents.planner_agent import create_plan

    ctx = payload.get("semantic_context", {})
    topic = str(payload.get("topic", ctx.get("topic", "")))
    plan = create_plan(str(ctx.get("planner_input", topic)), topic)
    return {"semantic_context": {"plan": plan}, "uncertainty": 0.3}


def register_default_agents(coordinator: MCPCoordinator) -> None:
    """Register thin wrappers — does not modify original agent modules."""
    coordinator.register_agent(CallableAgentContract("gap_agent", _wrap_gap_agent))
    coordinator.register_agent(CallableAgentContract("planner_agent", _wrap_planner))
    logger.info("MCP agent registry: gap_agent, planner_agent")
