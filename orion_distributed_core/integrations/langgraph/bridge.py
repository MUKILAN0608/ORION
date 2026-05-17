"""LangGraph ↔ MCP bridge — extend graphs without replacing orchestration."""

from __future__ import annotations

import logging
from typing import Any, Callable, Dict, Optional

from orion_distributed_core.kafka.orchestration.event_bus import SemanticEventBus
from orion_distributed_core.mcp.orchestration.coordinator import MCPCoordinator

logger = logging.getLogger("orion.integrations.langgraph")


def wrap_langgraph_node(
    node_fn: Callable[[Dict[str, Any]], Any],
    *,
    node_id: str,
    workflow_id_key: str = "workflow_id",
) -> Callable[[Dict[str, Any]], Any]:
    """
    Wrap a LangGraph node to emit MCP semantic events before/after execution.
    Supports sync and async node functions.
    """

    async def _async_wrapped(state: Dict[str, Any]) -> Dict[str, Any]:
        bus = SemanticEventBus.get()
        wf_id = str(state.get(workflow_id_key) or state.get("workflow_id") or "langgraph-default")
        await bus.emit(
            "semantic.transition",
            wf_id,
            semantic_context={"node": node_id, "phase": "enter"},
            payload={"state_keys": list(state.keys())[:20]},
            execution_trace=[f"langgraph:{node_id}:enter"],
        )
        import asyncio
        import inspect

        if inspect.iscoroutinefunction(node_fn):
            out = await node_fn(state)
        else:
            out = await asyncio.to_thread(node_fn, state)
        if not isinstance(out, dict):
            out = state
        await bus.emit(
            "semantic.transition",
            wf_id,
            semantic_context={"node": node_id, "phase": "exit"},
            payload={"output_keys": list(out.keys())[:20]},
            execution_trace=[f"langgraph:{node_id}:exit"],
        )
        return out

    def _sync_wrapped(state: Dict[str, Any]) -> Dict[str, Any]:
        import asyncio

        return asyncio.run(_async_wrapped(state))

    import inspect

    if inspect.iscoroutinefunction(node_fn):
        return _async_wrapped
    return _sync_wrapped


def attach_mcp_to_qipsr_graph() -> bool:
    """Optionally patch QIPSR LangGraph nodes with MCP wrappers (idempotent)."""
    try:
        from semantic_engine.langgraph import nodes as qnodes

        for name in (
            "node_semantic_reasoning",
            "node_semantic_dependency",
            "node_semantic_convergence",
            "node_topology_reasoning",
            "node_probabilistic_retrieval",
        ):
            fn = getattr(qnodes, name, None)
            if fn and not getattr(fn, "_mcp_wrapped", False):
                wrapped = wrap_langgraph_node(fn, node_id=name)
                wrapped._mcp_wrapped = True  # type: ignore[attr-defined]
                setattr(qnodes, name, wrapped)
        logger.info("MCP wrappers attached to QIPSR LangGraph nodes")
        return True
    except Exception as exc:
        logger.warning("Could not attach MCP to QIPSR graph: %s", exc)
        return False


async def run_langgraph_with_mcp(
    graph_invoke: Callable[..., Any],
    initial_state: Dict[str, Any],
    *,
    topic: str = "",
    coordinator: Optional[MCPCoordinator] = None,
) -> Dict[str, Any]:
    """Run existing LangGraph invoke under MCP workflow contract."""
    coord = coordinator or MCPCoordinator()
    wf = coord.start_workflow(topic or str(initial_state.get("query", "qipsr")))
    initial_state = {**initial_state, "workflow_id": wf.workflow_id}
    await coord.emit_workflow_start(wf)
    try:
        import asyncio
        import inspect

        if inspect.iscoroutinefunction(graph_invoke):
            result = await graph_invoke(initial_state)
        else:
            result = await asyncio.to_thread(graph_invoke, initial_state)
        await coord.complete_workflow(wf.workflow_id, status="completed")
        if isinstance(result, dict):
            result["workflow_id"] = wf.workflow_id
            result["mcp_context"] = coord.get_context(wf.workflow_id)
        return result if isinstance(result, dict) else {"result": result, "workflow_id": wf.workflow_id}
    except Exception:
        await coord.complete_workflow(wf.workflow_id, status="failed")
        raise
