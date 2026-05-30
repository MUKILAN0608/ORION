"""Unified semantic event bus — aiokafka / kafka-python / in-memory."""

from __future__ import annotations

import asyncio
import logging
from collections import defaultdict, deque
from typing import Any, Awaitable, Callable, Deque, Dict, List, Optional

from orion_distributed_core.config import DistributedConfig, get_config
from orion_distributed_core.kafka.event_routing.topics import EVENT_TYPE_ROUTING
from orion_distributed_core.mcp.protocol.schemas import SemanticEvent
from orion_distributed_core.mcp.protocol.serialization import deserialize_model, serialize_model

logger = logging.getLogger("orion.distributed.event_bus")

EventHandler = Callable[[SemanticEvent], Awaitable[None]]


class InMemoryEventBus:
    """Dev/test bus — replayable deque per topic."""

    def __init__(self, maxlen: int = 10_000):
        self._queues: Dict[str, Deque[bytes]] = defaultdict(lambda: deque(maxlen=maxlen))
        self._handlers: Dict[str, List[EventHandler]] = defaultdict(list)
        self._lock = asyncio.Lock()

    async def start(self) -> None:
        pass

    async def stop(self) -> None:
        pass

    async def publish(self, event: SemanticEvent) -> None:
        data = serialize_model(event)
        topic = event.topic
        async with self._lock:
            self._queues[topic].append(data)
            handlers = list(self._handlers.get(topic, []))
        for h in handlers:
            try:
                await h(event)
            except Exception as exc:
                logger.warning("handler error topic=%s: %s", topic, exc)

    async def subscribe(self, topic: str, handler: EventHandler) -> None:
        self._handlers[topic].append(handler)

    def replay(self, topic: str, limit: int = 100) -> List[SemanticEvent]:
        out: List[SemanticEvent] = []
        for raw in list(self._queues.get(topic, []))[-limit:]:
            out.append(deserialize_model(raw, SemanticEvent))
        return out


