"""Distributed observability — tracing, replay, semantic telemetry."""

from __future__ import annotations

import json
import logging
import time
import uuid
from collections import deque
from dataclasses import dataclass, field
from typing import Any, Deque, Dict, List, Optional

from orion_expansion.config import ExpansionConfig

logger = logging.getLogger("orion.expansion.telemetry")


@dataclass
class SpanRecord:
    trace_id: str
    span_id: str
    name: str
    workflow_id: str
    start_ms: float
    end_ms: float = 0.0
    attributes: Dict[str, Any] = field(default_factory=dict)
    status: str = "ok"


class ExpansionTelemetryHub:
    """In-process telemetry + Kafka export + OTEL-compatible spans."""

    def __init__(self, cfg: Optional[ExpansionConfig] = None) -> None:
        self.cfg = cfg or ExpansionConfig.from_env()
        self._spans: Deque[SpanRecord] = deque(maxlen=10_000)
        self._workflows: Deque[Dict[str, Any]] = deque(maxlen=500)
        self._token_totals: Dict[str, int] = {}
        self._otel = self._init_otel()

    def _init_otel(self) -> bool:
        if not self.cfg.otel_export:
            return False
        try:
            from orion_distributed_core.telemetry.tracing import init_tracing
            from orion_expansion.observability.otel import init_expansion_otel

            init_tracing()
            return init_expansion_otel() or True
        except Exception:
            return False

    async def emit_kafka(self, event_type: str, payload: Dict[str, Any]) -> None:
        try:
            from orion_distributed_core.kafka.orchestration.event_bus import SemanticEventBus

            await SemanticEventBus.get().emit(
                event_type,
                str(payload.get("workflow_id", "expansion")),
                payload=payload,
            )
        except Exception as exc:
            logger.debug("expansion telemetry kafka: %s", exc)

    def start_span(
        self,
        name: str,
        *,
        workflow_id: str = "",
        **attrs: Any,
    ) -> SpanRecord:
        span = SpanRecord(
            trace_id=uuid.uuid4().hex[:16],
            span_id=uuid.uuid4().hex[:8],
            name=name,
            workflow_id=workflow_id,
            start_ms=time.perf_counter() * 1000,
            attributes=dict(attrs),
        )
        self._spans.append(span)
        return span

    def end_span(self, span: SpanRecord, *, status: str = "ok", **attrs: Any) -> None:
        span.end_ms = time.perf_counter() * 1000
        span.status = status
        span.attributes.update(attrs)
        try:
            from orion_expansion.observability.otel import record_workflow_metric

            record_workflow_metric(
                span.name,
                span.end_ms - span.start_ms,
                workflow_id=span.workflow_id,
            )
        except Exception:
            pass

    def record_workflow_snapshot(
        self,
        workflow_id: str,
        *,
        stages: Dict[str, Any],
        swarm_events: Optional[List[Dict[str, Any]]] = None,
        uncertainty_trace: Optional[List[float]] = None,
    ) -> Dict[str, Any]:
        snap = {
            "workflow_id": workflow_id,
            "timestamp": time.time(),
            "stages": stages,
            "swarm_events": swarm_events or [],
            "uncertainty_trace": uncertainty_trace or [],
            "replayable": self.cfg.workflow_replay_enabled,
        }
        self._workflows.append(snap)
        return snap

    def record_tokens(self, workflow_id: str, tokens: int, stage: str = "") -> None:
        key = f"{workflow_id}:{stage}" if stage else workflow_id
        self._token_totals[key] = self._token_totals.get(key, 0) + tokens

    def dashboard_metrics(self) -> Dict[str, Any]:
        recent = list(self._spans)[-200:]
        latencies = [
            s.end_ms - s.start_ms for s in recent if s.end_ms > s.start_ms
        ]
        avg_lat = sum(latencies) / max(len(latencies), 1)
        by_name: Dict[str, int] = {}
        for s in recent:
            by_name[s.name] = by_name.get(s.name, 0) + 1
        bottlenecks = sorted(by_name.items(), key=lambda x: -x[1])[:8]
        return {
            "span_count": len(self._spans),
            "workflow_snapshots": len(self._workflows),
            "avg_span_latency_ms": round(avg_lat, 2),
            "orchestration_bottlenecks": [{"stage": k, "count": v} for k, v in bottlenecks],
            "token_totals": dict(list(self._token_totals.items())[-20:]),
            "otel_active": self._otel,
            "prometheus_endpoint_hint": "/api/expansion/metrics",
            "jaeger_hint": "ORION_OTEL_ENABLED + Jaeger collector",
        }

    def replay_workflow(self, workflow_id: str) -> Optional[Dict[str, Any]]:
        for w in reversed(self._workflows):
            if w.get("workflow_id") == workflow_id:
                return w
        return None

    def export_trace_json(self, workflow_id: str) -> str:
        spans = [s for s in self._spans if s.workflow_id == workflow_id]
        return json.dumps(
            [
                {
                    "trace_id": s.trace_id,
                    "span_id": s.span_id,
                    "name": s.name,
                    "latency_ms": s.end_ms - s.start_ms if s.end_ms else 0,
                    "attributes": s.attributes,
                    "status": s.status,
                }
                for s in spans
            ],
            default=str,
        )
