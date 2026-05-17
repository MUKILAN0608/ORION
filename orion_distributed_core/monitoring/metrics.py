"""Lightweight orchestration metrics (Prometheus-ready hooks)."""

from __future__ import annotations

from typing import Any, Dict

_count: Dict[str, int] = {}


def increment(metric: str, value: int = 1) -> None:
    _count[metric] = _count.get(metric, 0) + value


def snapshot() -> Dict[str, Any]:
    return dict(_count)
