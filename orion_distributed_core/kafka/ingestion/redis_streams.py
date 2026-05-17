"""Optional Redis Streams mirror for semantic events."""

from __future__ import annotations

import logging
from typing import Optional

from orion_distributed_core.config import get_config
from orion_distributed_core.mcp.protocol.schemas import SemanticEvent
from orion_distributed_core.mcp.protocol.serialization import serialize_model

logger = logging.getLogger("orion.kafka.redis_streams")


async def mirror_to_redis(event: SemanticEvent, stream_key: str = "orion:events") -> bool:
    cfg = get_config()
    if not cfg.use_redis_streams or not cfg.redis_url:
        return False
    try:
        import redis.asyncio as aioredis

        client = aioredis.from_url(cfg.redis_url)
        await client.xadd(stream_key, {"payload": serialize_model(event).decode("utf-8")})
        await client.close()
        return True
    except Exception as exc:
        logger.warning("Redis mirror failed: %s", exc)
        return False
