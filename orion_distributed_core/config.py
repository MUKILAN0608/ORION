"""ORION distributed core configuration."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import List, Optional


def _env_bool(key: str, default: str = "false") -> bool:
    return os.getenv(key, default).strip().lower() in {"1", "true", "yes", "on"}


@dataclass
class DistributedConfig:
    enabled: bool = True
    kafka_bootstrap: str = "localhost:9092"
    kafka_use_kafka: bool = False
    kafka_prefer_aiokafka: bool = True
    kafka_partitions: int = 3
    kafka_replication_factor: int = 1
    redis_url: Optional[str] = None
    use_redis_streams: bool = False
    consumer_group: str = "orion-distributed"
    enable_websocket: bool = True
    enable_opentelemetry: bool = True
    enable_mcp_server: bool = True
    mcp_server_name: str = "orion-scientific-mcp"
    mcp_protocol_version: str = "2024-11-05"
    dlq_suffix: str = ".dlq"
    max_retries: int = 3
    kafka_session_timeout_ms: int = 300000
    kafka_heartbeat_interval_ms: int = 100000
    kafka_max_poll_interval_ms: int = 7200000
    kafka_request_timeout_ms: int = 310000
    kafka_auto_commit_interval_ms: int = 15000
    kafka_pause_during_vnext: bool = True
    kafka_consume_topics: List[str] = field(default_factory=list)
    topics: List[str] = field(default_factory=list)
    # Swarm intelligence
    swarm_enabled: bool = True
    swarm_max_parallel: int = 8
    swarm_max_depth: int = 2
    swarm_use_celery: bool = False
    swarm_use_ray: bool = False
    swarm_auto_on_vnext: bool = False

    @classmethod
    def from_env(cls) -> "DistributedConfig":
        bootstrap = os.getenv("ORION_KAFKA_BOOTSTRAP", os.getenv("KAFKA_BOOTSTRAP_SERVERS", ""))
        use_kafka = _env_bool("ORION_KAFKA_ENABLED") and bool(bootstrap.strip())
        from orion_distributed_core.kafka.event_routing.topics import ALL_TOPICS

        topics = list(ALL_TOPICS)
        consume = os.getenv("ORION_KAFKA_CONSUME_TOPICS", "").strip()
        consume_topics = [t.strip() for t in consume.split(",") if t.strip()] or [
            "orion.workflow.execution",
            "orion.telemetry",
            "orion.agent.outputs",
        ]
        return cls(
            enabled=_env_bool("ORION_DISTRIBUTED_ENABLED", "true"),
            kafka_bootstrap=bootstrap or "localhost:9092",
            kafka_use_kafka=use_kafka,
            kafka_prefer_aiokafka=_env_bool("ORION_KAFKA_USE_AIOKAFKA", "true"),
            kafka_partitions=int(os.getenv("ORION_KAFKA_PARTITIONS", "3")),
            kafka_replication_factor=int(os.getenv("ORION_KAFKA_REPLICATION", "1")),
            redis_url=os.getenv("ORION_REDIS_URL", os.getenv("REDIS_URL", "")).strip() or None,
            use_redis_streams=_env_bool("ORION_REDIS_STREAMS_ENABLED"),
            consumer_group=os.getenv("ORION_KAFKA_CONSUMER_GROUP", "orion-distributed"),
            enable_websocket=_env_bool("ORION_DISTRIBUTED_WS", "true"),
            enable_opentelemetry=_env_bool("ORION_OTEL_ENABLED", "true"),
            enable_mcp_server=_env_bool("ORION_MCP_SERVER_ENABLED", "true"),
            mcp_server_name=os.getenv("ORION_MCP_SERVER_NAME", "orion-scientific-mcp"),
            max_retries=int(os.getenv("ORION_KAFKA_MAX_RETRIES", "3")),
            kafka_session_timeout_ms=int(os.getenv("ORION_KAFKA_SESSION_TIMEOUT_MS", "300000")),
            kafka_heartbeat_interval_ms=int(os.getenv("ORION_KAFKA_HEARTBEAT_INTERVAL_MS", "100000")),
            kafka_max_poll_interval_ms=int(os.getenv("ORION_KAFKA_MAX_POLL_INTERVAL_MS", "7200000")),
            kafka_request_timeout_ms=int(os.getenv("ORION_KAFKA_REQUEST_TIMEOUT_MS", "310000")),
            kafka_auto_commit_interval_ms=int(os.getenv("ORION_KAFKA_AUTO_COMMIT_INTERVAL_MS", "15000")),
            kafka_pause_during_vnext=_env_bool("ORION_KAFKA_PAUSE_DURING_VNEXT", "true"),
            kafka_consume_topics=consume_topics,
            topics=topics,
            swarm_enabled=_env_bool("ORION_SWARM_ENABLED", "true"),
            swarm_max_parallel=int(os.getenv("ORION_SWARM_MAX_PARALLEL", "8")),
            swarm_max_depth=int(os.getenv("ORION_SWARM_MAX_DEPTH", "2")),
            swarm_use_celery=_env_bool("ORION_SWARM_USE_CELERY"),
            swarm_use_ray=_env_bool("ORION_SWARM_USE_RAY"),
            swarm_auto_on_vnext=_env_bool("ORION_SWARM_AUTO_ON_VNEXT"),
        )


def get_config() -> DistributedConfig:
    return DistributedConfig.from_env()
