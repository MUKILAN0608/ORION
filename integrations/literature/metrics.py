from __future__ import annotations

import copy
import threading
from dataclasses import dataclass, field
from typing import Any, Dict, List


@dataclass
class LiteratureMetrics:
    cache_hits: int = 0
    cache_misses: int = 0
    provider_calls: Dict[str, int] = field(default_factory=dict)
    provider_failures: Dict[str, int] = field(default_factory=dict)
    provider_latencies_ms: Dict[str, float] = field(default_factory=dict)
    retries: Dict[str, int] = field(default_factory=dict)
    circuit_opens: Dict[str, int] = field(default_factory=dict)
    """HTTP status or event counters, e.g. semantic_scholar_403, semantic_scholar_429."""
    http_events: Dict[str, int] = field(default_factory=dict)
    papers_returned: int = 0
    tier3_used: bool = False
    notes: List[str] = field(default_factory=list)

    def bump_http_event(self, key: str, n: int = 1) -> None:
        self.http_events[key] = self.http_events.get(key, 0) + n

    def to_dict(self) -> Dict[str, Any]:
        return {
            "cache_hits": self.cache_hits,
            "cache_misses": self.cache_misses,
            "provider_calls": copy.copy(self.provider_calls),
            "provider_failures": copy.copy(self.provider_failures),
            "provider_latencies_ms": copy.copy(self.provider_latencies_ms),
            "retries": copy.copy(self.retries),
            "circuit_opens": copy.copy(self.circuit_opens),
            "http_events": copy.copy(self.http_events),
            "papers_returned": self.papers_returned,
            "tier3_used": self.tier3_used,
            "notes": list(self.notes),
        }


_LAST_METRICS: LiteratureMetrics | None = None
_LAST_LOCK = threading.Lock()


def set_last_literature_metrics(m: LiteratureMetrics) -> None:
    global _LAST_METRICS
    with _LAST_LOCK:
        _LAST_METRICS = m


def get_last_literature_metrics() -> Dict[str, Any] | None:
    with _LAST_LOCK:
        if _LAST_METRICS is None:
            return None
        return _LAST_METRICS.to_dict()
