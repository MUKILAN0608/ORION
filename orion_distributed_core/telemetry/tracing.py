"""OpenTelemetry hooks for distributed orchestration."""

from __future__ import annotations

import logging
from contextlib import contextmanager
from typing import Any, Generator, Optional

from orion_distributed_core.config import get_config

logger = logging.getLogger("orion.telemetry")

_tracer: Any = None


def init_tracing(service_name: str = "orion-distributed") -> bool:
    global _tracer
    if not get_config().enable_opentelemetry:
        return False
    try:
        from opentelemetry import trace
        from opentelemetry.sdk.resources import Resource
        from opentelemetry.sdk.trace import TracerProvider
        from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter

        resource = Resource.create({"service.name": service_name})
        provider = TracerProvider(resource=resource)
        provider.add_span_processor(BatchSpanProcessor(ConsoleSpanExporter()))
        trace.set_tracer_provider(provider)
        _tracer = trace.get_tracer(service_name)
        logger.info("OpenTelemetry tracing initialized for %s", service_name)
        return True
    except Exception as exc:
        logger.warning("OpenTelemetry init skipped: %s", exc)
        return False


def get_tracer() -> Any:
    global _tracer
    if _tracer is None:
        init_tracing()
    try:
        from opentelemetry import trace

        return trace.get_tracer("orion-distributed")
    except Exception:
        return None


@contextmanager
def span(name: str, workflow_id: Optional[str] = None) -> Generator[None, None, None]:
    tracer = get_tracer()
    if tracer is None:
        yield
        return
    with tracer.start_as_current_span(name) as sp:
        if workflow_id and sp:
            sp.set_attribute("orion.workflow_id", workflow_id)
        yield
