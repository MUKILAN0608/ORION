"""MCP message router — semantic messages ↔ tools ↔ Kafka."""

from __future__ import annotations

import logging
from typing import Any, Dict, Optional

from orion_distributed_core.kafka.orchestration.event_bus import SemanticEventBus
from orion_distributed_core.mcp.orchestration.coordinator import MCPCoordinator
from orion_distributed_core.mcp.protocol.schemas import SemanticMessage
from orion_distributed_core.mcp.protocol.server import OrionMCPServer

logger = logging.getLogger("orion.mcp.router")


class MCPMessageRouter:
    """Route semantic messages through MCP coordinator and event bus."""

    def __init__(
        self,
        coordinator: Optional[MCPCoordinator] = None,
        server: Optional[OrionMCPServer] = None,
    ):
        self.coordinator = coordinator or MCPCoordinator()
        self.server = server or OrionMCPServer(self.coordinator)
        self.bus = SemanticEventBus.get()

    async def route_message(self, message: SemanticMessage) -> SemanticMessage:
        """Agent-style routing via coordinator."""
        return await self.coordinator.run_agent(
            message.workflow_id,
            message.agent_id,
            message.semantic_context,
            uncertainty=message.uncertainty,
        )

    async def route_jsonrpc(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """JSON-RPC MCP request."""
        resp = await self.server.handle(payload)
        return resp.model_dump(exclude_none=True)

    async def route_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        return await self.server.handle(
            {
                "jsonrpc": "2.0",
                "id": "route-tool",
                "method": "tools/call",
                "params": {"name": tool_name, "arguments": arguments},
            }
        )
