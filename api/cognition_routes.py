"""Production HTTP API for Hybrid Graph-Centric Federated Semantic Cognition (HGFC)."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api/cognition", tags=["semantic-cognition"])


class GovernNoveltyRequest(BaseModel):
    novelty_text: str = Field(..., min_length=8)
    gap_text: str = ""
    user_id: str = ""
    workflow_id: str = ""
    topic: str = ""


class HybridRetrieveRequest(BaseModel):
    topic: str = Field(..., min_length=3)
    user_id: str = ""
    workflow_id: str = ""
    ranked_refs: Optional[List[Dict[str, Any]]] = None


class ValidateNoveltyRequest(BaseModel):
    novelty_id: str = Field(..., min_length=6)


def _require_engine():
    from orion_semantic_cognition.integration import get_hgfc_engine

    eng = get_hgfc_engine()
    if eng is None:
        raise HTTPException(
            status_code=503,
            detail="HGFC disabled — set ORION_HGFC_ENABLED=true",
        )
    return eng


@router.get("/neo4j")
async def neo4j_status() -> Dict[str, Any]:
    from orion_semantic_memory.backends.neo4j_client import ping_neo4j

    return await ping_neo4j()


@router.get("/health")
async def cognition_health() -> Dict[str, Any]:
    from orion_semantic_cognition.config import get_hgfc_config
    from orion_semantic_cognition.integration import get_hgfc_engine

    cfg = get_hgfc_config()
    if not cfg.enabled:
        return {"enabled": False, "status": "disabled", "schema_version": cfg.schema_version}
    eng = get_hgfc_engine()
    if eng is None:
        return {"enabled": False, "status": "unavailable"}
    health = await eng.health_check()
    return {"enabled": True, "status": health.get("status", "ok"), "health": health}


@router.get("/metrics")
async def cognition_metrics() -> Dict[str, Any]:
    eng = _require_engine()
    return {"metrics": eng.metrics_snapshot()}


@router.get("/graph/topology")
async def graph_topology() -> Dict[str, Any]:
    eng = _require_engine()
    from orion_semantic_cognition.graph.topology import (
        graph_topology_metrics,
        interdisciplinary_bridge_nodes,
    )

    g = eng._graph._g  # noqa: SLF001 — operational introspection endpoint
    return {
        "topology": graph_topology_metrics(g),
        "bridges": interdisciplinary_bridge_nodes(g, limit=12),
        "stats": eng._graph.stats(),
    }


@router.post("/retrieve")
async def hybrid_retrieve(body: HybridRetrieveRequest) -> Dict[str, Any]:
    eng = _require_engine()
    bundle = await eng.hybrid_retrieve_context(
        topic=body.topic,
        user_id=body.user_id,
        workflow_id=body.workflow_id,
        ranked_refs=body.ranked_refs,
    )
    return {
        "context_text": bundle.context_text,
        "vector_hits": len(bundle.vector_hits),
        "graph_expansion_count": len(bundle.graph_expansion),
        "interdisciplinary_bridges": bundle.interdisciplinary_bridges,
        "topology_metrics": bundle.topology_metrics,
        "retrieval_scores": bundle.retrieval_scores,
        "pipeline_trace": bundle.pipeline_trace,
    }


@router.post("/govern-novelty")
async def govern_novelty(body: GovernNoveltyRequest) -> Dict[str, Any]:
    from orion_semantic_cognition.integration import hgfc_govern_gap_novelty

    return await hgfc_govern_gap_novelty(
        novelty_text=body.novelty_text,
        gap_text=body.gap_text,
        user_id=body.user_id,
        workflow_id=body.workflow_id,
    )


@router.post("/novelty/validate")
async def validate_novelty(body: ValidateNoveltyRequest) -> Dict[str, Any]:
    eng = _require_engine()
    return await eng.validate_and_integrate_novelty(body.novelty_id)


@router.get("/analytics/{user_id}")
async def user_analytics(user_id: str) -> Dict[str, Any]:
    eng = _require_engine()
    uid = user_id or "anonymous"
    fps = eng._user_fps.get(uid, [])  # noqa: SLF001
    from orion_semantic_cognition.analytics import governance_dashboard
    from orion_semantic_cognition.graph.topology import graph_topology_metrics

    return governance_dashboard(
        fps,
        eng.cfg,
        graph_metrics=graph_topology_metrics(eng._graph._g),
    )
