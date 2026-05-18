"""Temporal memory graph — Neo4j when configured, else in-process NetworkX fallback."""

from __future__ import annotations

import asyncio
import logging
import time
from typing import Any, Dict, List, Optional, Tuple

import networkx as nx

from orion_semantic_memory.config import SemanticMemoryConfig
from orion_semantic_memory.models import TemporalEdge

logger = logging.getLogger("orion.semmem.graph")


class TemporalMemoryGraph:
    def __init__(self, cfg: SemanticMemoryConfig) -> None:
        self._cfg = cfg
        self._nx = nx.DiGraph()
        self._driver = None

    def _ensure_neo4j(self):
        if self._driver is not None or not self._cfg.use_neo4j_temporal:
            return
        if not self._cfg.neo4j_password:
            return
        try:
            from neo4j import GraphDatabase

            self._driver = GraphDatabase.driver(
                self._cfg.neo4j_uri,
                auth=(self._cfg.neo4j_user, self._cfg.neo4j_password),
            )
            logger.info("Neo4j temporal graph enabled")
        except Exception as exc:
            logger.warning("Neo4j unavailable: %s", exc)
            self._driver = None

    async def close(self) -> None:
        if self._driver:
            try:
                await asyncio.to_thread(self._driver.close)
            except Exception:
                pass
        self._driver = None

    async def add_edge(self, edge: TemporalEdge) -> None:
        self._nx.add_edge(
            edge.src_id,
            edge.dst_id,
            relation=edge.relation,
            ts=edge.ts_unix,
            weight=edge.weight,
            uncertainty=edge.uncertainty,
        )
        if len(self._nx) > self._cfg.graph_max_nodes:
            # Drop oldest nodes by attribute if possible — simple trim: remove random oldest by node list order
            excess = len(self._nx) - self._cfg.graph_max_nodes
            for n in list(self._nx.nodes)[:excess]:
                self._nx.remove_node(n)

        self._ensure_neo4j()
        if self._driver is None:
            return

        def _write() -> None:
            with self._driver.session() as session:
                session.run(
                    """
                    MERGE (a:OrionMemoryNode {id: $src})
                    MERGE (b:OrionMemoryNode {id: $dst})
                    MERGE (a)-[r:FOLLOWS]->(b)
                    SET r.rel_type = $rel, r.ts = $ts, r.weight = $w, r.uncertainty = $u
                    """,
                    src=edge.src_id,
                    dst=edge.dst_id,
                    rel=edge.relation,
                    ts=edge.ts_unix,
                    w=edge.weight,
                    u=edge.uncertainty,
                )

        try:
            await asyncio.to_thread(_write)
        except Exception as exc:
            logger.warning("Neo4j write failed: %s", exc)

    async def neighbors(
        self, node_id: str, direction: str = "out", limit: int = 16
    ) -> List[Tuple[str, Dict[str, Any]]]:
        out: List[Tuple[str, Dict[str, Any]]] = []
        if not self._nx.has_node(node_id):
            return out
        if direction == "in":
            for pred in list(self._nx.predecessors(node_id))[:limit]:
                ed = self._nx.get_edge_data(pred, node_id, default={})
                out.append((pred, dict(ed or {})))
        else:
            for succ in list(self._nx.successors(node_id))[:limit]:
                ed = self._nx.get_edge_data(node_id, succ, default={})
                out.append((succ, dict(ed or {})))
        return out
