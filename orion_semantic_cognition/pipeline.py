"""Formal HGFC pipeline stages with timing — Vector → Graph → Govern → Evolve."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class PipelineStageResult:
    stage: str
    ok: bool
    latency_ms: float
    detail: Dict[str, Any] = field(default_factory=dict)


@dataclass
class HGFCPipelineTrace:
    workflow_id: str
    stages: List[PipelineStageResult] = field(default_factory=list)
    started_ts: float = field(default_factory=time.time)

    def add(self, stage: str, ok: bool, latency_ms: float, **detail: Any) -> None:
        self.stages.append(
            PipelineStageResult(stage=stage, ok=ok, latency_ms=latency_ms, detail=detail)
        )

    def to_dict(self) -> Dict[str, Any]:
        total_ms = sum(s.latency_ms for s in self.stages)
        return {
            "workflow_id": self.workflow_id,
            "total_latency_ms": round(total_ms, 2),
            "stages": [
                {
                    "stage": s.stage,
                    "ok": s.ok,
                    "latency_ms": round(s.latency_ms, 2),
                    **s.detail,
                }
                for s in self.stages
            ],
        }


class StageTimer:
    def __init__(self) -> None:
        self._t0 = time.perf_counter()

    def elapsed_ms(self) -> float:
        return (time.perf_counter() - self._t0) * 1000
