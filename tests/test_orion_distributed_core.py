"""Tests for real Kafka bus + MCP JSON-RPC server."""

from __future__ import annotations

import os

import pytest

os.environ["ORION_KAFKA_ENABLED"] = "false"
os.environ["ORION_DISTRIBUTED_ENABLED"] = "true"


@pytest.mark.asyncio
async def test_mcp_initialize_and_tools_list():
    from orion_distributed_core.mcp.protocol.server import get_mcp_server

    server = get_mcp_server()
    init = await server.handle(
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {"protocolVersion": "2024-11-05", "clientInfo": {"name": "pytest"}},
        }
    )
    assert init.result is not None
    assert init.result["serverInfo"]["name"]

    tools = await server.handle({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    names = {t["name"] for t in tools.result["tools"]}
    assert "orion.gap_discovery" in names
    assert "orion.vnext_pipeline" in names


@pytest.mark.asyncio
async def test_mcp_tools_call_gap():
    from orion_distributed_core.mcp.protocol.server import get_mcp_server

    server = get_mcp_server()
    resp = await server.handle(
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": "orion.gap_discovery",
                "arguments": {"topic": "biometric attendance systems"},
            },
        }
    )
    assert resp.error is None
    assert resp.result is not None
    assert resp.result.get("isError") is False


@pytest.mark.asyncio
async def test_kafka_bus_emit_replay():
    from orion_distributed_core.kafka.orchestration.event_bus import SemanticEventBus
    from orion_distributed_core.kafka.event_routing.topics import TELEMETRY

    bus = SemanticEventBus()
    await bus.start()
    ev = await bus.emit("telemetry", "wf-1", payload={"stage": "test"}, topic=TELEMETRY)
    replay = bus.replay(TELEMETRY, 10)
    assert any(e.event_id == ev.event_id for e in replay)


@pytest.mark.asyncio
async def test_mcp_resources_list():
    from orion_distributed_core.mcp.protocol.server import get_mcp_server

    server = get_mcp_server()
    resp = await server.handle({"jsonrpc": "2.0", "id": 4, "method": "resources/list"})
    uris = {r["uri"] for r in resp.result["resources"]}
    assert "orion://kafka/topics" in uris
