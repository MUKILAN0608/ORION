from __future__ import annotations

import hashlib
import json
import logging
import os
import threading
from typing import Any, List, Optional

logger = logging.getLogger("orion.literature.cache")

_CACHE = None
_CACHE_LOCK = threading.Lock()


def _cache_dir() -> str:
    base = os.getenv("ORION_LITERATURE_CACHE_DIR", "").strip()
    if not base:
        base = os.path.join(os.path.expanduser("~"), ".cache", "orion", "literature")
    os.makedirs(base, exist_ok=True)
    return base


def _get_diskcache():
    global _CACHE
    with _CACHE_LOCK:
        if _CACHE is not None:
            return _CACHE
        try:
            import diskcache as dc
        except ImportError:
            logger.warning("diskcache not installed; HTTP response cache disabled.")
            _CACHE = False
            return None
        path = os.path.join(_cache_dir(), "http_responses")
        ttl = int(os.getenv("ORION_LITERATURE_CACHE_TTL_SECONDS", str(7 * 24 * 3600)))
        _CACHE = dc.Cache(path, size_limit=int(os.getenv("ORION_LITERATURE_CACHE_SIZE_MB", "256")) * 1024 * 1024)
        _CACHE._orion_ttl = ttl  # type: ignore[attr-defined]
        return _CACHE


def cache_key(provider: str, query: str, fields: str, limit: int, offset: int) -> str:
    raw = f"{provider}|{query}|{fields}|{limit}|{offset}".encode("utf-8", errors="replace")
    return hashlib.sha256(raw).hexdigest()


def cache_get(provider: str, query: str, fields: str, limit: int, offset: int) -> Optional[List[dict]]:
    c = _get_diskcache()
    if not c:
        return None
    k = cache_key(provider, query, fields, limit, offset)
    try:
        val = c.get(k, default=None)
        if val is None:
            return None
        return json.loads(val) if isinstance(val, str) else val
    except Exception as exc:
        logger.debug("cache_get failed: %s", exc)
        return None


def cache_set(
    provider: str,
    query: str,
    fields: str,
    limit: int,
    offset: int,
    papers: List[dict],
    *,
    expire_seconds: Optional[int] = None,
) -> None:
    c = _get_diskcache()
    if not c:
        return
    k = cache_key(provider, query, fields, limit, offset)
    ttl = expire_seconds if expire_seconds is not None else getattr(c, "_orion_ttl", 7 * 24 * 3600)
    try:
        c.set(k, json.dumps(papers), expire=ttl)
    except Exception as exc:
        logger.debug("cache_set failed: %s", exc)
