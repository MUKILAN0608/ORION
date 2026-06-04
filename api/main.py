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
from api.payload_utils import json_safe, trim_api_payload
from api.schemas import (
    BriefingChatRequest,
    BriefingChatResponse,
    VNextJobStartResponse,
    VNextJobStatusResponse,
    VNextRunRequest,
    VNextRunResponse,
)
from api.vnext_jobs import JOB_STORE
from api.vnext_runner import execute_vnext_run
from api.semantic_routes import router as semantic_router
from api.saas_routes import router as saas_router
from api.expansion_routes import router as expansion_router
from orion_distributed_core.bootstrap import shutdown_distributed, startup_distributed


def _json_safe(obj: Any) -> Any:
    return json_safe(obj)


def _trim_api_payload(result: Dict[str, Any]) -> Dict[str, Any]:
    return trim_api_payload(result)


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
    import asyncio

    try:
        from orion_distributed_core.kafka.orchestration.event_bus import SemanticEventBus

        bus = SemanticEventBus.get()
        if hasattr(bus, "pause_kafka_consumers"):
            await asyncio.wait_for(bus.pause_kafka_consumers(), timeout=8.0)
    except Exception:
        pass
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
    try:
        await asyncio.wait_for(shutdown_distributed(), timeout=12.0)
    except Exception:
        pass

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
    response = await execute_vnext_run(body)
    if response.status == "error":
        raise HTTPException(
            status_code=504 if "timeout" in (response.error or "").lower() else 500,
            detail={
                "status": "error",
                "error": response.error,
                "elapsed_seconds": response.elapsed_seconds,
            },
        )
    return response


@app.post("/api/vnext/run/async", response_model=VNextJobStartResponse)
async def run_vnext_async(body: VNextRunRequest) -> VNextJobStartResponse:
    topic = (body.topic or "").strip()
    if not topic:
        raise HTTPException(status_code=400, detail="topic is required")
    job = await JOB_STORE.create(body)
    return VNextJobStartResponse(job_id=job.job_id, status="running", topic=topic)


@app.get("/api/vnext/run/status/{job_id}", response_model=VNextJobStatusResponse)
async def run_vnext_status(job_id: str) -> VNextJobStatusResponse:
    job = await JOB_STORE.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="job not found")
    resp = job.response
    return VNextJobStatusResponse(
        job_id=job.job_id,
        status=job.status,
        topic=job.topic,
        progress_hint=job.progress_hint,
        result=resp.result if resp else None,
        error=job.error or (resp.error if resp else None),
        elapsed_seconds=resp.elapsed_seconds if resp else None,
    )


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
