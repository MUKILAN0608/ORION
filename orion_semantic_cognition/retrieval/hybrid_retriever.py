"""Advanced hybrid retrieval — parallel vector+graph, reranking, interdisciplinary bridges."""

from __future__ import annotations

import asyncio
import logging
from typing import Any, Dict, List, Optional

from orion_semantic_cognition.config import HGFCConfig
from orion_semantic_cognition.graph.graphrag import graphrag_context
from orion_semantic_cognition.graph.scientific_graph import ScientificCognitionGraph
from orion_semantic_cognition.graph.topology import (
    graph_topology_metrics,
    interdisciplinary_bridge_nodes,
)
from orion_semantic_cognition.graph.traversal import expand_from_seeds
from orion_semantic_cognition.models import HybridRetrievalBundle, MemoryRealm
from orion_semantic_cognition.pipeline import HGFCPipelineTrace, StageTimer

logger = logging.getLogger("orion.hgfc.retrieval")


class HybridGraphRetriever:
    def __init__(self, cfg: HGFCConfig, graph: ScientificCognitionGraph) -> None:
        self.cfg = cfg
        self._graph = graph

    async def _vector_layer(
        self,
        topic: str,
        user_id: str,
        workflow_id: str,
    ) -> List[Dict[str, Any]]:
        vector_hits: List[Dict[str, Any]] = []

        def _pinecone() -> List[Dict[str, Any]]:
            hits: List[Dict[str, Any]] = []
            try:
                from memmory.vector_store import retrieve_context

                ctx = retrieve_context(
                    topic, top_k=self.cfg.vector_top_k, user_id=user_id or None
                )
                if ctx:
                    for i, chunk in enumerate(ctx.split("\n\n")):
                        c = chunk.strip()
                        if len(c) > 40:
                            hits.append(
                                {
                                    "id": f"vec-{i}",
                                    "text": c,
                                    "source": "pinecone",
                                    "score": 1.0 - (i * 0.05),
                                }
                            )
            except Exception as exc:
                logger.debug("vector retrieve: %s", exc)
            return hits

        async def _adsm() -> List[Dict[str, Any]]:
            hits: List[Dict[str, Any]] = []
            try:
                from orion_semantic_memory.integration import memory_documents_for_retrieval

                extra = await memory_documents_for_retrieval(
                    topic, topic, user_id, workflow_id
                )
                for d in extra:
                    hits.append(
                        {
                            "id": d.get("id"),
                            "text": d.get("text"),
                            "source": "adsm",
                            "score": float(d.get("score", 0.7) or 0.7),
                        }
                    )
            except Exception:
                pass
            return hits

        pine, adsm = await asyncio.gather(
            asyncio.to_thread(_pinecone),
            _adsm(),
        )
        vector_hits.extend(pine)
        vector_hits.extend(adsm)
        return vector_hits[: self.cfg.vector_top_k]

    def _rerank_hits(
        self,
        vector_hits: List[Dict[str, Any]],
        expansion: List[Dict[str, Any]],
        bridges: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        """Fusion score: vector weight + graph proximity proxy."""
        graph_labels = {str(r.get("label", "")).lower() for r in expansion}
        bridge_boost = {str(b.get("label", "")).lower() for b in bridges}
        scored: List[Dict[str, Any]] = []
        vw = self.cfg.rerank_vector_weight
        gw = self.cfg.rerank_graph_weight
        for h in vector_hits:
            text = str(h.get("text", "")).lower()
            overlap = sum(1 for lbl in graph_labels if lbl and lbl in text)
            bridge = sum(1 for lbl in bridge_boost if lbl and lbl in text)
            graph_score = min(1.0, 0.15 * overlap + 0.25 * bridge)
            base = float(h.get("score", 0.5) or 0.5)
            fusion = round(vw * base + gw * graph_score, 4)
            scored.append({**h, "fusion_score": fusion})
        scored.sort(key=lambda x: -float(x.get("fusion_score", 0)))
        return scored

    async def retrieve(
        self,
        *,
        topic: str,
        user_id: str = "",
        workflow_id: str = "",
        ranked_refs: Optional[List[Dict[str, Any]]] = None,
        qipsr_analysis: Optional[Dict[str, Any]] = None,
        ontology_lock: Optional[Dict[str, Any]] = None,
    ) -> HybridRetrievalBundle:
        trace = HGFCPipelineTrace(workflow_id=workflow_id or "hgfc-retrieve")
        bundle = HybridRetrievalBundle(realm=MemoryRealm.SHARED_SCIENTIFIC)
        t_vec = StageTimer()

        vector_hits = await self._vector_layer(topic, user_id, workflow_id)
        trace.add("vector_retrieval", True, t_vec.elapsed_ms(), hits=len(vector_hits))

        t_graph = StageTimer()
        if ranked_refs:
            await self._graph.ingest_literature_refs(topic, ranked_refs, workflow_id)

        topic_seed = f"concept:{hash(topic) & 0xFFFFFFFF:08x}"
        seeds = [topic_seed]
        for ref in (ranked_refs or [])[:8]:
            title = str(ref.get("title") or "")
            if title:
                seeds.append(f"paper:{hash(title) & 0xFFFFFFFF:08x}")

        ol = ontology_lock or ((qipsr_analysis or {}).get("ontology_lock") if qipsr_analysis else None)
        graph_governance_meta: Dict[str, Any] = {}
        if ol:
            try:
                from orion_saas_governance.config import saas_governance_enabled
                from orion_saas_governance.graph_governance import (
                    ontology_constrained_graph_expansion,
                    ontology_constrained_graph_governance,
                )

                if saas_governance_enabled():
                    expansion = ontology_constrained_graph_expansion(
                        self._graph._g,
                        seeds,
                        ol,
                        max_hops=self.cfg.graph_expand_hops,
                        limit=self.cfg.graph_expand_limit,
                    )
                    governed = ontology_constrained_graph_governance(expansion, ol)
                    expansion = governed.get("expansion", expansion)
                    graph_governance_meta = governed
                else:
                    expansion = expand_from_seeds(
                        self._graph._g,
                        seeds,
                        max_hops=self.cfg.graph_expand_hops,
                        limit=self.cfg.graph_expand_limit,
                    )
            except Exception:
                expansion = expand_from_seeds(
                    self._graph._g,
                    seeds,
                    max_hops=self.cfg.graph_expand_hops,
                    limit=self.cfg.graph_expand_limit,
                )
        else:
            expansion = expand_from_seeds(
                self._graph._g,
                seeds,
                max_hops=self.cfg.graph_expand_hops,
                limit=self.cfg.graph_expand_limit,
            )
        bridges: List[Dict[str, Any]] = []
        if self.cfg.enable_interdisciplinary_bridges and not ol:
            bridges = interdisciplinary_bridge_nodes(self._graph._g, limit=8)
            bridge_ids = [b["node_id"] for b in bridges[:4]]
            if bridge_ids:
                bridge_exp = expand_from_seeds(
                    self._graph._g,
                    bridge_ids,
                    max_hops=1,
                    limit=12,
                )
                expansion = (expansion + bridge_exp)[: self.cfg.graph_expand_limit]
        elif ol and self.cfg.enable_interdisciplinary_bridges:
            try:
                from orion_saas_governance.graph_governance import _node_ontology_score

                raw_bridges = interdisciplinary_bridge_nodes(self._graph._g, limit=12)
                bridges = [
                    b
                    for b in raw_bridges
                    if _node_ontology_score(str(b.get("label", "")), ol) >= 0.25
                ][:6]
            except Exception:
                bridges = []

        bundle.vector_hits = vector_hits
        bundle.graph_expansion = expansion
        bundle.interdisciplinary_bridges = bridges
        bundle.topology_metrics = graph_topology_metrics(self._graph._g)
        trace.add(
            "graph_expansion",
            True,
            t_graph.elapsed_ms(),
            nodes=bundle.topology_metrics.get("nodes", 0),
            expansion=len(expansion),
            bridges=len(bridges),
        )

        reranked = self._rerank_hits(vector_hits, expansion, bridges)
        bundle.retrieval_scores = [
            {"id": h.get("id"), "fusion_score": h.get("fusion_score")} for h in reranked[:12]
        ]

        vec_blob = "\n\n".join(
            f"[{h.get('source', 'vec')}|score={h.get('fusion_score', 0):.2f}] "
            f"{str(h.get('text', ''))[:600]}"
            for h in reranked[:10]
        )
        graph_blob = graphrag_context(
            self._graph._g,
            expansion,
            bridges=bridges,
            max_chars=3800,
        )
        bundle.context_text = self._trim_tokens(
            f"{vec_blob}\n\n{graph_blob}".strip(),
            self.cfg.hybrid_max_context_tokens,
        )
        if graph_governance_meta:
            trace.add(
                "graph_governance",
                True,
                0,
                purity=graph_governance_meta.get("graph_routing_purity"),
                dropped=len(graph_governance_meta.get("dropped_node_ids") or []),
            )
        bundle.pipeline_trace = trace.to_dict()
        return bundle

    def _trim_tokens(self, text: str, budget: int) -> str:
        words = (text or "").split()
        if len(words) <= budget:
            return text
        return " ".join(words[: budget - 1]) + "…"
