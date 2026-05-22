"""Graph-native scientific intelligence — extends HGFC with GraphRAG + citation traversal."""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from orion_expansion.config import ExpansionConfig

logger = logging.getLogger("orion.expansion.graph_native")


class GraphNativeScientificEngine:
    """Distributed scientific graph cognition — Neo4j / NetworkX / HGFC integration."""

    def __init__(self, cfg: Optional[ExpansionConfig] = None) -> None:
        self.cfg = cfg or ExpansionConfig.from_env()

    async def graphrag_retrieve(
        self,
        *,
        topic: str,
        ranked_refs: Optional[List[Dict[str, Any]]] = None,
        ontology_lock: Optional[Dict[str, Any]] = None,
        workflow_id: str = "",
    ) -> Dict[str, Any]:
        try:
            from orion_semantic_cognition.integration import get_hgfc_engine

            eng = get_hgfc_engine()
            if eng is None:
                return {"enabled": False, "reason": "hgfc_disabled"}
            bundle = await eng.hybrid_retrieve_context(
                topic=topic,
                ranked_refs=ranked_refs,
                ontology_lock=ontology_lock,
                workflow_id=workflow_id,
            )
            expansion = (bundle.graph_expansion or [])[: self.cfg.graphrag_limit]
            influence = self.propagate_influence(expansion, ontology_lock or {})
            return {
                "enabled": True,
                "context_excerpt": (bundle.context_text or "")[:4000],
                "graph_expansion": expansion,
                "topology": bundle.topology_metrics,
                "influence": influence,
                "bridges": bundle.interdisciplinary_bridges,
                "engine": "graph_native_graphrag",
            }
        except Exception as exc:
            logger.warning("graphrag_retrieve: %s", exc)
            return {"enabled": False, "error": str(exc)}

    def propagate_influence(
        self,
        expansion: List[Dict[str, Any]],
        ontology_lock: Dict[str, Any],
    ) -> Dict[str, Any]:
        scores = []
        for row in expansion:
            s = float(row.get("ontology_alignment_score", row.get("score", 0.5)))
            hop = int(row.get("hop", 0))
            decay = 0.85**hop
            scores.append({"node_id": row.get("node_id"), "influence": round(s * decay, 4)})
        scores.sort(key=lambda x: -x["influence"])
        return {
            "top_influences": scores[:15],
            "registry_key": ontology_lock.get("registry_key", ""),
            "engine": "semantic_influence_propagation",
        }

    async def citation_traversal(
        self,
        seed_paper_ids: List[str],
        *,
        max_hops: int = 2,
        limit: int = 30,
    ) -> Dict[str, Any]:
        try:
            from orion_semantic_memory.backends.neo4j_client import get_neo4j_driver

            driver = get_neo4j_driver()
            if driver is None:
                return {"path": [], "backend": "none"}
            async with driver.session() as session:
                result = await session.run(
                    """
                    MATCH (p:Paper) WHERE p.id IN $ids
                    OPTIONAL MATCH (p)-[:CITES*1..2]->(c:Paper)
                    RETURN p.id AS seed, collect(DISTINCT c.id)[..$lim] AS cited
                    LIMIT $lim
                    """,
                    ids=seed_paper_ids[:10],
                    lim=limit,
                )
                records = [dict(r) async for r in result]
            return {"paths": records, "backend": "neo4j", "engine": "citation_traversal"}
        except Exception as exc:
            logger.debug("citation_traversal neo4j: %s", exc)
            return {
                "path": [{"seed": pid, "synthetic_neighbors": []} for pid in seed_paper_ids[:5]],
                "backend": "local",
                "engine": "citation_traversal",
            }

    def build_knowledge_graph_schema(self) -> Dict[str, Any]:
        return {
            "node_types": [
                "Paper",
                "Author",
                "Concept",
                "Methodology",
                "Dataset",
                "Benchmark",
                "Institution",
                "Hypothesis",
                "ReasoningState",
            ],
            "edge_types": [
                "CITES",
                "AUTHORED",
                "USES_METHOD",
                "EVALUATES_ON",
                "RELATED_TO",
                "INFLUENCES",
                "GENERATED",
            ],
            "integrations": ["hgfc", "adsm", "mcp", "kafka"],
        }

    def cross_domain_fusion(
        self,
        graph_a: List[Dict[str, Any]],
        graph_b: List[Dict[str, Any]],
        *,
        ontology_lock: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        labels_a = {str(n.get("label", "")).lower() for n in graph_a}
        labels_b = {str(n.get("label", "")).lower() for n in graph_b}
        bridge = labels_a & labels_b
        return {
            "bridge_concepts": list(bridge)[:20],
            "fusion_score": round(len(bridge) / max(len(labels_a | labels_b), 1), 4),
            "ontology_lock": (ontology_lock or {}).get("registry_key", ""),
            "engine": "cross_domain_graph_fusion",
        }
