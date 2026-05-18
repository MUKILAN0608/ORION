"""FastAPI routes for ORION distributed MCP + streaming."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from pydantic import BaseModel, Field

from orion_distributed_core.config import get_config
from orion_distributed_core.kafka.orchestration.event_bus import SemanticEventBus
from orion_distributed_core.mcp.agents.registry import register_default_agents
from orion_distributed_core.mcp.orchestration.coordinator import MCPCoordinator
from orion_distributed_core.mcp.streaming.websocket_hub import WorkflowStreamHub
from orion_distributed_core.telemetry.tracing import init_tracing

router = APIRouter(prefix="/api/distributed", tags=["distributed"])

_init_tracing_done = False


def _ensure_init() -> None:
    global _init_tracing_done
    if not _init_tracing_done:
        init_tracing()
        _init_tracing_done = True


class WorkflowStartRequest(BaseModel):
    topic: str
    parent_workflow_id: Optional[str] = None


class AgentInvokeRequest(BaseModel):
    workflow_id: str
    agent_id: str
    semantic_context: Dict[str, Any] = Field(default_factory=dict)
    uncertainty: float = 0.0


@router.get("/health")
async def distributed_health() -> Dict[str, Any]:
    from orion_distributed_core.mcp.protocol.server import get_mcp_server

    cfg = get_config()
    bus = SemanticEventBus.get()
    backend = "memory"
    if cfg.kafka_use_kafka:
        backend = "aiokafka" if cfg.kafka_prefer_aiokafka else "kafka-python"
    mcp_tools = 0
    try:
        mcp_tools = len(get_mcp_server()._tools.list_tools())
    except Exception:
        pass
    swarm_agents = 0
    try:
        from orion_distributed_core.swarm.registry import get_swarm_registry

        swarm_agents = len(get_swarm_registry().list_agents())
    except Exception:
        pass
    out: Dict[str, Any] = {
        "status": "ok",
        "distributed_enabled": cfg.enabled,
        "swarm_enabled": getattr(cfg, "swarm_enabled", False),
        "swarm_agents": swarm_agents,
        "kafka_real": cfg.kafka_use_kafka,
        "kafka_backend": backend,
        "kafka_bootstrap": cfg.kafka_bootstrap if cfg.kafka_use_kafka else None,
        "kafka_consume_topics": cfg.kafka_consume_topics,
        "mcp_server": cfg.enable_mcp_server,
        "mcp_tools": mcp_tools,
        "mcp_protocol": cfg.mcp_protocol_version,
        "topics": cfg.topics,
        "dlq_size": len(bus.dlq_snapshot()),
    }
    try:
        from orion_semantic_memory.config import get_semantic_memory_config as _sm_cfg
        from orion_semantic_memory.integration import get_semantic_memory_engine as _sm_eng

        sm_cfg = _sm_cfg()
        out["semantic_memory"] = {
            "enabled": sm_cfg.enabled,
            "schema_version": sm_cfg.schema_version,
        }
        eng = _sm_eng()
        if eng is not None and sm_cfg.enabled:
            out["semantic_memory"]["health"] = await eng.health_check()
    except Exception:
        out["semantic_memory"] = {"enabled": False, "note": "unavailable"}
    return out


@router.post("/workflows/start")
async def start_workflow(body: WorkflowStartRequest) -> Dict[str, Any]:
    _ensure_init()
    coord = MCPCoordinator()
    register_default_agents(coord)
    wf = coord.start_workflow(body.topic, parent_id=body.parent_workflow_id)
    await coord.emit_workflow_start(wf)
    return {"workflow_id": wf.workflow_id, "phase": wf.phase.value, "topic": wf.topic}


@router.post("/agents/invoke")
async def invoke_agent(body: AgentInvokeRequest) -> Dict[str, Any]:
    _ensure_init()
    coord = MCPCoordinator()
    register_default_agents(coord)
    msg = await coord.run_agent(
        body.workflow_id,
        body.agent_id,
        body.semantic_context,
        uncertainty=body.uncertainty,
    )
    return msg.model_dump(mode="json")


@router.get("/workflows/{workflow_id}/events")
async def replay_workflow_events(workflow_id: str, limit: int = 50) -> Dict[str, Any]:
    coord = MCPCoordinator()
    events = coord.replay_workflow_events(workflow_id)
    return {
        "workflow_id": workflow_id,
        "count": len(events),
        "events": [e.model_dump(mode="json") for e in events[:limit]],
    }


@router.get("/dlq")
async def dlq_snapshot() -> Dict[str, Any]:
    bus = SemanticEventBus.get()
    items = bus.dlq_snapshot()
    return {"count": len(items), "events": [e.model_dump(mode="json") for e in items[-50:]]}


@router.websocket("/ws/{workflow_id}")
async def workflow_websocket(websocket: WebSocket, workflow_id: str) -> None:
    hub = WorkflowStreamHub.get()
    await hub.connect(websocket, workflow_id)
    try:
        while True:
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_text('{"type":"pong"}')
    except WebSocketDisconnect:
        await hub.disconnect(websocket)
