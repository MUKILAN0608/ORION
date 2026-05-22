"""Graph traversal — citation-style expansion, bridge discovery."""

from __future__ import annotations

from typing import Any, Dict, List, Set

import networkx as nx

from orion_semantic_cognition.models import GraphRelKind


def _iter_out_edges(graph: nx.Graph, nid: str):
    """Yield (successor, edge_key, edge_data) for MultiDiGraph or DiGraph."""
    if isinstance(graph, (nx.MultiDiGraph, nx.MultiGraph)):
        yield from (
            (v, k, d)
            for _u, v, k, d in graph.out_edges(nid, keys=True, data=True)
        )
        return
    for _u, v, d in graph.out_edges(nid, data=True):
        yield v, "default", d


def expand_from_seeds(
    graph: nx.MultiDiGraph,
    seed_ids: List[str],
    *,
    max_hops: int = 2,
    limit: int = 40,
    rel_filter: Set[str] | None = None,
) -> List[Dict[str, Any]]:
    """BFS expansion over scientific cognition graph."""
    if not seed_ids or graph.number_of_nodes() == 0:
        return []
    rel_filter = rel_filter or {r.value for r in GraphRelKind}
    visited: Set[str] = set()
    frontier = list(seed_ids)
    results: List[Dict[str, Any]] = []
    for hop in range(max_hops):
        next_frontier: List[str] = []
        for nid in frontier:
            if nid in visited or nid not in graph:
                continue
            visited.add(nid)
            data = dict(graph.nodes[nid])
            results.append(
                {
                    "node_id": nid,
                    "hop": hop,
                    "kind": data.get("kind", "concept"),
                    "label": data.get("label", nid),
                    "degree": int(graph.degree(nid)),
                }
            )
            if len(results) >= limit:
                return results
            for succ, key, edata in _iter_out_edges(graph, nid):
                rel = str(edata.get("rel", key))
                if rel not in rel_filter:
                    continue
                if succ not in visited:
                    next_frontier.append(succ)
                    results.append(
                        {
                            "node_id": succ,
                            "hop": hop + 1,
                            "kind": graph.nodes[succ].get("kind", "concept"),
                            "label": graph.nodes[succ].get("label", succ),
                            "rel": rel,
                            "weight": float(edata.get("weight", 1.0)),
                            "via": nid,
                        }
                    )
                    if len(results) >= limit:
                        return results
        frontier = next_frontier
        if not frontier:
            break
    return results


def low_density_nodes(graph: nx.MultiDiGraph, limit: int = 12) -> List[str]:
    """Nodes with lowest degree — sparse topology exploration targets."""
    if graph.number_of_nodes() == 0:
        return []
    degs = [(n, int(graph.degree(n))) for n in graph.nodes]
    degs.sort(key=lambda x: x[1])
    return [n for n, _ in degs[:limit]]
