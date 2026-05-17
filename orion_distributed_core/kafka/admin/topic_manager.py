"""Ensure ORION Kafka topics exist before producers/consumers start."""

from __future__ import annotations

import asyncio
import logging
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from orion_distributed_core.config import DistributedConfig

logger = logging.getLogger("orion.kafka.admin")


async def ensure_topics(config: "DistributedConfig") -> None:
    """Create standard topics + DLQ mirrors if missing (requires Kafka broker)."""
    try:
        from kafka.admin import KafkaAdminClient, NewTopic
        from kafka.errors import TopicAlreadyExistsError
    except ImportError:
        logger.debug("kafka-python admin not available for topic creation")
        return

    def _create() -> None:
        admin = KafkaAdminClient(
            bootstrap_servers=config.kafka_bootstrap.split(","),
            client_id="orion-topic-admin",
        )
        existing = set(admin.list_topics())
        to_create = []
        for name in config.topics:
            if name not in existing:
                to_create.append(
                    NewTopic(
                        name=name,
                        num_partitions=config.kafka_partitions,
                        replication_factor=config.kafka_replication_factor,
                    )
                )
            dlq = f"{name}{config.dlq_suffix}"
            if dlq not in existing:
                to_create.append(
                    NewTopic(
                        name=dlq,
                        num_partitions=max(1, config.kafka_partitions // 2),
                        replication_factor=config.kafka_replication_factor,
                    )
                )
        if to_create:
            try:
                admin.create_topics(to_create, validate_only=False)
                logger.info("Created Kafka topics: %s", [t.name for t in to_create])
            except TopicAlreadyExistsError:
                pass
        admin.close()

    try:
        await asyncio.to_thread(_create)
    except Exception as exc:
        logger.warning("Topic admin skipped (broker may still be starting): %s", exc)