class KafkaPythonEventBus:
    """Sync kafka-python producer + background poll consumer per topic."""

    def __init__(self, config: DistributedConfig):
        self._config = config
        self._producer = None
        self._handlers: Dict[str, List[EventHandler]] = defaultdict(list)
        self._consumer_threads: Dict[str, Any] = {}
        self._replay_buffer: Dict[str, Deque[bytes]] = defaultdict(lambda: deque(maxlen=5000))
        self._stop_flags: Dict[str, bool] = {}
        self._paused = False
        self._subscribed_topics: List[str] = []

    async def start(self) -> None:
        from orion_distributed_core.kafka.admin.topic_manager import ensure_topics

        await ensure_topics(self._config)
        self._ensure_producer()

    async def stop(self) -> None:
        for topic in list(self._stop_flags):
            self._stop_flags[topic] = True
        for task in list(self._consumer_threads.values()):
            if hasattr(task, "cancel"):
                task.cancel()
        if self._consumer_threads:
            await asyncio.gather(*self._consumer_threads.values(), return_exceptions=True)
        self._consumer_threads.clear()
        if self._producer:
            self._producer.flush(timeout=5)
            self._producer.close()
            self._producer = None

    async def pause_consumers(self) -> None:
        self._paused = True
        for topic in list(self._stop_flags):
            self._stop_flags[topic] = True
        if self._consumer_threads:
            await asyncio.gather(*self._consumer_threads.values(), return_exceptions=True)
        self._consumer_threads.clear()
        logger.info("kafka-python consumers paused")

    async def resume_consumers(self) -> None:
        if not self._paused:
            return
        self._paused = False
        for topic in list(self._subscribed_topics):
            self._stop_flags[topic] = False
            if topic not in self._consumer_threads:
                self._consumer_threads[topic] = asyncio.create_task(self._poll_consumer(topic))
        logger.info("kafka-python consumers resumed topics=%s", self._subscribed_topics)

    def _ensure_producer(self) -> None:
        if self._producer is not None:
            return
        from kafka import KafkaProducer

        self._producer = KafkaProducer(
            bootstrap_servers=self._config.kafka_bootstrap.split(","),
            value_serializer=lambda v: v,
            key_serializer=lambda k: k.encode("utf-8") if k else None,
            retries=self._config.max_retries,
            acks="all",
            compression_type="gzip",
        )
        logger.info("kafka-python producer connected: %s", self._config.kafka_bootstrap)

    async def publish(self, event: SemanticEvent) -> None:
        await asyncio.to_thread(self._publish_sync, event)
        self._replay_buffer[event.topic].append(serialize_model(event))
        for h in list(self._handlers.get(event.topic, [])):
            try:
                await h(event)
            except Exception as exc:
                logger.warning("handler error: %s", exc)

    def _publish_sync(self, event: SemanticEvent) -> None:
        self._ensure_producer()
        assert self._producer is not None
        fut = self._producer.send(
            event.topic,
            key=event.workflow_id.encode("utf-8"),
            value=serialize_model(event),
        )
        fut.get(timeout=15)

    async def subscribe(self, topic: str, handler: EventHandler) -> None:
        self._handlers[topic].append(handler)
        if topic not in self._subscribed_topics:
            self._subscribed_topics.append(topic)
        if topic not in self._consumer_threads and not self._paused:
            self._stop_flags[topic] = False
            self._consumer_threads[topic] = asyncio.create_task(self._poll_consumer(topic))

    async def _poll_consumer(self, topic: str) -> None:
        from kafka import KafkaConsumer

        def _make_consumer():
            return KafkaConsumer(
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
                connections_max_idle_ms=self._config.kafka_request_timeout_ms + 60_000,
                consumer_timeout_ms=1000,
                value_deserializer=lambda v: v,
            )

        backoff = 1.0
        while not self._stop_flags.get(topic, False) and not self._paused:
            consumer = None
            try:
                consumer = await asyncio.to_thread(_make_consumer)
                backoff = 1.0
                while not self._stop_flags.get(topic, False) and not self._paused:
                    records = await asyncio.to_thread(lambda: consumer.poll(timeout_ms=500, max_records=50))
                    for _tp, batch in (records or {}).items():
                        for msg in batch:
                            try:
                                event = deserialize_model(msg.value, SemanticEvent)
                            except Exception:
                                continue
                            self._replay_buffer[topic].append(msg.value)
                            for h in list(self._handlers.get(topic, [])):
                                try:
                                    await h(event)
                                except Exception as exc:
                                    logger.error("handler error: %s", exc)
                            await asyncio.sleep(0)
                    await asyncio.sleep(0.05)
            except asyncio.CancelledError:
                break
            except Exception as exc:
                if self._stop_flags.get(topic, False) or self._paused:
                    break
                logger.warning("kafka consumer topic=%s reconnecting: %s", topic, exc)
                await asyncio.sleep(backoff)
                backoff = min(backoff * 2, 30.0)
            finally:
                if consumer is not None:
                    try:
                        await asyncio.to_thread(consumer.close)
                    except Exception:
                        pass

    def replay(self, topic: str, limit: int = 100) -> List[SemanticEvent]:
        out: List[SemanticEvent] = []
        for raw in list(self._replay_buffer.get(topic, []))[-limit:]:
            try:
                out.append(deserialize_model(raw, SemanticEvent))
            except Exception:
                continue
        return out


def _build_kafka_backend(config: DistributedConfig) -> Any:
    if config.kafka_prefer_aiokafka:
        try:
            import aiokafka  # noqa: F401

            from orion_distributed_core.kafka.clients.aiokafka_bus import AiokafkaEventBus

            logger.info("Using aiokafka event bus")
            return AiokafkaEventBus(config)
        except ImportError:
            logger.warning("aiokafka not installed — falling back to kafka-python")
    return KafkaPythonEventBus(config)


