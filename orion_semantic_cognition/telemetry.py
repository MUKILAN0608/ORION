"""Production telemetry for HGFC — structured metrics and optional OTEL spans."""

from __future__ import annotations

import logging
import time
from contextlib import asynccontextmanager, contextmanager
from dataclasses import dataclass, field
from typing import Any, AsyncIterator, Dict, Iterator, Optional

logger = logging.getLogger("orion.hgfc.telemetry")


@dataclass
class HGFCTelemetry:
    """SRE-oriented counters for cognition operations."""

    retrievals_total: int = 0
    governance_total: int = 0
    governance_accepted: int = 0
    governance_rejected: int = 0
    quarantine_writes: int = 0
    graph_ingests: int = 0
    sparse_explorations: int = 0
    errors_total: int = 0
    last_error: str = ""
    retrieval_latency_ms_p50: float = 0.0
    governance_latency_ms_p50: float = 0.0
    _retrieval_samples: list = field(default_factory=list, repr=False)
    _governance_samples: list = field(default_factory=list, repr=False)

    def record_latency(self, bucket: str, ms: float, cap: int = 128) -> None:
        samples = self._retrieval_samples if bucket == "retrieval" else self._governance_samples
        samples.append(ms)
        if len(samples) > cap:
            del samples[: len(samples) - cap]
        sorted_s = sorted(samples)
        mid = len(sorted_s) // 2
        p50 = sorted_s[mid] if sorted_s else 0.0
        if bucket == "retrieval":
            self.retrieval_latency_ms_p50 = round(p50, 2)
        else:
            self.governance_latency_ms_p50 = round(p50, 2)

    def to_dict(self) -> Dict[str, Any]:
        accept_rate = (
            round(self.governance_accepted / max(1, self.governance_total), 4)
            if self.governance_total
            else 0.0
        )
        return {
            "retrievals_total": self.retrievals_total,
            "governance_total": self.governance_total,
            "governance_accepted": self.governance_accepted,
            "governance_rejected": self.governance_rejected,
            "governance_accept_rate": accept_rate,
            "quarantine_writes": self.quarantine_writes,
            "graph_ingests": self.graph_ingests,
            "sparse_explorations": self.sparse_explorations,
            "errors_total": self.errors_total,
            "last_error": self.last_error,
            "retrieval_latency_ms_p50": self.retrieval_latency_ms_p50,
            "governance_latency_ms_p50": self.governance_latency_ms_p50,
        }


class HGFCTelemetrySink:
    def __init__(self, *, enabled: bool = True, otel_spans: bool = False) -> None:
        self._enabled = enabled
        self._otel = otel_spans
        self.metrics = HGFCTelemetry()

    @contextmanager
    def span(self, name: str, attrs: Optional[Dict[str, Any]] = None) -> Iterator[None]:
        t0 = time.perf_counter()
        try:
            yield
        finally:
            if self._enabled:
                dt = (time.perf_counter() - t0) * 1000
                logger.debug("hgfc.%s ms=%.2f attrs=%s", name, dt, attrs or {})

    @asynccontextmanager
    async def trace(
        self,
        name: str,
        *,
        workflow_id: Optional[str] = None,
    ) -> AsyncIterator[None]:
        """Optional distributed trace + local timing span."""
        t0 = time.perf_counter()
        try:
            if self._otel:
                try:
                    from orion_distributed_core.telemetry.tracing import span as otel_span

                    with otel_span(f"orion.hgfc.{name}", workflow_id=workflow_id):
                        yield
                except ImportError:
                    yield
            else:
                yield
        finally:
            dt = (time.perf_counter() - t0) * 1000
            if self._enabled:
                logger.debug(
                    "hgfc.trace.%s ms=%.2f workflow=%s", name, dt, workflow_id or ""
                )
