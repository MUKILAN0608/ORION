"""Low-density semantic topology exploration when collision risk is high."""

from __future__ import annotations

from typing import Any, Dict, List

import networkx as nx

from orion_semantic_cognition.graph.topology import interdisciplinary_bridge_nodes, low_density_frontier
from orion_semantic_cognition.graph.traversal import expand_from_seeds
from orion_semantic_cognition.models import GovernanceVerdict


def sparse_exploration_plan(
    graph: nx.MultiDiGraph,
    verdict: GovernanceVerdict,
    *,
    limit: int = 12,
) -> Dict[str, Any]:
    """Produce exploration directives for agents when novelty collision is high."""
    sparse_ids = low_density_frontier(graph, limit=limit)
    bridges = interdisciplinary_bridge_nodes(graph, limit=6)
    expansion = expand_from_seeds(graph, sparse_ids[:5], max_hops=2, limit=limit)
    bridge_exp = expand_from_seeds(
        graph, [b["node_id"] for b in bridges[:3]], max_hops=1, limit=8
    )
    return {
        "trigger": "high_collision" if not verdict.accepted else "proactive",
        "governance_tier": verdict.tier.value if hasattr(verdict, "tier") else verdict.action,
        "collision_probability": verdict.collision_probability,
        "sparse_node_ids": sparse_ids,
        "interdisciplinary_bridges": bridges,
        "expansion": expansion + bridge_exp,
        "directives": verdict.sparse_exploration_hints
        + [
            f"Prioritize under-connected frontier nodes: {', '.join(sparse_ids[:6])}",
            f"Bridge targets: {', '.join(b.get('label', '')[:40] for b in bridges[:4])}",
            "Maximize semantic divergence from quarantined novelty in this workflow.",
        ],
    }
