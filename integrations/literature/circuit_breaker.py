from __future__ import annotations

import logging
import os
import threading
import time
from typing import Any, Callable, Dict, Optional, TypeVar

logger = logging.getLogger("orion.literature.circuit")

T = TypeVar("T")

_REGISTRY: Dict[str, "CircuitBreaker"] = {}
_REGISTRY_LOCK = threading.Lock()


class CircuitOpenError(RuntimeError):
    """Provider temporarily disabled after repeated failures."""


class CircuitBreaker:
    """
    Closed/open circuit: soft failures increment toward threshold, then block for cooldown.
    `force_open` immediately blocks (e.g. HTTP 403) without waiting for soft failures.
    """

    def __init__(self, name: str, failure_threshold: int = 5, cooldown_seconds: float = 120.0) -> None:
        self.name = name
        self.failure_threshold = max(1, failure_threshold)
        self.cooldown_seconds = max(10.0, cooldown_seconds)
        self._lock = threading.Lock()
        self._failures = 0
        self._open_until: float = 0.0

    def reset(self) -> None:
        with self._lock:
            self._failures = 0
            self._open_until = 0.0

    def _should_block(self) -> bool:
        return time.monotonic() < self._open_until

    def is_circuit_open(self) -> bool:
        with self._lock:
            return self._should_block()

    def force_open(self, cooldown_seconds: Optional[float] = None, *, reason: str = "") -> None:
        """Immediately open the circuit (e.g. non-retryable 403)."""
        cd = float(cooldown_seconds if cooldown_seconds is not None else self.cooldown_seconds)
        cd = max(10.0, cd)
        with self._lock:
            self._open_until = time.monotonic() + cd
            self._failures = 0
        extra = f" reason={reason}" if reason else ""
        logger.error("circuit_force_open provider=%s cooldown_s=%.0f%s", self.name, cd, extra)

    def note_success(self) -> None:
        with self._lock:
            self._failures = 0

    def note_soft_failure(self) -> bool:
        """
        Count a retryable / transport failure toward opening the circuit.
        Returns True if the circuit just tripped.
        """
        with self._lock:
            self._failures += 1
            if self._failures >= self.failure_threshold:
                self._open_until = time.monotonic() + self.cooldown_seconds
                self._failures = 0
                logger.error(
                    "circuit_tripped provider=%s failures>=%s cooldown_s=%.0f",
                    self.name,
                    self.failure_threshold,
                    self.cooldown_seconds,
                )
                return True
        return False

    def call(self, fn: Callable[[], T], *, on_open_return: Optional[T] = None) -> Optional[T]:
        with self._lock:
            if self._should_block():
                logger.warning("circuit_open provider=%s until=%.0f", self.name, self._open_until)
                if on_open_return is not None:
                    return on_open_return
                raise CircuitOpenError(f"Circuit open for {self.name}")
        try:
            result = fn()
            with self._lock:
                self._failures = 0
            return result
        except Exception:
            with self._lock:
                self._failures += 1
                if self._failures >= self.failure_threshold:
                    self._open_until = time.monotonic() + self.cooldown_seconds
                    logger.error(
                        "circuit_tripped provider=%s failures=%s cooldown_s=%.0f",
                        self.name,
                        self._failures,
                        self.cooldown_seconds,
                    )
                    self._failures = 0
            raise


def get_breaker(
    name: str,
    failure_threshold: Optional[int] = None,
    cooldown_seconds: Optional[float] = None,
) -> CircuitBreaker:
    with _REGISTRY_LOCK:
        if name not in _REGISTRY:
            if name == "semantic_scholar":
                ft = int(
                    failure_threshold
                    if failure_threshold is not None
                    else os.getenv("ORION_S2_SOFT_FAILURE_THRESHOLD", "5")
                )
                cd = float(
                    cooldown_seconds
                    if cooldown_seconds is not None
                    else os.getenv("ORION_S2_COOLDOWN_SECONDS", "900")
                )
            else:
                ft = failure_threshold or int(os.getenv("ORION_LIT_CB_FAILURES", "5"))
                cd = cooldown_seconds or float(os.getenv("ORION_LIT_CB_COOLDOWN_S", "120"))
            _REGISTRY[name] = CircuitBreaker(name, ft, cd)
        return _REGISTRY[name]
