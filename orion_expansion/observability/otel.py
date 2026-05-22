"""OpenTelemetry + Prometheus exporters for expansion telemetry."""

from __future__ import annotations

import logging
import os
from typing import Any, Dict, Optional

logger = logging.getLogger("orion.expansion.otel")

_initialized = False
_meter = None
_counters: Dict[str, Any] = {}
_histograms: Dict[str, Any] = {}


def init_expansion_otel(service_name: str = "orion-expansion") -> bool:
    global _initialized, _meter
    if _initialized:
        return True
    if os.getenv("ORION_EXPANSION_OTEL", "true").strip().lower() in {"0", "false", "no"}:
        return False

    try:
        from opentelemetry import metrics, trace
        from opentelemetry.sdk.metrics import MeterProvider
        from opentelemetry.sdk.resources import Resource
        from opentelemetry.sdk.trace import TracerProvider
        from opentelemetry.sdk.trace.export import BatchSpanProcessor

        resource = Resource.create(
            {
                "service.name": service_name,
                "service.version": os.getenv("ORION_VERSION", "1.0.0"),
            }
        )

        # Traces
        tp = TracerProvider(resource=resource)
        exporters = []

        otlp_endpoint = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "").strip()
        if otlp_endpoint:
            from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import (
                OTLPSpanExporter,
            )

            exporters.append(OTLPSpanExporter(endpoint=otlp_endpoint, insecure=True))

        jaeger_host = os.getenv("ORION_JAEGER_AGENT_HOST", "").strip()
        if jaeger_host:
            from opentelemetry.exporter.jaeger.thrift import JaegerExporter

            exporters.append(
                JaegerExporter(
                    agent_host_name=jaeger_host,
                    agent_port=int(os.getenv("ORION_JAEGER_AGENT_PORT", "6831")),
                )
            )

        if not exporters:
            from opentelemetry.sdk.trace.export import ConsoleSpanExporter

            exporters.append(ConsoleSpanExporter())

        for exp in exporters:
            tp.add_span_processor(BatchSpanProcessor(exp))
        trace.set_tracer_provider(tp)

        # Metrics (Prometheus)
        if os.getenv("ORION_EXPANSION_PROMETHEUS", "true").strip().lower() in {
            "1",
            "true",
            "yes",
        }:
            try:
                from opentelemetry.exporter.prometheus import PrometheusMetricReader
                from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader

                reader = PrometheusMetricReader()
                mp = MeterProvider(resource=resource, metric_readers=[reader])
            except ImportError:
                mp = MeterProvider(resource=resource)
        else:
            mp = MeterProvider(resource=resource)

        metrics.set_meter_provider(mp)
        _meter = metrics.get_meter(service_name)

        _counters["workflows"] = _meter.create_counter(
            "orion_expansion_workflows_total", description="Expansion workflows processed"
        )
        _histograms["latency"] = _meter.create_histogram(
            "orion_expansion_stage_latency_ms", description="Stage latency ms"
        )
        _initialized = True
        logger.info("Expansion OTEL initialized (exporters=%s)", len(exporters))
        return True
    except Exception as exc:
        logger.warning("Expansion OTEL init failed: %s", exc)
        return False


def record_workflow_metric(stage: str, latency_ms: float, workflow_id: str = "") -> None:
    if not _initialized:
        init_expansion_otel()
    if _counters.get("workflows"):
        _counters["workflows"].add(1, {"stage": stage})
    if _histograms.get("latency"):
        _histograms["latency"].record(latency_ms, {"stage": stage})


def expansion_tracer():
    try:
        from opentelemetry import trace

        return trace.get_tracer("orion-expansion")
    except Exception:
        return None


def prometheus_metrics_text() -> str:
    try:
        from prometheus_client import REGISTRY, generate_latest

        return generate_latest(REGISTRY).decode("utf-8")
    except Exception:
        return "# prometheus_client not installed\n"
