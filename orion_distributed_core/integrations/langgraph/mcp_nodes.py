"""MCP-native LangGraph node stubs for distributed orchestration."""

from __future__ import annotations

from typing import Any, Dict

from orion_distributed_core.integrations.langgraph.bridge import wrap_langgraph_node
from orion_distributed_core.mcp.orchestration.coordinator import MCPCoordinator


async def mcp_emit_state_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """Pass-through node that syncs semantic snapshot to MCP coordinator."""
    wf_id = str(state.get("workflow_id", "unknown"))
    coord = MCPCoordinator()
    await coord.bus.emit(
        "semantic.transition",
        wf_id,
        semantic_context={
            "semantic_state": state.get("semantic_state"),
            "convergence": state.get("convergence"),
        },
        uncertainty=float((state.get("convergence") or {}).get("uncertainty", 0.3)),
    )
    return state


# Pre-wrapped exports for graph builders
mcp_emit_state_node_wrapped = wrap_langgraph_node(mcp_emit_state_node, node_id="mcp_emit_state")
