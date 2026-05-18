"""Lightweight GraphRAG-style community context assembly (CPU, no external GraphRAG SDK)."""

from __future__ import annotations

from typing import Any, Dict, List

import networkx as nx


def graphrag_context(
    graph: nx.MultiDiGraph,
    expansion: List[Dict[str, Any]],
    *,
    bridges: Optional[List[Dict[str, Any]]] = None,
    max_chars: int = 4000,
) -> str:
    """
    Summarize expanded subgraph into retrieval context for LLM / novelty agents.
    Topology-aware: groups by hop and relation type.
    """
    if not expansion:
        return ""
    by_hop: Dict[int, List[str]] = {}
    for row in expansion:
        hop = int(row.get("hop", 0))
        label = str(row.get("label", row.get("node_id", "")))[:200]
        rel = row.get("rel")
        line = f"- [{row.get('kind', 'node')}] {label}"
        if rel:
            line += f" (via {rel} from {row.get('via', '?')})"
        by_hop.setdefault(hop, []).append(line)
    parts: List[str] = ["Graph-native scientific context (HGFC · GraphRAG):"]
    for hop in sorted(by_hop.keys()):
        parts.append(f"Hop {hop}:")
        parts.extend(by_hop[hop][:15])
    if bridges:
        parts.append("Interdisciplinary bridges:")
        for b in bridges[:6]:
            parts.append(
                f"- [{b.get('kind', 'node')}] {b.get('label', '')[:120]} "
                f"(bridge_score={b.get('bridge_score', 0)})"
            )
    blob = "\n".join(parts)
    return blob[: max_chars - 3] + "..." if len(blob) > max_chars else blob
