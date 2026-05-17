"""Retrieval pipeline ↔ distributed events."""

from __future__ import annotations

from typing import Any, Dict, List

from orion_distributed_core.kafka.event_routing.topics import PAPER_INGESTION
from orion_distributed_core.kafka.orchestration.event_bus import SemanticEventBus


async def emit_retrieval_bundle(
    workflow_id: str,
    topic: str,
    papers: List[Dict[str, Any]],
    *,
    source: str = "literature_orchestrator",
) -> None:
    bus = SemanticEventBus.get()
    await bus.emit(
        "paper.ingestion",
        workflow_id,
        semantic_context={"mission_topic": topic, "paper_count": len(papers)},
        payload={"source": source, "sample_titles": [str(p.get("title", ""))[:80] for p in papers[:5]]},
        topic=PAPER_INGESTION,
    )
