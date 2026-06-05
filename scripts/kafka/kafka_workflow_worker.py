#!/usr/bin/env python3
"""Standalone Kafka consumer for ORION workflow events."""

from __future__ import annotations

import asyncio
import logging
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from orion_distributed_core.kafka.event_routing.topics import WORKFLOW_EXECUTION
from orion_distributed_core.mcp.protocol.schemas import SemanticEvent
from orion_distributed_core.mcp.protocol.serialization import deserialize_model

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("orion.kafka.worker")


def main() -> None:
    from kafka import KafkaConsumer
    from orion_distributed_core.config import get_config

    cfg = get_config()
    if not cfg.kafka_use_kafka:
        logger.error("Set ORION_KAFKA_ENABLED=true and ORION_KAFKA_BOOTSTRAP")
        sys.exit(1)

    consumer = KafkaConsumer(
        WORKFLOW_EXECUTION,
        bootstrap_servers=cfg.kafka_bootstrap.split(","),
        group_id=cfg.consumer_group,
        auto_offset_reset="earliest",
        enable_auto_commit=True,
        auto_commit_interval_ms=cfg.kafka_auto_commit_interval_ms,
        session_timeout_ms=cfg.kafka_session_timeout_ms,
        heartbeat_interval_ms=cfg.kafka_heartbeat_interval_ms,
        max_poll_interval_ms=cfg.kafka_max_poll_interval_ms,
        request_timeout_ms=cfg.kafka_request_timeout_ms,
        value_deserializer=lambda v: v,
    )
    logger.info("Consuming %s from %s", WORKFLOW_EXECUTION, cfg.kafka_bootstrap)
    for msg in consumer:
        try:
            event = deserialize_model(msg.value, SemanticEvent)
            logger.info("event=%s wf=%s", event.event_type, event.workflow_id)
        except Exception as exc:
            logger.warning("skip message: %s", exc)


if __name__ == "__main__":
    main()
