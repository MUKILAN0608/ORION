"""LRU caches for embeddings and vNext metric payloads."""

from __future__ import annotations

import hashlib
import threading
import time
from collections import OrderedDict
from typing import Any, Dict, Optional, Tuple

import numpy as np


class _LRU:
    def __init__(self, max_entries: int) -> None:
        self.max_entries = max(64, max_entries)
        self._data: OrderedDict[str, Any] = OrderedDict()
        self._lock = threading.Lock()

    def get(self, key: str) -> Any:
        with self._lock:
            if key not in self._data:
                return None
            self._data.move_to_end(key)
            return self._data[key]

    def set(self, key: str, value: Any) -> None:
        with self._lock:
            self._data[key] = value
            self._data.move_to_end(key)
            while len(self._data) > self.max_entries:
                self._data.popitem(last=False)


_embedding_cache = _LRU(int(__import__("os").getenv("ORION_QIPSR_EMBED_CACHE_SIZE", "4096")))
_metrics_cache = _LRU(int(__import__("os").getenv("ORION_QIPSR_METRICS_CACHE_SIZE", "512")))
_analysis_cache = _LRU(int(__import__("os").getenv("ORION_QIPSR_ANALYSIS_CACHE_SIZE", "256")))


def text_key(text: str) -> str:
    return hashlib.sha256((text or "").encode("utf-8")).hexdigest()


def metrics_cache_key(topic: str, context: str) -> str:
    return hashlib.sha256(f"{topic}\n{context}".encode("utf-8")).hexdigest()


def get_cached_embedding(key: str) -> Optional[np.ndarray]:
    hit = _embedding_cache.get(key)
    return None if hit is None else np.asarray(hit, dtype=np.float32)


def set_cached_embedding(key: str, vec: np.ndarray) -> None:
    _embedding_cache.set(key, vec.astype(np.float32).copy())


def clear_embedding_cache() -> None:
    """Drop cached vectors (e.g. after model/dimension change)."""
    with _embedding_cache._lock:
        _embedding_cache._data.clear()


def get_cached_metrics(key: str, ttl_seconds: float) -> Optional[Dict[str, float]]:
    hit = _metrics_cache.get(key)
    if not hit:
        return None
    ts, payload = hit
    if time.time() - ts > ttl_seconds:
        return None
    return dict(payload)


def set_cached_metrics(key: str, payload: Dict[str, float]) -> None:
    _metrics_cache.set(key, (time.time(), payload))


def get_cached_analysis(key: str, ttl_seconds: float) -> Optional[Dict[str, Any]]:
    hit = _analysis_cache.get(key)
    if not hit:
        return None
    ts, payload = hit
    if time.time() - ts > ttl_seconds:
        return None
    return dict(payload)


def set_cached_analysis(key: str, payload: Dict[str, Any]) -> None:
    _analysis_cache.set(key, (time.time(), payload))
