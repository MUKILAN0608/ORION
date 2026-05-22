"""HTTP API for ORION Advanced Expansion Layer."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api/expansion", tags=["expansion"])


class WorkflowStartRequest(BaseModel):
    topic: str = Field(..., min_length=3)
    workflow_id: str = ""
    ontology_lock: Dict[str, Any] = Field(default_factory=dict)
    routed_agents: List[str] = Field(default_factory=list)


class LiteratureAnalyticsRequest(BaseModel):
    topic: str = ""
    workflow_id: str = ""
    ranked_refs: List[Dict[str, Any]] = Field(default_factory=list)
    ontology_lock: Dict[str, Any] = Field(default_factory=dict)


class MultimodalIndexRequest(BaseModel):
    doc_id: str
    text: str = ""
    topic: str = ""


def _engine():
    from orion_expansion.integration import get_expansion_engine

    eng = get_expansion_engine()
    if eng is None:
        raise HTTPException(
            status_code=503,
            detail="Expansion layer disabled — set ORION_EXPANSION_ENABLED=true",
        )
    return eng


@router.get("/health")
async def expansion_health() -> Dict[str, Any]:
    from orion_expansion.capabilities import get_capabilities
    from orion_expansion.config import expansion_enabled

    if not expansion_enabled():
        return {"status": "disabled", "expansion_enabled": False}
    caps = get_capabilities()
    return {
        "status": "ok",
        "enabled": True,
        "orchestration_backend": caps.best_orchestration_backend(),
        "analytics_backend": caps.best_analytics_backend("local"),
        "capabilities_summary": {
            k: v.get("available", 0)
            for k, v in caps.summary().items()
            if isinstance(v, dict) and "available" in v
        },
    }


@router.get("/health/full")
async def expansion_health_full() -> Dict[str, Any]:
    """Full health including live engine probe (slower)."""
    from orion_expansion.config import expansion_enabled

    if not expansion_enabled():
        return {"status": "disabled", "expansion_enabled": False}
    return {"status": "ok", **_engine().health()}


@router.get("/capabilities")
async def expansion_capabilities() -> Dict[str, Any]:
    from orion_expansion.capabilities import get_capabilities

    return get_capabilities().summary()


@router.get("/metrics")
async def expansion_prometheus_metrics():
    from fastapi.responses import PlainTextResponse
    from orion_expansion.observability.otel import prometheus_metrics_text

    return PlainTextResponse(prometheus_metrics_text(), media_type="text/plain; version=0.0.4")


@router.get("/architecture")
async def expansion_architecture() -> Dict[str, Any]:
    return {
        "components": [
            "self_improving_orchestration",
            "multimodal_scientific_intelligence",
            "observability_telemetry",
            "cloud_native_deployment",
            "domain_specialized_swarms",
            "distributed_scientific_analytics",
            "graph_native_scientific_intelligence",
        ],
        "integrations": [
            "mcp",
            "kafka",
            "swarm",
            "hgfc",
            "qipsr",
            "adsm",
            "saas_governance",
        ],
    }


@router.post("/orchestration/select-agents")
async def select_agents(body: WorkflowStartRequest) -> Dict[str, Any]:
    eng = _engine()
    return eng.orchestration.select_agents(
        body.routed_agents,
        workflow_id=body.workflow_id,
        topic=body.topic,
    )


@router.post("/workflow/start")
async def workflow_start(body: WorkflowStartRequest) -> Dict[str, Any]:
    eng = _engine()
    return await eng.on_workflow_start(
        topic=body.topic,
        workflow_id=body.workflow_id or "api-workflow",
        ontology_lock=body.ontology_lock,
        routed_agents=body.routed_agents,
    )


@router.post("/literature/analyze")
async def literature_analyze(body: LiteratureAnalyticsRequest) -> Dict[str, Any]:
    eng = _engine()
    return await eng.on_literature_ready(
        topic=body.topic,
        workflow_id=body.workflow_id or "api-lit",
        ranked_refs=body.ranked_refs,
        ontology_lock=body.ontology_lock,
    )


@router.post("/multimodal/index")
async def multimodal_index(body: MultimodalIndexRequest) -> Dict[str, Any]:
    eng = _engine()
    return eng.multimodal.index_document(
        body.doc_id,
        {"text": body.text},
        topic=body.topic,
    )


@router.get("/telemetry/dashboard")
async def telemetry_dashboard() -> Dict[str, Any]:
    eng = _engine()
    return eng.telemetry.dashboard_metrics()


@router.get("/telemetry/replay/{workflow_id}")
async def telemetry_replay(workflow_id: str) -> Dict[str, Any]:
    eng = _engine()
    snap = eng.telemetry.replay_workflow(workflow_id)
    if not snap:
        raise HTTPException(status_code=404, detail="workflow not found in replay buffer")
    return snap


@router.get("/domain-swarms")
async def list_domain_swarms() -> Dict[str, Any]:
    from orion_expansion.domain_swarms.registry import DOMAIN_SWARM_REGISTRY

    return {
        "swarms": [
            {
                "swarm_id": s.swarm_id,
                "display_name": s.display_name,
                "ontology_keys": list(s.ontology_registry_keys),
            }
            for s in DOMAIN_SWARM_REGISTRY.values()
        ]
    }


@router.get("/graph/schema")
async def graph_schema() -> Dict[str, Any]:
    eng = _engine()
    return eng.graph_native.build_knowledge_graph_schema()
