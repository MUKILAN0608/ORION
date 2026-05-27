"""FastAPI server for ORION vNext — backs the React UI."""

from __future__ import annotations

import asyncio
import json
import math
import os
import time
import traceback
from pathlib import Path
from typing import Any, Dict

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

try:
    from dotenv import load_dotenv

    _env = Path(__file__).resolve().parent.parent / ".env"
    if _env.is_file():
        load_dotenv(_env, override=False)
    else:
        load_dotenv(override=False)
except Exception:
    pass

from api.distributed_routes import router as distributed_router
from api.memory_routes import router as memory_router
from api.cognition_routes import router as cognition_router
from api.mcp_routes import router as mcp_router
from api.swarm_routes import router as swarm_router
from api.schemas import (
    BriefingChatRequest,
    BriefingChatResponse,
    VNextRunRequest,
    VNextRunResponse,
)
from api.semantic_routes import router as semantic_router
from api.saas_routes import router as saas_router
from api.expansion_routes import router as expansion_router
from orion_distributed_core.bootstrap import shutdown_distributed, startup_distributed
from orion_vnext_system import run_orion_vnext


def _json_default(value: Any) -> Any:
    if isinstance(value, float):
        if not math.isfinite(value):
            return 0.0
    return str(value)


def _json_safe(obj: Any) -> Any:
    return json.loads(json.dumps(obj, default=_json_default, ensure_ascii=True, allow_nan=False))


def _trim_api_payload(result: Dict[str, Any]) -> Dict[str, Any]:
    """Keep HTTP responses bounded so the UI receives a response after long runs."""
    if not result or os.getenv("ORION_API_TRIM_RESPONSE", "true").lower() not in {
        "1",
        "true",
        "yes",
        "on",
    }:
        return result
    out = dict(result)
    max_refs = int(os.getenv("ORION_API_MAX_RANKED_REFS", "60"))
    refs = list(out.get("ranked_references") or out.get("literature_references") or [])
    if max_refs > 0 and len(refs) > max_refs:
        out["ranked_references"] = refs[:max_refs]
        out["literature_references"] = refs[:max_refs]
    max_chars = int(os.getenv("ORION_API_MAX_FIELD_CHARS", "80000"))
    for key, val in list(out.items()):
        if isinstance(val, str) and len(val) > max_chars:
            out[key] = val[: max_chars - 40] + "\n\n...(truncated for API response)..."
    return out


app = FastAPI(
    title="ORION vNext API",
    version="1.0.0",
    description="ORION vNext + quantum-inspired probabilistic semantic reasoning (QIPSR).",
)
app.include_router(semantic_router)
app.include_router(distributed_router)
app.include_router(memory_router)
app.include_router(cognition_router)
app.include_router(mcp_router)
app.include_router(swarm_router)
app.include_router(saas_router)
app.include_router(expansion_router)


@app.on_event("startup")
async def _preload_qipsr() -> None:
    try:
        from agents.quantum_nlp_service import preload_quantum_nlp

        if preload_quantum_nlp():
            import logging

            logging.getLogger("orion.qipsr").info("QIPSR embedding model preloaded")
    except Exception:
        pass
    await startup_distributed()
    try:
        from orion_expansion.observability.otel import init_expansion_otel

        init_expansion_otel()
    except Exception:
        pass
    try:
        from orion_semantic_memory.backends.neo4j_client import ensure_neo4j_schema

        if await ensure_neo4j_schema():
            import logging

            logging.getLogger("orion.neo4j").info("Neo4j Aura schema ready")
    except Exception:
        pass


@app.on_event("shutdown")
async def _shutdown_distributed() -> None:
    try:
        from orion_semantic_memory.integration import shutdown_semantic_memory_engine

        await shutdown_semantic_memory_engine()
    except Exception:
        pass
    try:
        from orion_semantic_cognition.integration import shutdown_hgfc_engine

        await shutdown_hgfc_engine()
    except Exception:
        pass
    try:
        from orion_expansion.integration import shutdown_expansion_engine

        await shutdown_expansion_engine()
    except Exception:
        pass
    try:
        from orion_semantic_memory.backends.neo4j_client import close_neo4j_driver

        await close_neo4j_driver()
    except Exception:
        pass
    await shutdown_distributed()

_cors_origins = os.getenv(
    "ORION_CORS_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000",
).split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in _cors_origins if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


_FRONTEND_DIST = Path(__file__).resolve().parent.parent / "frontend" / "dist"


@app.get("/health")
async def health() -> Dict[str, Any]:
    out: Dict[str, Any] = {"status": "ok", "service": "orion-vnext-api"}
    try:
        from gemini_client import gemini_api_status

        out["gemini"] = gemini_api_status()
        if not out["gemini"].get("ok"):
            out["status"] = "degraded"
    except Exception as exc:
        out["gemini"] = {"ok": False, "error": str(exc)}
        out["status"] = "degraded"
    return out


@app.get("/api/config")
async def config() -> Dict[str, Any]:
    from orion_distributed_core.config import get_config

    cfg = get_config()
    return {
        "agent_modes": ["hybrid", "normal", "powerful"],
        "default_strict_domain_lock": True,
        "distributed": {
            "enabled": cfg.enabled,
            "kafka": cfg.kafka_use_kafka,
            "websocket": cfg.enable_websocket,
        },
    }


