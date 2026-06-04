"""Shared vNext execution helpers for sync and background API routes."""

from __future__ import annotations

import asyncio
import logging
import os
import time
from typing import Any, Dict

from api.schemas import VNextRunRequest, VNextRunResponse
from orion_vnext_system import run_orion_vnext

log = logging.getLogger("orion.api")


def _sanitize_result(topic: str, result: Dict[str, Any]) -> Dict[str, Any]:
    from api.payload_utils import (
        json_safe,
        sanitize_domain_immutability_payload,
        scrub_visible_orchestration_leakage,
        trim_api_payload,
    )

    try:
        safe = json_safe(
            trim_api_payload(
                scrub_visible_orchestration_leakage(sanitize_domain_immutability_payload(result))
            )
        )
        if safe:
            return safe
    except Exception as json_exc:
        log.exception("vnext JSON sanitize failed topic=%s", topic[:80])
        minimal = {
            "topic": topic,
            "final_report": str(
                result.get("final_report") or result.get("research_proposal_markdown") or ""
            ),
            "gap_dossier": str(result.get("gap_dossier") or ""),
            "plan": str(result.get("plan") or ""),
            "ranked_references": list(result.get("ranked_references") or [])[:20],
            "research_pipeline_warnings": list(result.get("research_pipeline_warnings") or [])
            + [f"api_json_sanitize:{json_exc}"],
            "execution_gate_halted": result.get("execution_gate_halted"),
        }
        return json_safe(
            trim_api_payload(
                scrub_visible_orchestration_leakage(sanitize_domain_immutability_payload(minimal))
            )
        )
    return {}


def _degraded_result(topic: str, error: str, *, partial: Dict[str, Any] | None = None) -> Dict[str, Any]:
    base = dict(partial or {})
    warnings = list(base.get("research_pipeline_warnings") or [])
    warnings.append(f"pipeline_degraded:{error[:240]}")
    report = str(base.get("final_report") or base.get("research_proposal_markdown") or "").strip()
    if not report:
        report = (
            f"# {topic}\n\n"
            "ORION completed this run in degraded mode after an internal recovery event.\n\n"
            f"**Note:** {error}\n"
        )
    return {
        "topic": topic,
        "mission": base.get("mission") or f"ORION vNext Mission\n- Topic: {topic}",
        "final_report": report,
        "research_proposal_markdown": base.get("research_proposal_markdown") or report,
        "gap_dossier": base.get("gap_dossier") or "",
        "plan": base.get("plan") or "",
        "ranked_references": list(base.get("ranked_references") or [])[:60],
        "research_pipeline_warnings": warnings,
        "execution_gate_halted": base.get("execution_gate_halted"),
        "profiling": base.get("profiling") or {},
    }


async def execute_vnext_run(body: VNextRunRequest) -> VNextRunResponse:
    topic = (body.topic or "").strip()
    if not topic:
        return VNextRunResponse(status="error", error="topic is required")

    started = time.perf_counter()
    run_timeout = float(os.getenv("ORION_VNEXT_RUN_TIMEOUT_SEC", "3600"))
    kafka_bus = None
    try:
        from orion_distributed_core.config import get_config
        from orion_distributed_core.kafka.orchestration.event_bus import SemanticEventBus

        cfg = get_config()
        if cfg.kafka_use_kafka and cfg.kafka_pause_during_vnext:
            kafka_bus = SemanticEventBus.get()
            await kafka_bus.pause_kafka_consumers()
    except Exception as pause_exc:
        log.debug("kafka consumer pause skipped: %s", pause_exc)
    try:
        from config.pipeline_performance import pipeline_fast_mode, pipeline_power_execution
        from orion_stage_logging import detailed_stage_logs_enabled

        profile = (
            "power"
            if pipeline_power_execution()
            else ("fast" if pipeline_fast_mode() else "standard")
        )
    except ImportError:
        profile = "standard"
        detailed_stage_logs_enabled = lambda: True  # type: ignore

    log.info(
        "vnext run START topic=%s profile=%s detailed_stage_logs=%s timeout=%.0fs",
        topic[:120],
        profile,
        detailed_stage_logs_enabled(),
        run_timeout,
    )
    try:
        result = await asyncio.wait_for(
            run_orion_vnext(
                topic=topic,
                user_id=(body.user_id or "").strip(),
                strict_domain_lock=body.strict_domain_lock,
                agent_mode=body.agent_mode,
                selected_domains=body.selected_domains or [],
                constraints=(body.constraints or "").strip(),
                goals=(body.goals or "").strip(),
            ),
            timeout=run_timeout,
        )
        elapsed = round(time.perf_counter() - started, 3)
        safe = _sanitize_result(topic, result)
        if not safe:
            safe = _degraded_result(topic, "empty_payload_after_pipeline")
        prof = safe.get("profiling") or {}
        stage_sec = prof.get("stage_seconds") or {}
        pipeline_total = float(stage_sec.get("total") or 0)
        log.info(
            "vnext run DONE api_elapsed=%.1fs pipeline_total=%.2fs refs=%d warnings=%d",
            elapsed,
            pipeline_total,
            len(safe.get("ranked_references") or []),
            len(safe.get("research_pipeline_warnings") or []),
        )
        if stage_sec:
            top = sorted(
                ((k, float(v or 0)) for k, v in stage_sec.items() if k != "total"),
                key=lambda kv: -kv[1],
            )[:6]
            for name, sec in top:
                log.info("vnext run STAGE %-28s %.2fs", name, sec)
        return VNextRunResponse(status="ok", result=safe, elapsed_seconds=elapsed)
    except asyncio.TimeoutError:
        elapsed = round(time.perf_counter() - started, 3)
        log.error("vnext run TIMEOUT api_elapsed=%.1fs", elapsed)
        return VNextRunResponse(
            status="error",
            error=f"Pipeline exceeded {run_timeout:.0f}s server timeout.",
            elapsed_seconds=elapsed,
        )
    except Exception as exc:
        elapsed = round(time.perf_counter() - started, 3)
        log.exception("vnext run FAILED api_elapsed=%.1fs error=%s", elapsed, exc)
        # Return degraded success so the UI can still render output instead of a hard failure.
        safe = _sanitize_result(topic, _degraded_result(topic, str(exc)))
        return VNextRunResponse(status="ok", result=safe, elapsed_seconds=elapsed)
    finally:
        if kafka_bus is not None:
            try:
                await kafka_bus.resume_kafka_consumers()
            except Exception as resume_exc:
                log.warning("kafka consumer resume failed: %s", resume_exc)
