"""Telemetry visualization payloads (uncertainty maps, graphs, traces)."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from semantic_engine.core.representation import SemanticState
from semantic_engine.dependency.semantic_dependency_graph import SemanticDependencyGraph


def build_visualization_bundle(
    state: SemanticState,
    graph: Optional[SemanticDependencyGraph] = None,
    topology: Optional[Dict[str, Any]] = None,
    convergence: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    uncertainty_map = [
        {"hypothesis_id": h.id, "text": h.text[:120], "probability": round(h.probability, 6)}
        for h in state.hypotheses
    ]
    return {
        "uncertainty_map": uncertainty_map,
        "dependency_graph": graph.to_dict() if graph else {"nodes": [], "edges": []},
        "topology_traversal": (topology or {}).get("traversal_path", []),
        "convergence_trace": convergence or state.metadata.get("convergence", {}),
        "semantic_trace_history": state.trace,
    }
