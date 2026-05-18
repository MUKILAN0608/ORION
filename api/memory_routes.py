"""Professional ORION unified memory API — L0–L4 tiers, health, retrieve, store."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api/memory", tags=["professional-memory"])


class MemoryRetrieveRequest(BaseModel):
    topic: str = Field(..., min_length=3)
    user_id: str = ""
    workflow_id: str = ""
    top_k: int = 4
    ranked_refs: Optional[List[Dict[str, Any]]] = None


class MemoryStoreRequest(BaseModel):
    topic: str
    user_id: str = ""
    workflow_id: str = ""
    report: str = ""
    plan: str = ""
    evaluation: Any = ""
    literature_summary: str = ""
    gap_dossier: str = ""
    ontology_registry_key: str = ""


@router.get("/architecture")
async def memory_architecture() -> Dict[str, Any]:
    from orion_memory.integration import get_professional_memory

    return get_professional_memory().architecture_overview()


@router.get("/health")
async def unified_memory_health() -> Dict[str, Any]:
    from orion_memory.integration import professional_memory_health

    report = await professional_memory_health()
    return report.to_dict()


@router.post("/retrieve")
async def unified_memory_retrieve(body: MemoryRetrieveRequest) -> Dict[str, Any]:
    from orion_memory.integration import professional_retrieve_context

    result = await professional_retrieve_context(
        topic=body.topic,
        user_id=body.user_id,
        workflow_id=body.workflow_id,
        top_k=body.top_k,
        ranked_refs=body.ranked_refs,
    )
    return result.to_dict()


@router.post("/store")
async def unified_memory_store(body: MemoryStoreRequest) -> Dict[str, Any]:
    from orion_memory.integration import professional_store_cycle

    if not body.workflow_id:
        raise HTTPException(status_code=400, detail="workflow_id required for episodic store")
    result = await professional_store_cycle(
        topic=body.topic,
        user_id=body.user_id,
        workflow_id=body.workflow_id,
        report=body.report,
        plan=body.plan,
        evaluation=body.evaluation,
        literature_summary=body.literature_summary,
        gap_dossier=body.gap_dossier,
        ontology_registry_key=body.ontology_registry_key,
    )
    return result.to_dict()


@router.get("/replay/{snapshot_id}")
async def semantic_memory_replay(snapshot_id: str) -> Dict[str, Any]:
    from orion_semantic_memory.integration import get_semantic_memory_engine

    eng = get_semantic_memory_engine()
    if eng is None:
        raise HTTPException(status_code=503, detail="ADSM disabled")
    data = await eng.load_replay(snapshot_id)
    if not data:
        raise HTTPException(status_code=404, detail="Snapshot not found")
    return {"snapshot": data}
