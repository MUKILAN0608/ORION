"""HTTP JSON-RPC endpoint for ORION MCP server (Model Context Protocol)."""

from __future__ import annotations

from typing import Any, Dict, List

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse, StreamingResponse

from orion_distributed_core.config import get_config
from orion_distributed_core.mcp.protocol.server import get_mcp_server
from orion_distributed_core.mcp.routing.router import MCPMessageRouter

router = APIRouter(prefix="/api/mcp", tags=["mcp"])


@router.get("/")
async def mcp_info() -> Dict[str, Any]:
    cfg = get_config()
    server = get_mcp_server()
    return {
        "protocol": "mcp",
        "jsonrpc": "2.0",
        "server": cfg.mcp_server_name,
        "protocolVersion": cfg.mcp_protocol_version,
        "transport": "http+json",
        "tools_count": len(server._tools.list_tools()),
        "endpoints": {
            "rpc": "POST /api/mcp",
            "batch": "POST /api/mcp/batch",
            "tools": "GET /api/mcp/tools",
        },
    }


@router.get("/tools")
async def list_mcp_tools() -> Dict[str, Any]:
    server = get_mcp_server()
    tools = server._tools.list_tools()
    return {"tools": [t.model_dump() for t in tools]}


@router.post("")
async def mcp_jsonrpc(request: Request) -> JSONResponse:
    """Single JSON-RPC 2.0 MCP request."""
    body = await request.json()
    router_inst = MCPMessageRouter(server=get_mcp_server())
    if isinstance(body, list):
        results = []
        for item in body:
            results.append(await router_inst.route_jsonrpc(item))
        return JSONResponse(content=results)
    result = await router_inst.route_jsonrpc(body)
    return JSONResponse(content=result)


@router.post("/batch")
async def mcp_batch(payload: List[Dict[str, Any]]) -> JSONResponse:
    router_inst = MCPMessageRouter(server=get_mcp_server())
    out = [await router_inst.route_jsonrpc(item) for item in payload]
    return JSONResponse(content=out)


@router.post("/tools/{tool_name}/call")
async def call_tool_direct(tool_name: str, arguments: Dict[str, Any]) -> JSONResponse:
    router_inst = MCPMessageRouter(server=get_mcp_server())
    result = await router_inst.route_tool(tool_name, arguments)
    return JSONResponse(content=result)
