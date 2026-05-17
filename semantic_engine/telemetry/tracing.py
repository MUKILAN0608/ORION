"""OpenTelemetry-compatible tracing (optional)."""

from __future__ import annotations

import contextlib
import logging
import time
import uuid
from typing import Any, Dict, Generator, Optional

from semantic_engine.config import get_config

logger = logging.getLogger("orion.qipsr.telemetry")

_tracer = None


def get_tracer():
    global _tracer
    cfg = get_config()
    if _tracer is not None:
        return _tracer
    if not cfg.enable_opentelemetry:
        return None
    try:
        from opentelemetry import trace  # type: ignore
        from opentelemetry.sdk.trace import TracerProvider  # type: ignore
        from opentelemetry.sdk.resources import Resource  # type: ignore

        provider = TracerProvider(resource=Resource.create({"service.name": cfg.service_name}))
        trace.set_tracer_provider(provider)
        _tracer = trace.get_tracer(cfg.service_name)
        return _tracer
    except Exception as exc:
        logger.debug("OpenTelemetry unavailable: %s", exc)
        return None


@contextlib.contextmanager
def trace_span(name: str, attributes: Optional[Dict[str, Any]] = None) -> Generator[Dict[str, Any], None, None]:
    tracer = get_tracer()
    span_id = uuid.uuid4().hex[:16]
    ctx: Dict[str, Any] = {"span_id": span_id, "name": name, "attributes": attributes or {}}
    t0 = time.perf_counter()
    if tracer:
        with tracer.start_as_current_span(name) as span:
            for k, v in (attributes or {}).items():
                span.set_attribute(k, str(v))
            yield ctx
            ctx["duration_ms"] = round((time.perf_counter() - t0) * 1000, 2)
    else:
        try:
            yield ctx
        finally:
            ctx["duration_ms"] = round((time.perf_counter() - t0) * 1000, 2)
            logger.debug("span %s %sms", name, ctx["duration_ms"])
