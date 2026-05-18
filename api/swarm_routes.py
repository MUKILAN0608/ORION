"""FastAPI routes for ORION Distributed Swarm Intelligence."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from orion_distributed_core.config import get_config
from orion_distributed_core.swarm.clusters import SWARM_CLUSTERS, all_cluster_ids
from orion_distributed_core.swarm.coordinator import get_swarm_coordinator
from orion_distributed_core.swarm.decomposition import SwarmTaskDecomposer
from orion_distributed_core.swarm.registry import get_swarm_registry
from orion_distributed_core.swarm.spawning import DynamicAgentSpawner

router = APIRouter(prefix="/api/swarm", tags=["swarm"])


class SwarmStartRequest(BaseModel):
    topic: str
    parent_workflow_id: Optional[str] = None
    ontology_lock: Dict[str, Any] = Field(default_factory=dict)
    semantic_collapse: Dict[str, Any] = Field(default_factory=dict)
    execute: bool = True
    sandbox_context: str = ""


class SwarmDecomposeRequest(BaseModel):
    topic: str
    workflow_id: str = ""
    ontology_lock: Dict[str, Any] = Field(default_factory=dict)
    semantic_collapse: Dict[str, Any] = Field(default_factory=dict)


class SwarmSpawnRequest(BaseModel):
    cluster_id: str
    count: int = 1
    ontology_tag: str = ""


@router.get("/health")
async def swarm_health() -> Dict[str, Any]:
    cfg = get_config()
    reg = get_swarm_registry()
    return {
        "status": "ok",
        "swarm_enabled": cfg.swarm_enabled,
        "clusters": all_cluster_ids(),
        "registered_agents": len(reg.list_agents()),
        "use_celery": cfg.swarm_use_celery,
        "use_ray": cfg.swarm_use_ray,
        "max_parallel": cfg.swarm_max_parallel,
        "auto_on_vnext": cfg.swarm_auto_on_vnext,
    }


@router.get("/clusters")
async def list_clusters() -> Dict[str, Any]:
    return {
        "clusters": [
            {
                "cluster_id": s.cluster_id,
                "display_name": s.display_name,
                "ontology_tags": list(s.ontology_tags),
                "lead_agent": s.lead_agent,
                "specialists": list(s.specialist_agents),
            }
            for s in SWARM_CLUSTERS.values()
        ]
    }


@router.get("/agents")
async def list_agents(cluster_id: Optional[str] = None) -> Dict[str, Any]:
    agents = get_swarm_registry().list_agents(cluster_id)
    return {
        "count": len(agents),
        "agents": [a.model_dump(mode="json") for a in agents[:100]],
    }


@router.post("/workflows/start")
async def start_swarm_workflow(body: SwarmStartRequest) -> Dict[str, Any]:
    topic = (body.topic or "").strip()
    if not topic:
        raise HTTPException(status_code=400, detail="topic is required")
    cfg = get_config()
    if not cfg.swarm_enabled:
        raise HTTPException(status_code=503, detail="swarm disabled (ORION_SWARM_ENABLED=false)")

    coord = get_swarm_coordinator()
    wf = await coord.start_swarm_workflow(
        topic,
        parent_workflow_id=body.parent_workflow_id,
        ontology_lock=body.ontology_lock,
        semantic_collapse=body.semantic_collapse,
    )
    out: Dict[str, Any] = {
        "workflow_id": wf.workflow_id,
        "mcp_workflow_id": wf.mcp_workflow_id,
        "phase": wf.phase,
        "cluster_ids": wf.cluster_ids,
        "task_count": len(wf.task_ids),
    }
    if body.execute:
        exec_result = await coord.execute_swarm(
            wf.workflow_id,
            sandbox_context=body.sandbox_context,
        )
        out["execution"] = exec_result
    return out


@router.post("/workflows/{workflow_id}/execute")
async def execute_swarm(workflow_id: str, sandbox_context: str = "") -> Dict[str, Any]:
    coord = get_swarm_coordinator()
    try:
        return await coord.execute_swarm(workflow_id, sandbox_context=sandbox_context)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/workflows/{workflow_id}/replay")
async def replay_swarm(workflow_id: str, limit: int = 200) -> Dict[str, Any]:
    return get_swarm_coordinator().replay_workflow(workflow_id, limit=limit)


@router.post("/tasks/decompose")
async def decompose_tasks(body: SwarmDecomposeRequest) -> Dict[str, Any]:
    import uuid

    wf_id = body.workflow_id or f"swarm-{uuid.uuid4()}"
    tasks = SwarmTaskDecomposer().decompose(
        wf_id,
        body.topic,
        ontology_lock=body.ontology_lock,
        semantic_collapse=body.semantic_collapse,
    )
    return {
        "workflow_id": wf_id,
        "task_count": len(tasks),
        "tasks": [t.model_dump(mode="json") for t in tasks],
    }


@router.post("/agents/spawn")
async def spawn_agents(body: SwarmSpawnRequest) -> Dict[str, Any]:
    if body.cluster_id not in SWARM_CLUSTERS:
        raise HTTPException(status_code=400, detail=f"unknown cluster: {body.cluster_id}")
    spawner = DynamicAgentSpawner()
    spawned = spawner.scale_cluster(
        body.cluster_id,
        body.count,
        ontology_tag=body.ontology_tag,
    )
    return {
        "spawned": [s.model_dump(mode="json") for s in spawned],
        "count": len(spawned),
    }
