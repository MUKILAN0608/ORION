"""Quantum NLP (QIPSR) ↔ distributed event bridge."""

from __future__ import annotations

from typing import Any, Dict, Optional

from orion_distributed_core.kafka.event_routing.topics import QUANTUM_NLP_STATES
from orion_distributed_core.kafka.orchestration.event_bus import SemanticEventBus


async def emit_qipsr_analysis(
    workflow_id: str,
    analysis: Dict[str, Any],
    *,
    query: str = "",
) -> None:
    bus = SemanticEventBus.get()
    uncertainty = float(analysis.get("uncertainty") or analysis.get("semantic_uncertainty") or 0.3)
    await bus.emit(
        "quantum_nlp.state",
        workflow_id,
        semantic_context={
            "query": query,
            "semantic_alignment": analysis.get("semantic_alignment"),
            "dominant_hypothesis": analysis.get("dominant_hypothesis"),
            "hypothesis_count": len(analysis.get("hypothesis_influence") or []),
        },
        uncertainty=uncertainty,
        payload=analysis,
        topic=QUANTUM_NLP_STATES,
        execution_trace=["qipsr:analysis_complete"],
    )


async def wrap_prime_session_analysis(workflow_id: str, topic: str, context: str) -> Dict[str, Any]:
    """Call existing prime_session_analysis and emit distributed event."""
    from agents.quantum_nlp_service import prime_session_analysis

    analysis = prime_session_analysis(topic, context)
    await emit_qipsr_analysis(workflow_id, analysis, query=topic)
    return analysis
