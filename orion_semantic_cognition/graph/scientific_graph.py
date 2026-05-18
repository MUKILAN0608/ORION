"""Scientific cognition graph — NetworkX primary, Neo4j optional persistence."""

from __future__ import annotations

import asyncio
import logging
from typing import Any, Dict, List, Optional, Set, Tuple

import networkx as nx

from orion_semantic_cognition.config import HGFCConfig
from orion_semantic_cognition.graph.schema import CYPHER_MERGE_NODE, CYPHER_MERGE_REL
from orion_semantic_cognition.models import GraphEdge, GraphNode, GraphNodeKind, GraphRelKind

logger = logging.getLogger("orion.hgfc.graph")


class ScientificCognitionGraph:
    def __init__(self, cfg: HGFCConfig) -> None:
        self.cfg = cfg
        self._g = nx.MultiDiGraph()
        self._driver = None

    def _ensure_neo4j(self) -> None:
        if self._driver is not None or not self.cfg.use_neo4j_scientific:
            return
        if not self.cfg.neo4j_password:
            return
        try:
            from orion_semantic_memory.backends.neo4j_client import get_neo4j_driver

            self._driver = get_neo4j_driver()
            if self._driver:
                logger.info("HGFC Neo4j scientific graph enabled (Aura/local)")
        except Exception as exc:
            logger.warning("HGFC Neo4j unavailable: %s", exc)

    async def close(self) -> None:
        if self._driver:
            try:
                await asyncio.to_thread(self._driver.close)
            except Exception:
                pass
        self._driver = None

    def _trim_if_needed(self) -> None:
        if self._g.number_of_nodes() <= self.cfg.graph_max_nodes:
            return
        excess = self._g.number_of_nodes() - self.cfg.graph_max_nodes
        for n in list(self._g.nodes)[:excess]:
            self._g.remove_node(n)

    async def upsert_node(self, node: GraphNode) -> None:
        self._g.add_node(
            node.node_id,
            kind=node.kind.value,
            label=node.label,
            **node.properties,
        )
        self._trim_if_needed()
        self._ensure_neo4j()
        if self._driver is None:
            return

        def _write() -> None:
            import json

            with self._driver.session() as session:
                session.run(
                    CYPHER_MERGE_NODE,
                    id=node.node_id,
                    kind=node.kind.value,
                    label=node.label[:2000],
                    props=json.dumps(node.properties, default=str)[:8000],
                )

        try:
            await asyncio.to_thread(_write)
        except Exception as exc:
            logger.debug("neo4j upsert_node: %s", exc)

    async def upsert_edge(self, edge: GraphEdge) -> None:
        if edge.src_id not in self._g:
            await self.upsert_node(
                GraphNode(edge.src_id, GraphNodeKind.CONCEPT, edge.src_id[:120])
            )
        if edge.dst_id not in self._g:
            await self.upsert_node(
                GraphNode(edge.dst_id, GraphNodeKind.CONCEPT, edge.dst_id[:120])
            )
        self._g.add_edge(
            edge.src_id,
            edge.dst_id,
            key=edge.rel.value,
            rel=edge.rel.value,
            weight=edge.weight,
            **edge.properties,
        )
        self._ensure_neo4j()
        if self._driver is None:
            return

        def _write() -> None:
            import json

            with self._driver.session() as session:
                session.run(
                    CYPHER_MERGE_REL,
                    src=edge.src_id,
                    dst=edge.dst_id,
                    rel=edge.rel.value,
                    weight=float(edge.weight),
                    props=json.dumps(edge.properties, default=str)[:4000],
                )

        try:
            await asyncio.to_thread(_write)
        except Exception as exc:
            logger.debug("neo4j upsert_edge: %s", exc)

    async def ingest_literature_refs(
        self,
        topic: str,
        ranked_refs: List[Dict[str, Any]],
        workflow_id: str = "",
    ) -> int:
        """Build paper + concept nodes from ranked literature (shared scientific graph)."""
        topic_id = f"concept:{hash(topic) & 0xFFFFFFFF:08x}"
        await self.upsert_node(
            GraphNode(topic_id, GraphNodeKind.CONCEPT, topic[:200], {"workflow_id": workflow_id})
        )
        count = 0
        for i, ref in enumerate(ranked_refs[:50]):
            title = str(ref.get("title") or ref.get("paper_title") or f"paper-{i}")[:300]
            pid = f"paper:{hash(title) & 0xFFFFFFFF:08x}"
            await self.upsert_node(
                GraphNode(
                    pid,
                    GraphNodeKind.PAPER,
                    title,
                    {
                        "year": ref.get("year"),
                        "methodology": ref.get("methodology"),
                        "credibility": ref.get("credibility_score"),
                    },
                )
            )
            await self.upsert_edge(
                GraphEdge(pid, topic_id, GraphRelKind.SIMILAR_TO, weight=0.5)
            )
            meth = str(ref.get("methodology") or "")
            if meth:
                mid = f"method:{hash(meth) & 0xFFFFFFFF:08x}"
                await self.upsert_node(GraphNode(mid, GraphNodeKind.METHODOLOGY, meth[:200]))
                await self.upsert_edge(GraphEdge(pid, mid, GraphRelKind.EXTENDS, weight=0.4))
            count += 1
        return count

    def node_degree(self, node_id: str) -> int:
        if node_id not in self._g:
            return 0
        return int(self._g.degree(node_id))

    def stats(self) -> Dict[str, Any]:
        return {
            "nodes": self._g.number_of_nodes(),
            "edges": self._g.number_of_edges(),
            "neo4j": self._driver is not None,
        }
