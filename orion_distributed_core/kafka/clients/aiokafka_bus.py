"""Production async Kafka bus via aiokafka — real producer + consumer group."""

from __future__ import annotations

import asyncio
import logging
from collections import defaultdict, deque
from typing import Awaitable, Callable, Deque, Dict, List, Optional

from orion_distributed_core.config import DistributedConfig
from orion_distributed_core.kafka.admin.topic_manager import ensure_topics
from orion_distributed_core.kafka.fault_tolerance.retry import RetryPipeline
from orion_distributed_core.mcp.protocol.schemas import SemanticEvent
from orion_distributed_core.mcp.protocol.serialization import deserialize_model, serialize_model

logger = logging.getLogger("orion.kafka.aiokafka")

EventHandler = Callable[[SemanticEvent], Awaitable[None]]


class AiokafkaEventBus:
    """
    Real Kafka integration:
    - AIOKafkaProducer with acks=all, idempotent-friendly retries
    - Per-topic consumer tasks with consumer group offsets
    - In-process handler dispatch + optional replay buffer
    """

    def __init__(self, config: DistributedConfig):
        self._config = config
        self._producer = None
        self._consumers: Dict[str, Any] = {}
        self._handlers: Dict[str, List[EventHandler]] = defaultdict(list)
        self._consumer_tasks: List[asyncio.Task] = []
        self._replay_buffer: Dict[str, Deque[bytes]] = defaultdict(lambda: deque(maxlen=5000))
        self._retry = RetryPipeline(config.max_retries)
        self._started = False
        self._lock = asyncio.Lock()

    async def start(self) -> None:
        if self._started:
            return
        from aiokafka import AIOKafkaProducer

        try:
            await ensure_topics(self._config)
        except Exception as exc:
            logger.warning("ensure_topics: %s", exc)
        producer_kwargs = dict(
            bootstrap_servers=self._config.kafka_bootstrap.split(","),
            acks="all",
            max_request_size=2_000_000,
            compression_type="gzip",
            retry_backoff_ms=300,
            request_timeout_ms=30_000,
        )
        try:
            self._producer = AIOKafkaProducer(
                **producer_kwargs,
                enable_idempotence=True,
            )
        except TypeError:
            logger.warning("idempotent producer unavailable — using standard producer")
            self._producer = AIOKafkaProducer(**producer_kwargs)
        await self._producer.start()
        self._started = True
        logger.info("Aiokafka producer started: %s", self._config.kafka_bootstrap)

    async def stop(self) -> None:
        for task in self._consumer_tasks:
            task.cancel()
        if self._consumer_tasks:
            await asyncio.gather(*self._consumer_tasks, return_exceptions=True)
        self._consumer_tasks.clear()
        for consumer in self._consumers.values():
            try:
                await consumer.stop()
            except Exception:
                pass
        self._consumers.clear()
        if self._producer:
            await self._producer.stop()
            self._producer = None
        self._started = False

    async def publish(self, event: SemanticEvent) -> None:
        if not self._started:
            await self.start()

        data = serialize_model(event)
        key = event.workflow_id.encode("utf-8")

        async def _send() -> None:
            assert self._producer is not None
            await self._producer.send_and_wait(event.topic, value=data, key=key)

        await self._retry.run(_send, on_final_failure=lambda e: logger.error("Kafka publish exhausted: %s", e))
        self._replay_buffer[event.topic].append(data)

        handlers = list(self._handlers.get(event.topic, []))
        for h in handlers:
            try:
                await h(event)
            except Exception as exc:
                logger.warning("local handler error %s: %s", event.topic, exc)

    async def subscribe(self, topic: str, handler: EventHandler) -> None:
        self._handlers[topic].append(handler)
        if topic not in self._consumers:
            await self._start_consumer(topic)

    async def _start_consumer(self, topic: str) -> None:
        from aiokafka import AIOKafkaConsumer

        consumer = AIOKafkaConsumer(
            topic,
            bootstrap_servers=self._config.kafka_bootstrap.split(","),
            group_id=f"{self._config.consumer_group}-{topic.replace('.', '-')}",
            auto_offset_reset="earliest",
            enable_auto_commit=True,
            auto_commit_interval_ms=self._config.kafka_auto_commit_interval_ms,
            session_timeout_ms=self._config.kafka_session_timeout_ms,
            heartbeat_interval_ms=self._config.kafka_heartbeat_interval_ms,
            max_poll_interval_ms=self._config.kafka_max_poll_interval_ms,
            request_timeout_ms=self._config.kafka_request_timeout_ms,
            max_poll_records=100,
        )
        await consumer.start()
        self._consumers[topic] = consumer
        task = asyncio.create_task(self._consume_loop(topic, consumer))
        self._consumer_tasks.append(task)
        logger.info("Aiokafka consumer started topic=%s group=%s", topic, self._config.consumer_group)

    async def _consume_loop(self, topic: str, consumer) -> None:
        try:
            async for msg in consumer:
                try:
                    event = deserialize_model(msg.value, SemanticEvent)
                except Exception as exc:
                    logger.warning("deserialize skip topic=%s: %s", topic, exc)
                    continue
                self._replay_buffer[topic].append(msg.value)
                for h in list(self._handlers.get(topic, [])):
                    try:
                        await h(event)
                    except Exception as exc:
                        logger.error("handler failed topic=%s: %s", topic, exc)
                await asyncio.sleep(0)
        except asyncio.CancelledError:
            pass
        except Exception as exc:
            logger.error("consumer loop died topic=%s: %s", topic, exc)

    def replay(self, topic: str, limit: int = 100) -> List[SemanticEvent]:
        out: List[SemanticEvent] = []
        for raw in list(self._replay_buffer.get(topic, []))[-limit:]:
            try:
                out.append(deserialize_model(raw, SemanticEvent))
            except Exception:
                continue
        return out
