"""Weighted semantic dependency graphs: D(a,b) = similarity(a,b) × contextual_weight(a,b)."""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

import networkx as nx
import numpy as np

from semantic_engine.embeddings import cosine_similarity, embed_texts
from semantic_engine.config import QIPSRConfig, get_config


class SemanticDependencyGraph:
    def __init__(self) -> None:
        self.graph = nx.Graph()

    def add_node(self, node_id: str, text: str, metadata: Optional[Dict[str, Any]] = None) -> None:
        self.graph.add_node(node_id, text=text, metadata=metadata or {})

    def dependency(self, a_id: str, b_id: str, cfg: Optional[QIPSRConfig] = None) -> float:
        cfg = cfg or get_config()
        if not self.graph.has_node(a_id) or not self.graph.has_node(b_id):
            return 0.0
        ta = self.graph.nodes[a_id].get("text", "")
        tb = self.graph.nodes[b_id].get("text", "")
        vecs = embed_texts([ta, tb], cfg)
        sim = cosine_similarity(vecs[0], vecs[1])
        ctx_w = float(self.graph.edges.get((a_id, b_id), {}).get("contextual_weight", 1.0))
        if (a_id, b_id) not in self.graph.edges and (b_id, a_id) in self.graph.edges:
            ctx_w = float(self.graph.edges[(b_id, a_id)].get("contextual_weight", 1.0))
        return round(sim * ctx_w, 4)

    def add_edge(self, a_id: str, b_id: str, contextual_weight: float = 1.0) -> None:
        self.graph.add_edge(a_id, b_id, contextual_weight=float(contextual_weight))

    def build_from_texts(
        self,
        texts: List[str],
        pairwise_weights: Optional[List[Tuple[int, int, float]]] = None,
        cfg: Optional[QIPSRConfig] = None,
    ) -> None:
        cfg = cfg or get_config()
        vecs = embed_texts(texts, cfg)
        self.build_from_vectors(texts, vecs, pairwise_weights)

    def build_from_vectors(
        self,
        texts: List[str],
        vectors: np.ndarray,
        pairwise_weights: Optional[List[Tuple[int, int, float]]] = None,
    ) -> None:
        ids = [f"n{i}" for i in range(len(texts))]
        for nid, text in zip(ids, texts):
            self.add_node(nid, text)
        if pairwise_weights:
            for i, j, w in pairwise_weights:
                if 0 <= i < len(ids) and 0 <= j < len(ids):
                    self.add_edge(ids[i], ids[j], w)
        else:
            vecs = np.asarray(vectors, dtype=np.float32)
            for i in range(len(texts)):
                for j in range(i + 1, len(texts)):
                    sim = cosine_similarity(vecs[i], vecs[j])
                    if sim > 0.15:
                        self.add_edge(ids[i], ids[j], sim)

    def to_dict_fast(self) -> Dict[str, Any]:
        """Serialize without re-embedding edges."""
        return {
            "nodes": [
                {"id": n, "text": d.get("text", ""), "metadata": d.get("metadata", {})}
                for n, d in self.graph.nodes(data=True)
            ],
            "edges": [
                {
                    "source": u,
                    "target": v,
                    "weight": d.get("contextual_weight", 1.0),
                    "dependency": round(float(d.get("contextual_weight", 1.0)), 4),
                }
                for u, v, d in self.graph.edges(data=True)
            ],
        }

    def to_dict(self) -> Dict[str, Any]:
        return self.to_dict_fast()
