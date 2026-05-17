"""Contextual influence propagation on semantic dependency graphs."""

from __future__ import annotations

from typing import Dict, List

import networkx as nx

from semantic_engine.dependency.semantic_dependency_graph import SemanticDependencyGraph


def propagate_contextual_influence(
    graph: SemanticDependencyGraph,
    source_id: str,
    steps: int = 3,
    damping: float = 0.85,
) -> Dict[str, float]:
    """Spread activation from source with damping (PageRank-style)."""
    g = graph.graph
    if source_id not in g:
        return {}
    personalization = {n: 0.0 for n in g.nodes}
    personalization[source_id] = 1.0
    try:
        scores = nx.pagerank(
            g,
            alpha=damping,
            personalization=personalization,
            max_iter=max(50, steps * 20),
            tol=1e-4,
        )
    except nx.PowerIterationFailedConvergence:
        # Small graphs: degree-weighted fallback
        scores = {n: 1.0 for n in g.nodes}
        scores[source_id] = float(len(g.nodes))
        total = sum(scores.values()) or 1.0
        scores = {k: v / total for k, v in scores.items()}
    return {k: round(float(v), 6) for k, v in scores.items()}
