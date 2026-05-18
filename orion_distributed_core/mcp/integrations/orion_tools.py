"""Register ORION scientific agents and pipelines as MCP tools."""

from __future__ import annotations

import asyncio
import logging
from typing import Any, Awaitable, Callable, Dict, List, Optional

from orion_distributed_core.mcp.protocol.mcp_types import MCPToolResult, MCPToolSchema

logger = logging.getLogger("orion.mcp.tools")

ToolHandler = Callable[[Dict[str, Any]], Awaitable[Dict[str, Any]]]


class OrionToolRegistry:
    def __init__(self) -> None:
        self._tools: Dict[str, MCPToolSchema] = {}
        self._handlers: Dict[str, ToolHandler] = {}

    def register(
        self,
        name: str,
        description: str,
        handler: ToolHandler,
        input_schema: Optional[Dict[str, Any]] = None,
    ) -> None:
        self._tools[name] = MCPToolSchema(
            name=name,
            description=description,
            inputSchema=input_schema
            or {
                "type": "object",
                "properties": {
                    "topic": {"type": "string", "description": "Research topic or query"},
                    "workflow_id": {"type": "string"},
                    "semantic_context": {"type": "object"},
                },
            },
        )
        self._handlers[name] = handler

    def list_tools(self) -> List[MCPToolSchema]:
        return list(self._tools.values())

    async def call(self, name: str, arguments: Dict[str, Any]) -> MCPToolResult:
        handler = self._handlers.get(name)
        if not handler:
            return MCPToolResult(
                content=[{"type": "text", "text": f"Unknown tool: {name}"}],
                isError=True,
            )
        try:
            result = await handler(arguments)
            import json

            text = json.dumps(result, default=str, ensure_ascii=False)[:120_000]
            return MCPToolResult(content=[{"type": "text", "text": text}], isError=False)
        except Exception as exc:
            logger.exception("MCP tool %s failed", name)
            return MCPToolResult(
                content=[{"type": "text", "text": f"Tool error: {exc}"}],
                isError=True,
            )


_registry: Optional[OrionToolRegistry] = None


def get_tool_registry() -> OrionToolRegistry:
    global _registry
    if _registry is None:
        _registry = OrionToolRegistry()
        _register_orion_defaults(_registry)
    return _registry


def _register_orion_defaults(reg: OrionToolRegistry) -> None:
    async def _gap(args: Dict[str, Any]) -> Dict[str, Any]:
        from agents.gap_agent import find_gap

        topic = str(args.get("topic", ""))
        return {"gap_dossier": find_gap(topic), "topic": topic}

    async def _planner(args: Dict[str, Any]) -> Dict[str, Any]:
        from agents.planner_agent import create_plan

        topic = str(args.get("topic", ""))
        plan = create_plan(str(args.get("planner_input", topic)), topic)
        return {"plan": plan, "topic": topic}

    async def _literature(args: Dict[str, Any]) -> Dict[str, Any]:
        from agents.literature_agent import fetch_and_summarize

        topic = str(args.get("topic", ""))
        memory = str(args.get("memory_context", ""))
        summary = await asyncio.to_thread(fetch_and_summarize, topic, memory, int(args.get("limit", 8)))
        return {"literature_summary": summary, "topic": topic}

    async def _qipsr(args: Dict[str, Any]) -> Dict[str, Any]:
        from agents.quantum_nlp_service import prime_session_analysis

        topic = str(args.get("topic", ""))
        ctx = str(args.get("context", ""))
        analysis = await asyncio.to_thread(prime_session_analysis, topic, ctx)
        return {"analysis": analysis, "topic": topic}

    async def _vnext_run(args: Dict[str, Any]) -> Dict[str, Any]:
        from orion_vnext_system import run_orion_vnext

        topic = str(args.get("topic", ""))
        result = await run_orion_vnext(
            topic=topic,
            user_id=str(args.get("user_id", "")),
            agent_mode=str(args.get("agent_mode", "hybrid")),
            constraints=str(args.get("constraints", "")),
            goals=str(args.get("goals", "")),
        )
        return {
            "workflow_id": (result.get("distributed") or {}).get("workflow_id"),
            "ranked_count": len(result.get("ranked_references") or []),
            "publication_readiness": result.get("publication_readiness"),
            "topic": topic,
        }

    async def _memory_retrieve(args: Dict[str, Any]) -> Dict[str, Any]:
        from memmory.vector_store import retrieve_context

        topic = str(args.get("topic", ""))
        ctx = await asyncio.to_thread(
            retrieve_context, topic, int(args.get("top_k", 3)), str(args.get("user_id", "")), None
        )
        return {"memory_context": ctx, "topic": topic}

    reg.register("orion.gap_discovery", "Scientific gap discovery for a research topic", _gap)
    reg.register("orion.research_planner", "Generate structured research plan", _planner)
    reg.register("orion.literature_retrieval", "Fetch and summarize literature evidence", _literature)
    reg.register("orion.qipsr_analysis", "Quantum-inspired probabilistic semantic reasoning", _qipsr)
    reg.register("orion.vnext_pipeline", "Full ORION vNext autonomous research pipeline", _vnext_run)
    reg.register("orion.memory_retrieve", "Retrieve semantic memory context for topic", _memory_retrieve)

    async def _swarm_start(args: Dict[str, Any]) -> Dict[str, Any]:
        from orion_distributed_core.swarm.coordinator import get_swarm_coordinator

        topic = str(args.get("topic", ""))
        coord = get_swarm_coordinator()
        wf = await coord.start_swarm_workflow(
            topic,
            ontology_lock=args.get("ontology_lock") or {},
            semantic_collapse=args.get("semantic_collapse") or {},
        )
        out = {"workflow_id": wf.workflow_id, "phase": wf.phase, "task_count": len(wf.task_ids)}
        if args.get("execute", True):
            out["execution"] = await coord.execute_swarm(wf.workflow_id)
        return out

    async def _swarm_decompose(args: Dict[str, Any]) -> Dict[str, Any]:
        from orion_distributed_core.swarm.decomposition import SwarmTaskDecomposer
        import uuid

        topic = str(args.get("topic", ""))
        wf_id = str(args.get("workflow_id") or f"swarm-{uuid.uuid4()}")
        tasks = SwarmTaskDecomposer().decompose(
            wf_id, topic, ontology_lock=args.get("ontology_lock") or {}
        )
        return {"workflow_id": wf_id, "tasks": [t.model_dump(mode="json") for t in tasks]}

    reg.register(
        "orion.swarm.execute",
        "Start hierarchical swarm workflow with optional full execution",
        _swarm_start,
    )
    reg.register(
        "orion.swarm.decompose",
        "Decompose research mission into distributed swarm subtasks",
        _swarm_decompose,
    )
    logger.info("Registered %s MCP tools", len(reg.list_tools()))
