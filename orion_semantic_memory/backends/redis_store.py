"""Redis-backed episodic index + shared swarm scratch space (async)."""

from __future__ import annotations

import json
import logging
from typing import Any, Dict, List, Optional

from orion_semantic_memory.config import SemanticMemoryConfig

logger = logging.getLogger("orion.semmem.redis")


class RedisSemanticIndex:
    """Episodes keyed by workflow; optional pub/sub for sync signals."""

    def __init__(self, cfg: SemanticMemoryConfig) -> None:
        self._cfg = cfg
        self._client = None

    def _connect(self):
        if self._client is not None:
            return self._client
        if not self._cfg.redis_url:
            return None
        try:
            import redis.asyncio as redis_async  # type: ignore

            self._client = redis_async.from_url(
                self._cfg.redis_url,
                decode_responses=True,
                socket_connect_timeout=2.0,
            )
            return self._client
        except Exception as exc:
            logger.debug("Redis unavailable: %s", exc)
            return None

    async def ping(self) -> bool:
        r = self._connect()
        if r is None:
            return False
        try:
            pong = await r.ping()
            return bool(pong)
        except Exception:
            return False

    async def close(self) -> None:
        if self._client is not None:
            try:
                await self._client.close()
            except Exception:
                pass
        self._client = None

    def _wf_key(self, workflow_id: str) -> str:
        return f"orion:semmem:wf:{workflow_id}:episodes"

    def _episode_key(self, episode_id: str) -> str:
        return f"orion:semmem:ep:{episode_id}"

    def _swarm_key(self, workflow_id: str) -> str:
        return f"orion:semmem:swarm:{workflow_id}:shared"

    async def append_episode(self, episode_json: str, workflow_id: str, episode_id: str) -> bool:
        r = self._connect()
        if r is None:
            return False
        try:
            pipe = r.pipeline()
            pipe.rpush(self._wf_key(workflow_id), episode_id)
            pipe.set(self._episode_key(episode_id), episode_json, ex=86400 * 30)
            max_ep = max(8, int(self._cfg.max_episodes_per_workflow))
            pipe.ltrim(self._wf_key(workflow_id), -max_ep, -1)
            await pipe.execute()
            return True
        except Exception as exc:
            logger.warning("redis append_episode: %s", exc)
            return False

    async def list_episode_ids(self, workflow_id: str, limit: int = 32) -> List[str]:
        r = self._connect()
        if r is None:
            return []
        try:
            ids = await r.lrange(self._wf_key(workflow_id), -limit, -1)
            return [str(x) for x in (ids or [])]
        except Exception as exc:
            logger.warning("redis list_episode_ids: %s", exc)
            return []

    async def get_episode(self, episode_id: str) -> Optional[Dict[str, Any]]:
        r = self._connect()
        if r is None:
            return None
        try:
            raw = await r.get(self._episode_key(episode_id))
            if not raw:
                return None
            return json.loads(raw)
        except Exception:
            return None

    async def set_swarm_shared(self, workflow_id: str, blob: Dict[str, Any]) -> bool:
        r = self._connect()
        if r is None:
            return False
        try:
            await r.set(
                self._swarm_key(workflow_id),
                json.dumps(blob, default=str)[:512_000],
                ex=86400 * 14,
            )
            return True
        except Exception as exc:
            logger.warning("redis set_swarm_shared: %s", exc)
            return False

    async def get_swarm_shared(self, workflow_id: str) -> Optional[Dict[str, Any]]:
        r = self._connect()
        if r is None:
            return None
        try:
            raw = await r.get(self._swarm_key(workflow_id))
            if not raw:
                return None
            return json.loads(raw)
        except Exception:
            return None

    async def publish_sync_hint(self, channel: str, message: Dict[str, Any]) -> None:
        r = self._connect()
        if r is None:
            return
        try:
            await r.publish(channel, json.dumps(message, default=str)[:32_000])
        except Exception as exc:
            logger.debug("redis publish: %s", exc)

    async def set_replay_snapshot(self, snapshot_id: str, data: str) -> bool:
        r = self._connect()
        if r is None:
            return False
        try:
            await r.set(f"orion:semmem:replay:{snapshot_id}", data, ex=86400 * 60)
            return True
        except Exception as exc:
            logger.warning("redis replay: %s", exc)
            return False

    async def get_replay_snapshot(self, snapshot_id: str) -> Optional[str]:
        r = self._connect()
        if r is None:
            return None
        try:
            return await r.get(f"orion:semmem:replay:{snapshot_id}")
        except Exception:
            return None

    def _tail_key(self, workflow_id: str) -> str:
        return f"orion:semmem:wf:{workflow_id}:episode_tail"

    async def get_workflow_tail(self, workflow_id: str) -> Optional[str]:
        r = self._connect()
        if r is None:
            return None
        try:
            return await r.get(self._tail_key(workflow_id))
        except Exception:
            return None

    async def set_workflow_tail(self, workflow_id: str, episode_id: str) -> None:
        r = self._connect()
        if r is None:
            return
        try:
            await r.set(self._tail_key(workflow_id), episode_id, ex=86400 * 60)
        except Exception as exc:
            logger.debug("redis set_workflow_tail: %s", exc)
