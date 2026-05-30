"""Startup hooks for distributed ORION (real Kafka + MCP server)."""

from __future__ import annotations

import asyncio
import logging
from typing import Optional

from orion_distributed_core.config import get_config
from orion_distributed_core.integrations.langgraph.bridge import attach_mcp_to_qipsr_graph
from orion_distributed_core.integrations.swarm_bridge import attach_swarm_to_qipsr_graph
from orion_distributed_core.kafka.consumers.workflow_consumer import WorkflowEventConsumer
from orion_distributed_core.kafka.orchestration.event_bus import SemanticEventBus
from orion_distributed_core.mcp.agents.registry import register_default_agents
from orion_distributed_core.mcp.orchestration.coordinator import MCPCoordinator
from orion_distributed_core.mcp.protocol.server import get_mcp_server
from orion_distributed_core.mcp.streaming.websocket_hub import WorkflowStreamHub
from orion_distributed_core.telemetry.tracing import init_tracing

logger = logging.getLogger("orion.distributed.bootstrap")

_consumer: Optional[WorkflowEventConsumer] = None
_consumer_task: Optional[asyncio.Task] = None


def _quiet_kafka_client_logs() -> None:
    """Reduce kafka-python coordinator noise during long pipeline runs."""
    for name in ("kafka", "kafka.conn", "kafka.coordinator", "kafka.consumer"):
        logging.getLogger(name).setLevel(logging.WARNING)


async def startup_distributed() -> None:
    """Idempotent distributed layer initialization."""
    cfg = get_config()
    if not cfg.enabled:
        logger.info("ORION distributed layer disabled (ORION_DISTRIBUTED_ENABLED=false)")
        return

    _quiet_kafka_client_logs()
    init_tracing()
    bus = SemanticEventBus.get()
    await bus.start()

    coord = MCPCoordinator(bus=bus)
    register_default_agents(coord)
    attach_mcp_to_qipsr_graph()
    if cfg.swarm_enabled:
        attach_swarm_to_qipsr_graph()
        from orion_distributed_core.swarm.registry import get_swarm_registry

        get_swarm_registry()
        logger.info("ORION swarm intelligence layer ready")

    if cfg.enable_mcp_server:
        mcp = get_mcp_server()
        logger.info("MCP server ready: %s tools", len(mcp._tools.list_tools()))

    hub = WorkflowStreamHub.get()

    async def _ws_bridge(event) -> None:
        await hub.broadcast(event)

    topics = cfg.kafka_consume_topics if cfg.kafka_use_kafka else [
        "orion.telemetry",
        "orion.workflow.execution",
    ]
    for topic in topics:
        try:
            await bus.subscribe(topic, _ws_bridge)
        except Exception as exc:
            logger.warning("subscribe %s skipped: %s", topic, exc)

    global _consumer, _consumer_task
    if _consumer is None:
        _consumer = WorkflowEventConsumer(bus)

        async def _log_workflow(event) -> None:
            logger.info("workflow event wf=%s type=%s", event.workflow_id, event.event_type)

        _consumer.register(_log_workflow)
        if not cfg.kafka_use_kafka:
            _consumer_task = asyncio.create_task(_consumer.run_forever())

    backend = "aiokafka" if cfg.kafka_use_kafka and cfg.kafka_prefer_aiokafka else (
        "kafka-python" if cfg.kafka_use_kafka else "in-memory"
    )
    logger.info(
        "ORION distributed ready | bus=%s | bootstrap=%s | mcp=%s",
        backend,
        cfg.kafka_bootstrap if cfg.kafka_use_kafka else "local",
        cfg.enable_mcp_server,
    )
    try:
        from orion_semantic_memory.sync import register_semantic_memory_subscriber

        await register_semantic_memory_subscriber()
    except Exception as exc:
        logger.warning("semantic memory subscriber skipped: %s", exc)


async def shutdown_distributed() -> None:
    global _consumer, _consumer_task
    if _consumer:
        _consumer.stop()
    if _consumer_task:
        _consumer_task.cancel()
        try:
            await _consumer_task
        except asyncio.CancelledError:
            pass
    _consumer = None
    _consumer_task = None
    bus = SemanticEventBus.get()
    await bus.stop()