@app.post("/api/vnext/run", response_model=VNextRunResponse)
async def run_vnext(body: VNextRunRequest) -> VNextRunResponse:
    topic = (body.topic or "").strip()
    if not topic:
        raise HTTPException(status_code=400, detail="topic is required")

    started = time.perf_counter()
    run_timeout = float(os.getenv("ORION_VNEXT_RUN_TIMEOUT_SEC", "3600"))
    import logging

    log = logging.getLogger("orion.api")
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
        try:
            safe = _json_safe(_trim_api_payload(result))
        except Exception as json_exc:
            log.exception("vnext run JSON sanitize failed api_elapsed=%.1fs", elapsed)
            minimal = {
                "topic": topic,
                "final_report": str(result.get("final_report") or result.get("research_proposal_markdown") or ""),
                "gap_dossier": str(result.get("gap_dossier") or ""),
                "plan": str(result.get("plan") or ""),
                "ranked_references": list(result.get("ranked_references") or [])[:20],
                "research_pipeline_warnings": list(result.get("research_pipeline_warnings") or [])
                + [f"api_json_sanitize:{json_exc}"],
                "execution_gate_halted": result.get("execution_gate_halted"),
            }
            safe = _json_safe(_trim_api_payload(minimal))
        if not safe:
            raise HTTPException(
                status_code=500,
                detail={
                    "status": "error",
                    "error": "Pipeline completed but API payload was empty.",
                    "elapsed_seconds": elapsed,
                },
            )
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
        return VNextRunResponse(
            status="ok",
            result=safe,
            elapsed_seconds=elapsed,
        )
    except asyncio.TimeoutError:
        elapsed = round(time.perf_counter() - started, 3)
        raise HTTPException(
            status_code=504,
            detail={
                "status": "error",
                "error": f"Pipeline exceeded {run_timeout:.0f}s server timeout. Start a new run or increase ORION_VNEXT_RUN_TIMEOUT_SEC.",
                "elapsed_seconds": elapsed,
            },
        )
    except Exception as exc:
        elapsed = round(time.perf_counter() - started, 3)
        if str(exc).startswith("ORION_HARD_FAIL:"):
            log.error("vnext run HARD_FAIL api_elapsed=%.1fs error=%s", elapsed, exc)
            raise HTTPException(
                status_code=422,
                detail={
                    "status": "hard_fail",
                    "error": str(exc),
                    "elapsed_seconds": elapsed,
                },
            ) from exc
        log.exception("vnext run FAILED api_elapsed=%.1fs", elapsed)
        detail = str(exc)
        if os.getenv("ORION_API_DEBUG", "false").lower() in {"1", "true", "yes"}:
            detail = f"{exc}\n{traceback.format_exc()}"
        raise HTTPException(
            status_code=500,
            detail={"status": "error", "error": detail, "elapsed_seconds": elapsed},
        ) from exc


@app.post("/api/vnext/briefing", response_model=BriefingChatResponse)
async def briefing_chat(body: BriefingChatRequest) -> BriefingChatResponse:
    """Interactive briefing analyst — explains gaps, methodology, and literature limits."""
    msg = (body.message or "").strip()
    if not msg:
        raise HTTPException(status_code=400, detail="message is required")
    topic = (body.topic or "Research").strip()
    ctx = body.context or {}
    gap = str(ctx.get("gap_dossier") or "")[:2000]
    summary = str(ctx.get("executive_summary") or "")[:2000]
    method = str(ctx.get("research_proposal_markdown") or "")[:2000]
    novelty = str(ctx.get("novelty_validation") or "")[:800]
    ref_n = ctx.get("ref_count", 0)
    prompt = (
        "You are ORION Briefing Agent — a senior research analyst speaking to the principal investigator.\n"
        "Answer clearly in 2–5 sentences. Focus on: research findings, proposed methodology, "
        "what prior literature lacks or under-addresses, and actionable gaps. "
        "Do NOT mention domain locks, ontology governance, internal validators, or system configuration.\n\n"
        f"Mission: {topic}\n"
        f"Sources indexed: {ref_n}\n"
        f"Gap dossier excerpt:\n{gap}\n\n"
        f"Executive summary excerpt:\n{summary}\n\n"
        f"Methodology excerpt:\n{method}\n\n"
        f"Novelty:\n{novelty}\n\n"
        f"User question: {msg}\n\n"
        "Reply:"
    )
    try:
        from gemini_client import ask_gemini

        reply = ask_gemini(
            prompt=prompt,
            generation_config={"temperature": 0.35, "max_output_tokens": 512},
            model_name="gemini-1.5-flash",
        )
        return BriefingChatResponse(reply=(reply or "").strip())
    except Exception as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


if _FRONTEND_DIST.is_dir():
    app.mount("/", StaticFiles(directory=str(_FRONTEND_DIST), html=True), name="ui")


def main() -> None:
    import uvicorn

    host = os.getenv("ORION_API_HOST", "127.0.0.1")
    port = int(os.getenv("ORION_API_PORT", "8000"))
    uvicorn.run(
        "api.main:app",
        host=host,
        port=port,
        reload=os.getenv("ORION_API_RELOAD", "false").lower() in {"1", "true", "yes"},
    )


if __name__ == "__main__":
    main()
