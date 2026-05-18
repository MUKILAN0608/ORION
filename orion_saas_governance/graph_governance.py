"""Ontology-constrained graph governance — lineage before embedding similarity."""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Set

import networkx as nx

from orion_saas_governance.config import SaaSGovernanceConfig


def _forbidden_tokens(ontology_lock: Dict[str, Any]) -> Set[str]:
    tokens: Set[str] = set()
    card = ontology_lock.get("benchmark_card") or {}
    for m in card.get("forbidden_metrics") or []:
        tokens.update(re.findall(r"[a-z0-9]+", str(m).lower()))
    route = ontology_lock.get("benchmark_routing") or {}
    for m in route.get("forbidden") or []:
        tokens.update(re.findall(r"[a-z0-9]+", str(m).lower()))
    reg = str(ontology_lock.get("registry_key", "")).lower()
    if reg:
        tokens.add(reg.replace("_", ""))
    return {t for t in tokens if len(t) > 2}


def _node_ontology_score(label: str, ontology_lock: Dict[str, Any]) -> float:
    """Higher = more ontology-aligned (not embedding-only)."""
    label_l = (label or "").lower()
    reg = str(ontology_lock.get("registry_key", "")).lower().replace("_", " ")
    score = 0.0
    if reg and reg in label_l:
        score += 0.5
    mission = ontology_lock.get("mission_ontology") or {}
    for key, val in mission.items():
        if val and isinstance(key, str) and key.replace("_", " ") in label_l:
            score += 0.15
    forbidden = _forbidden_tokens(ontology_lock)
    label_tokens = set(re.findall(r"[a-z0-9]+", label_l))
    if label_tokens & forbidden:
        score -= 0.6
  # cross-domain leak patterns
    if not mission.get("retrieval_mission") and re.search(r"\b(bm25|dpr|rerank)\b", label_l):
        score -= 0.8
    if not mission.get("forecasting") and re.search(r"\b(mape|rmse|forecast)\b", label_l):
        score -= 0.5
    return max(0.0, min(1.0, score))


def ontology_constrained_graph_expansion(
    graph: nx.MultiDiGraph,
    seed_ids: List[str],
    ontology_lock: Dict[str, Any],
    *,
    max_hops: int = 2,
    limit: int = 40,
    cfg: Optional[SaaSGovernanceConfig] = None,
) -> List[Dict[str, Any]]:
    """
    Graph expansion prioritizing:
    ontology lineage > modality > benchmark > methodology > semantic similarity.
    """
    from orion_semantic_cognition.graph.traversal import expand_from_seeds

    cfg = cfg or SaaSGovernanceConfig.from_env()
    raw = expand_from_seeds(graph, seed_ids, max_hops=max_hops, limit=limit * 2)
    scored: List[Dict[str, Any]] = []
    for row in raw:
        label = str(row.get("label", ""))
        ont_score = _node_ontology_score(label, ontology_lock)
        if ont_score < 0.15 and row.get("hop", 0) > 0:
            continue
        scored.append({**row, "ontology_alignment_score": round(ont_score, 4)})
    scored.sort(key=lambda x: (-float(x.get("ontology_alignment_score", 0)), x.get("hop", 0)))
    return scored[:limit]


def ontology_constrained_graph_governance(
    expansion: List[Dict[str, Any]],
    ontology_lock: Dict[str, Any],
) -> Dict[str, Any]:
    """Post-filter graph expansion results."""
    kept = []
    dropped = []
    for row in expansion:
        if float(row.get("ontology_alignment_score", 0.5)) >= 0.2:
            kept.append(row)
        else:
            dropped.append(row.get("node_id"))
    purity = len(kept) / max(len(expansion), 1)
    return {
        "expansion": kept,
        "dropped_node_ids": dropped[:20],
        "graph_routing_purity": round(purity, 4),
        "embedding_only_blocked": len(dropped),
        "engine": "ontology_constrained_graph_governance",
    }
