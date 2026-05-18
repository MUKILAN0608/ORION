"""Enterprise quarantine store — Redis sorted-set indexes + in-memory fallback."""

from __future__ import annotations

import json
import logging
import time
from typing import Any, Dict, List, Optional

from orion_semantic_cognition.models import NoveltyFingerprint, NoveltyLifecycle
from orion_semantic_cognition.resilience import retry_async

logger = logging.getLogger("orion.hgfc.quarantine")


class QuarantineStore:
    def __init__(self, redis_url: str = "", *, max_retries: int = 3, backoff_ms: int = 120) -> None:
        self._redis_url = redis_url
        self._max_retries = max_retries
        self._backoff_ms = backoff_ms
        self._client = None
        self._memory: Dict[str, str] = {}
        self._user_index: Dict[str, List[str]] = {}

    def _connect(self):
        if self._client is not None:
            return self._client
        if not self._redis_url:
            return None
        try:
            import redis.asyncio as redis_async

            self._client = redis_async.from_url(self._redis_url, decode_responses=True)
            return self._client
        except Exception as exc:
            logger.debug("quarantine redis: %s", exc)
            return None

    def _key(self, novelty_id: str) -> str:
        return f"hgfc:quarantine:{novelty_id}"

    def _user_zkey(self, user_id: str) -> str:
        return f"hgfc:quarantine:user:{user_id or 'anonymous'}"

    async def put(self, fp: NoveltyFingerprint) -> bool:
        raw = json.dumps(fp.to_dict(), default=str)
        r = self._connect()

        async def _write() -> bool:
            if r is None:
                self._memory[fp.novelty_id] = raw
                self._user_index.setdefault(fp.user_id or "anonymous", []).append(fp.novelty_id)
                return True
            await r.set(self._key(fp.novelty_id), raw, ex=86400 * 90)
            uid = fp.user_id or "anonymous"
            await r.zadd(self._user_zkey(uid), {fp.novelty_id: fp.created_ts or time.time()})
            await r.zremrangebyrank(self._user_zkey(uid), 0, -501)
            return True

        try:
            return await retry_async(
                _write,
                max_retries=self._max_retries,
                backoff_ms=self._backoff_ms,
                label="quarantine_put",
            )
        except Exception as exc:
            logger.warning("quarantine put fallback: %s", exc)
            self._memory[fp.novelty_id] = raw
            return True

    async def get(self, novelty_id: str) -> Optional[Dict[str, Any]]:
        r = self._connect()
        raw = None
        if r is not None:
            try:
                raw = await r.get(self._key(novelty_id))
            except Exception:
                pass
        raw = raw or self._memory.get(novelty_id)
        if not raw:
            return None
        try:
            return json.loads(raw)
        except Exception:
            return None

    async def list_recent(self, user_id: str, limit: int = 32) -> List[Dict[str, Any]]:
        r = self._connect()
        out: List[Dict[str, Any]] = []
        uid = user_id or "anonymous"

        if r is not None:
            try:
                ids = await r.zrevrange(self._user_zkey(uid), 0, limit - 1)
                for nid in ids:
                    d = await self.get(nid)
                    if d:
                        out.append(d)
                if out:
                    return out
            except Exception as exc:
                logger.debug("quarantine zrevrange: %s", exc)

        for nid in reversed(self._user_index.get(uid, [])[-limit:]):
            raw = self._memory.get(nid)
            if raw:
                try:
                    out.append(json.loads(raw))
                except Exception:
                    continue
        if not out:
            for raw in list(self._memory.values())[-limit:]:
                try:
                    d = json.loads(raw)
                    if not user_id or d.get("user_id") == user_id:
                        out.append(d)
                except Exception:
                    continue
        return out

    async def transition(self, novelty_id: str, lifecycle: NoveltyLifecycle) -> bool:
        d = await self.get(novelty_id)
        if not d:
            return False
        d["lifecycle"] = lifecycle.value
        d["transition_ts"] = time.time()
        audit = list(d.get("lifecycle_audit") or [])
        audit.append({"lifecycle": lifecycle.value, "ts": d["transition_ts"]})
        d["lifecycle_audit"] = audit[-20:]
        fp = NoveltyFingerprint(
            novelty_id=d["novelty_id"],
            semantic_fingerprint=d.get("semantic_fingerprint", ""),
            topology_signature=d.get("topology_signature", ""),
            methodology_fingerprint=d.get("methodology_fingerprint", ""),
            novelty_embedding=list(d.get("novelty_embedding") or []),
            semantic_entropy=float(d.get("semantic_entropy", 0)),
            probabilistic_hash=d.get("probabilistic_hash", ""),
            temporal_id=d.get("temporal_id", ""),
            user_id=d.get("user_id", ""),
            workflow_id=d.get("workflow_id", ""),
            lifecycle=lifecycle,
            created_ts=float(d.get("created_ts", 0)),
            collision_probability=float(d.get("collision_probability", 0)),
            originality_score=float(d.get("originality_score", 0)),
            metadata=dict(d.get("metadata") or {}),
        )
        return await self.put(fp)

    async def ping(self) -> bool:
        r = self._connect()
        if r is None:
            return False
        try:
            return bool(await r.ping())
        except Exception:
            return False
