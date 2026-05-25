from __future__ import annotations

import os
import random
import threading
import time


class GlobalSemanticScholarGate:
    """Minimum spacing between Semantic Scholar HTTP calls (cloud / WAF safe)."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._last = 0.0
        raw = os.getenv("ORION_S2_MIN_INTERVAL", "").strip() or os.getenv("ORION_S2_MIN_INTERVAL_SECONDS", "").strip()
        has_key = bool(os.getenv("SEMANTIC_SCHOLAR_API_KEY", "").strip())
        # Unauthenticated pool is heavily shared; authenticated keys are commonly limited to ~1 RPS introductory tier.
        default_interval = "1.05" if has_key else "3"
        self._min_interval = max(0.5, float(raw or default_interval))

    def acquire(self) -> None:
        with self._lock:
            now = time.monotonic()
            gap = now - self._last
            interval = self._min_interval
            try:
                from config.pipeline_performance import pipeline_power_execution

                if pipeline_power_execution():
                    raw = os.getenv("ORION_POWER_S2_MIN_INTERVAL", "").strip()
                    if raw:
                        interval = max(0.5, float(raw))
                    elif not os.getenv("SEMANTIC_SCHOLAR_API_KEY", "").strip():
                        interval = max(0.5, float(os.getenv("ORION_POWER_S2_MIN_INTERVAL_NO_KEY", "1.2")))
            except ImportError:
                pass
            need = interval - gap
            if need > 0:
                jitter_cap = min(1.25, max(0.15, interval * 0.2))
                need += random.uniform(0.0, jitter_cap)
                time.sleep(need)
            self._last = time.monotonic()


S2_GATE = GlobalSemanticScholarGate()
