"""Distributed swarm working memory — ephemeral, non-persistent novelty contamination."""

from __future__ import annotations

import json
import logging
import time
from typing import Any, Dict, Optional

logger = logging.getLogger("orion.hgfc.swarm")


class SwarmWorkingMemory:
    """
    Temporary execution state only. Does NOT write to shared scientific memory.
  Integrates with Redis when available (same pattern as ADSM swarm shared).
    """

    def __init__(self, redis_url: str = "", ttl_seconds: int = 3600) -> None:
        self._redis_url = redis_url
        self._ttl = ttl_seconds
        self._client = None
        self._local: Dict[str, Dict[str, Any]] = {}

    def _connect(self):
        if self._client is not None:
            return self._client
        if not self._redis_url:
            return None
        try:
            import redis.asyncio as redis_async

            self._client = redis_async.from_url(self._redis_url, decode_responses=True)
            return self._client
        except Exception:
            return None

    def _key(self, workflow_id: str) -> str:
        return f"hgfc:swarm:work:{workflow_id}"

    async def set_state(self, workflow_id: str, state: Dict[str, Any]) -> None:
        state = {**state, "ephemeral": True, "ts": time.time()}
        raw = json.dumps(state, default=str)[:256_000]
        r = self._connect()
        if r is None:
            self._local[workflow_id] = state
            return
        try:
            await r.set(self._key(workflow_id), raw, ex=self._ttl)
        except Exception as exc:
            logger.debug("swarm work memory: %s", exc)
            self._local[workflow_id] = state

    async def get_state(self, workflow_id: str) -> Optional[Dict[str, Any]]:
        r = self._connect()
        raw = None
        if r is not None:
            try:
                raw = await r.get(self._key(workflow_id))
            except Exception:
                pass
        if raw:
            try:
                return json.loads(raw)
            except Exception:
                pass
        return self._local.get(workflow_id)
