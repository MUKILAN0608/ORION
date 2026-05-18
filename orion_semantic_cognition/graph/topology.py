"""Advanced graph topology analytics — density, bridges, interdisciplinary frontiers."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any, Dict, List, Set, Tuple

import networkx as nx


def graph_topology_metrics(graph: nx.MultiDiGraph) -> Dict[str, Any]:
    """SRE / analytics snapshot of scientific cognition graph."""
    n = graph.number_of_nodes()
    e = graph.number_of_edges()
    if n == 0:
        return {"nodes": 0, "edges": 0, "density": 0.0, "avg_degree": 0.0}
    kinds = Counter(str(graph.nodes[nid].get("kind", "unknown")) for nid in graph.nodes)
    degs = [int(graph.degree(nid)) for nid in graph.nodes]
    return {
        "nodes": n,
        "edges": e,
        "density": round(e / max(1, n * (n - 1)), 6),
        "avg_degree": round(sum(degs) / len(degs), 3),
        "max_degree": max(degs) if degs else 0,
        "min_degree": min(degs) if degs else 0,
        "kind_distribution": dict(kinds),
        "weakly_connected_components": nx.number_weakly_connected_components(graph)
        if n > 0
        else 0,
    }


def interdisciplinary_bridge_nodes(
    graph: nx.MultiDiGraph,
    *,
    limit: int = 10,
) -> List[Dict[str, Any]]:
    """
    Nodes connecting distinct kind clusters — high betweenness proxy via
    cross-kind edge count (CPU-feasible for ORION-scale graphs).
    """
    if graph.number_of_nodes() < 3:
        return []
    kind_of: Dict[str, str] = {
        nid: str(graph.nodes[nid].get("kind", "concept")) for nid in graph.nodes
    }
    bridge_score: Dict[str, float] = defaultdict(float)
    for u, v, _k, _edata in graph.edges(keys=True, data=True):
        if kind_of.get(u) != kind_of.get(v):
            bridge_score[u] += 1.0
            bridge_score[v] += 1.0
        bridge_score[u] += 0.1 * (1.0 / max(1, graph.degree(u)))
        bridge_score[v] += 0.1 * (1.0 / max(1, graph.degree(v)))
    ranked = sorted(bridge_score.items(), key=lambda x: -x[1])[:limit]
    out: List[Dict[str, Any]] = []
    for nid, score in ranked:
        if nid not in graph:
            continue
        data = dict(graph.nodes[nid])
        out.append(
            {
                "node_id": nid,
                "kind": data.get("kind", "concept"),
                "label": data.get("label", nid)[:200],
                "bridge_score": round(score, 4),
                "degree": int(graph.degree(nid)),
            }
        )
    return out


def low_density_frontier(
    graph: nx.MultiDiGraph,
    *,
    limit: int = 12,
    exclude_kinds: Set[str] | None = None,
) -> List[str]:
    """Under-connected nodes suitable for sparse semantic exploration."""
    exclude_kinds = exclude_kinds or set()
    scored: List[Tuple[int, str]] = []
    for nid in graph.nodes:
        kind = str(graph.nodes[nid].get("kind", ""))
        if kind in exclude_kinds:
            continue
        scored.append((int(graph.degree(nid)), nid))
    scored.sort(key=lambda x: x[0])
    return [nid for _, nid in scored[:limit]]
