"""FastAPI routes for QIPSR semantic engine."""

from __future__ import annotations

import json
from typing import AsyncIterator

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from api.semantic_schemas import (
    SemanticAnalyzeRequest,
    SemanticDependenciesRequest,
    SemanticRetrieveRequest,
    SemanticTopologyRequest,
    SemanticUncertaintyRequest,
)
from semantic_engine.engine import get_engine, _DISCLAIMER

router = APIRouter(prefix="/semantic", tags=["semantic"])
_engine = get_engine()


@router.get("/")
async def semantic_info():
    return {
        "service": "orion-qipsr",
        "disclaimer": _DISCLAIMER,
        "endpoints": [
            "POST /semantic/analyze",
            "POST /semantic/retrieve",
            "POST /semantic/topology",
            "POST /semantic/uncertainty",
            "POST /semantic/dependencies",
            "POST /semantic/analyze/stream",
        ],
    }


@router.post("/analyze")
async def semantic_analyze(body: SemanticAnalyzeRequest):
    return await _engine.analyze(
        body.query,
        body.context,
        body.candidates or None,
    )


@router.post("/analyze/stream")
async def semantic_analyze_stream(body: SemanticAnalyzeRequest):
    async def gen() -> AsyncIterator[bytes]:
        async for chunk in _engine.stream_analyze(body.query, body.context):
            yield (json.dumps(chunk, default=str) + "\n").encode("utf-8")

    return StreamingResponse(gen(), media_type="application/x-ndjson")


@router.post("/retrieve")
async def semantic_retrieve(body: SemanticRetrieveRequest):
    return await _engine.retrieve(body.query, body.documents)


@router.post("/topology")
async def semantic_topology(body: SemanticTopologyRequest):
    return await _engine.topology(body.query, body.texts)


@router.post("/uncertainty")
async def semantic_uncertainty(body: SemanticUncertaintyRequest):
    return await _engine.uncertainty(body.text)


@router.post("/dependencies")
async def semantic_dependencies(body: SemanticDependenciesRequest):
    return await _engine.dependencies(body.texts, body.source_index)
