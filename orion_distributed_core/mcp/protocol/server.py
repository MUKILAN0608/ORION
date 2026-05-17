"""ORION MCP server — JSON-RPC 2.0 Model Context Protocol implementation."""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from orion_distributed_core.config import get_config
from orion_distributed_core.kafka.orchestration.event_bus import SemanticEventBus
from orion_distributed_core.mcp.integrations.orion_tools import get_tool_registry
from orion_distributed_core.mcp.orchestration.coordinator import MCPCoordinator
from orion_distributed_core.mcp.protocol.jsonrpc import (
    INTERNAL_ERROR,
    INVALID_PARAMS,
    METHOD_NOT_FOUND,
    JsonRpcError,
    JsonRpcRequest,
    JsonRpcResponse,
)
from orion_distributed_core.mcp.protocol.mcp_types import (
    MCPResourceSchema,
    MCPServerCapabilities,
    MCPToolSchema,
)

logger = logging.getLogger("orion.mcp.server")


class OrionMCPServer:
    """
    Real MCP server surface:
    - initialize / notifications
    - tools/list, tools/call
    - resources/list, resources/read
    - prompts/list
    """

    def __init__(self, coordinator: Optional[MCPCoordinator] = None):
        self._cfg = get_config()
        self._coordinator = coordinator or MCPCoordinator()
        self._tools = get_tool_registry()
        self._initialized = False
        self._client_info: Dict[str, Any] = {}

    @property
    def coordinator(self) -> MCPCoordinator:
        return self._coordinator

    async def handle(self, raw: Dict[str, Any]) -> JsonRpcResponse:
        try:
            req = JsonRpcRequest.model_validate(raw)
        except Exception as exc:
            return JsonRpcResponse(
                id=raw.get("id"),
                error=JsonRpcError(code=INVALID_PARAMS, message=str(exc)),
            )
        try:
            result = await self._dispatch(req)
            return JsonRpcResponse(id=req.id, result=result)
        except ValueError as exc:
            return JsonRpcResponse(id=req.id, error=JsonRpcError(code=INVALID_PARAMS, message=str(exc)))
        except Exception as exc:
            logger.exception("MCP internal error method=%s", req.method)
            return JsonRpcResponse(
                id=req.id,
                error=JsonRpcError(code=INTERNAL_ERROR, message=str(exc)),
            )

    async def _dispatch(self, req: JsonRpcRequest) -> Any:
        method = req.method
        params = req.params or {}

        if method == "initialize":
            return await self._initialize(params)
        if method == "notifications/initialized":
            self._initialized = True
            return {}
        if method == "tools/list":
            return {"tools": [t.model_dump() for t in self._tools.list_tools()]}
        if method == "tools/call":
            return await self._tools_call(params)
        if method == "resources/list":
            return {"resources": [r.model_dump() for r in self._resources_list()]}
        if method == "resources/read":
            return await self._resources_read(params)
        if method == "prompts/list":
            return {"prompts": self._prompts_list()}
        if method == "orion/workflow/start":
            return await self._workflow_start(params)
        if method == "orion/workflow/context":
            return self._coordinator.get_context(str(params.get("workflow_id", "")))
        raise ValueError(f"Method not found: {method}")

    async def _initialize(self, params: Dict[str, Any]) -> Dict[str, Any]:
        self._client_info = params.get("clientInfo") or {}
        self._initialized = True
        caps = MCPServerCapabilities()
        return {
            "protocolVersion": self._cfg.mcp_protocol_version,
            "capabilities": caps.model_dump(),
            "serverInfo": {
                "name": self._cfg.mcp_server_name,
                "version": "1.0.0",
            },
        }

    async def _tools_call(self, params: Dict[str, Any]) -> Dict[str, Any]:
        name = str(params.get("name", ""))
        arguments = dict(params.get("arguments") or {})
        wf_id = arguments.get("workflow_id")
        if not wf_id:
            wf = self._coordinator.start_workflow(str(arguments.get("topic", "mcp-tool")))
            await self._coordinator.emit_workflow_start(wf)
            arguments["workflow_id"] = wf.workflow_id
            wf_id = wf.workflow_id

        result = await self._tools.call(name, arguments)
        await SemanticEventBus.get().emit(
            "agent.output",
            str(wf_id),
            semantic_context={"mcp_tool": name},
            payload={"arguments_keys": list(arguments.keys())[:20]},
        )
        return result.model_dump()

    def _resources_list(self) -> List[MCPResourceSchema]:
        return [
            MCPResourceSchema(
                uri="orion://memory/recent",
                name="Recent Research Memory",
                description="Latest stored research cycles from vector memory",
            ),
            MCPResourceSchema(
                uri="orion://kafka/topics",
                name="Kafka Topic Catalog",
                description="ORION semantic event topic list",
            ),
            MCPResourceSchema(
                uri="orion://workflows/active",
                name="Active MCP Workflows",
                description="In-flight orchestration workflows",
            ),
        ]

    async def _resources_read(self, params: Dict[str, Any]) -> Dict[str, Any]:
        uri = str(params.get("uri", ""))
        if uri == "orion://kafka/topics":
            cfg = get_config()
            text = "\n".join(cfg.topics)
            return {"contents": [{"uri": uri, "mimeType": "text/plain", "text": text}]}
        if uri == "orion://workflows/active":
            import json

            wf = {k: v.model_dump(mode="json") for k, v in self._coordinator.list_active_workflows().items()}
            return {"contents": [{"uri": uri, "mimeType": "application/json", "text": json.dumps(wf, default=str)}]}
        if uri.startswith("orion://memory/"):
            return {
                "contents": [
                    {
                        "uri": uri,
                        "mimeType": "text/plain",
                        "text": "Use tool orion.memory_retrieve with a topic argument.",
                    }
                ]
            }
        raise ValueError(f"Unknown resource: {uri}")

    def _prompts_list(self) -> List[Dict[str, Any]]:
        return [
            {
                "name": "scientific_gap_analysis",
                "description": "Structured gap discovery for a research mission",
                "arguments": [{"name": "topic", "required": True}],
            },
            {
                "name": "full_vnext_research",
                "description": "Run complete ORION vNext pipeline",
                "arguments": [{"name": "topic", "required": True}],
            },
        ]

    async def _workflow_start(self, params: Dict[str, Any]) -> Dict[str, Any]:
        topic = str(params.get("topic", ""))
        if not topic:
            raise ValueError("topic required")
        wf = self._coordinator.start_workflow(topic, parent_id=params.get("parent_workflow_id"))
        await self._coordinator.emit_workflow_start(wf)
        return {"workflow_id": wf.workflow_id, "phase": wf.phase.value}


_server: Optional[OrionMCPServer] = None


def get_mcp_server() -> OrionMCPServer:
    global _server
    if _server is None:
        from orion_distributed_core.mcp.agents.registry import register_default_agents

        coord = MCPCoordinator()
        register_default_agents(coord)
        _server = OrionMCPServer(coord)
    return _server
