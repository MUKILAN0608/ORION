"""Lightweight telemetry for semantic memory operations."""

from __future__ import annotations

import logging
import time
from contextlib import contextmanager
from typing import Any, Dict, Iterator, Optional

from orion_semantic_memory.config import SemanticMemoryConfig
from orion_semantic_memory.models import MemoryTelemetry

logger = logging.getLogger("orion.semmem.telemetry")


class MemoryTelemetrySink:
    def __init__(self, cfg: SemanticMemoryConfig) -> None:
        self._cfg = cfg
        self.metrics = MemoryTelemetry()

    @contextmanager
    def span(self, name: str, attrs: Optional[Dict[str, Any]] = None) -> Iterator[None]:
        t0 = time.perf_counter()
        try:
            yield
        finally:
            dt = (time.perf_counter() - t0) * 1000
            if self._cfg.telemetry_enabled:
                logger.debug("semmem.%s ms=%.2f attrs=%s", name, dt, attrs or {})