class SemanticEventBus:
    """Facade — routes event types to topics, DLQ on failure."""

    _instance: Optional["SemanticEventBus"] = None

    def __init__(self, config: Optional[DistributedConfig] = None):
        self.config = config or get_config()
        if self.config.kafka_use_kafka:
            self._backend: Any = _build_kafka_backend(self.config)
        else:
            self._backend = InMemoryEventBus()
        self._dlq: Deque[SemanticEvent] = deque(maxlen=5000)
        self._started = False

    @classmethod
    def get(cls) -> "SemanticEventBus":
        if cls._instance is None:
            cls._instance = SemanticEventBus()
        return cls._instance

    @classmethod
    def reset(cls) -> None:
        cls._instance = None

    async def start(self) -> None:
        if self._started:
            return
        await self._backend.start()
        if self.config.kafka_use_kafka:
            for topic in self.config.kafka_consume_topics:
                await self.subscribe(topic, self._default_consumer_log)
        self._started = True

    async def stop(self) -> None:
        await self._backend.stop()
        self._started = False

    async def pause_kafka_consumers(self) -> None:
        if hasattr(self._backend, "pause_consumers"):
            await self._backend.pause_consumers()

    async def resume_kafka_consumers(self) -> None:
        if hasattr(self._backend, "resume_consumers"):
            await self._backend.resume_consumers()

    async def _default_consumer_log(self, event: SemanticEvent) -> None:
        logger.debug("kafka consumed wf=%s type=%s topic=%s", event.workflow_id, event.event_type, event.topic)

    def resolve_topic(self, event_type: str, explicit: Optional[str] = None) -> str:
        if explicit:
            return explicit
        return EVENT_TYPE_ROUTING.get(event_type, "orion.semantic.events")

    async def emit(
        self,
        event_type: str,
        workflow_id: str,
        *,
        semantic_context: Optional[Dict[str, Any]] = None,
        uncertainty: float = 0.0,
        payload: Optional[Dict[str, Any]] = None,
        topic: Optional[str] = None,
        execution_trace: Optional[List[str]] = None,
    ) -> SemanticEvent:
        backend_name = (
            "aiokafka"
            if self.config.kafka_use_kafka and self.config.kafka_prefer_aiokafka
            else ("kafka-python" if self.config.kafka_use_kafka else "memory")
        )
        event = SemanticEvent(
            topic=self.resolve_topic(event_type, topic),
            workflow_id=workflow_id,
            event_type=event_type,
            semantic_context=semantic_context or {},
            uncertainty=uncertainty,
            payload=payload or {},
            execution_trace=execution_trace or [],
            orchestration_metadata={"bus": backend_name},
        )
        try:
            if not self._started:
                await self.start()
            await self._backend.publish(event)
        except Exception as exc:
            logger.error("publish failed: %s — DLQ", exc)
            await self._route_dlq(event, str(exc))
            raise
        return event

    async def _route_dlq(self, event: SemanticEvent, error: str) -> None:
        event.routing_metadata = {**event.routing_metadata, "dlq": True, "error": error[:500]}
        self._dlq.append(event)
        if self.config.kafka_use_kafka:
            dlq_topic = f"{event.topic}{self.config.dlq_suffix}"
            dlq_event = event.model_copy(update={"topic": dlq_topic})
            try:
                await self._backend.publish(dlq_event)
            except Exception as exc:
                logger.error("DLQ publish failed: %s", exc)

    async def subscribe(self, topic: str, handler: EventHandler) -> None:
        await self._backend.subscribe(topic, handler)

    def dlq_snapshot(self) -> List[SemanticEvent]:
        return list(self._dlq)

    def replay(self, topic: str, limit: int = 100) -> List[SemanticEvent]:
        if hasattr(self._backend, "replay"):
            return self._backend.replay(topic, limit)
        return []
