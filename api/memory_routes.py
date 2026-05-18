"""HTTP surface for semantic memory health, readiness, and replay."""

from __future__ import annotations

from typing import Any, Dict, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/api/memory", tags=["semantic-memory"])


class SemanticMemoryHealthResponse(BaseModel):
    enabled: bool
    status: str
    schema_version: Optional[str] = None
    redis_ping: Optional[bool] = None
    redis_configured: Optional[bool] = None
    backends: Optional[Dict[str, Any]] = None
    metrics: Optional[Dict[str, Any]] = None
    detail: Optional[str] = None


class ReplayResponse(BaseModel):
    snapshot: Dict[str, Any]


@router.get("/health", response_model=SemanticMemoryHealthResponse)
async def semantic_memory_health() -> SemanticMemoryHealthResponse:
    from orion_semantic_memory.config import get_semantic_memory_config
    from orion_semantic_memory.integration import get_semantic_memory_engine

    cfg = get_semantic_memory_config()
    if not cfg.enabled:
        return SemanticMemoryHealthResponse(enabled=False, status="disabled")
    eng = get_semantic_memory_engine()
    if eng is None:
        return SemanticMemoryHealthResponse(enabled=False, status="unavailable")
    probe = await eng.health_check()
    return SemanticMemoryHealthResponse(
        enabled=True,
        status="ok" if (not probe.get("redis_configured") or probe.get("redis_ping")) else "degraded",
        schema_version=str(probe.get("schema_version")),
        redis_ping=probe.get("redis_ping"),
        redis_configured=probe.get("redis_configured"),
        backends=probe.get("backends"),
        metrics=probe.get("metrics"),
        detail=probe.get("redis_error"),
    )


@router.get("/replay/{snapshot_id}", response_model=ReplayResponse)
async def semantic_memory_replay(snapshot_id: str) -> ReplayResponse:
    from orion_semantic_memory.integration import get_semantic_memory_engine

    eng = get_semantic_memory_engine()
    if eng is None:
        raise HTTPException(status_code=503, detail="Semantic memory disabled")
    data = await eng.load_replay(snapshot_id)
    if not data:
        raise HTTPException(status_code=404, detail="Snapshot not found")
    return ReplayResponse(snapshot=data)
