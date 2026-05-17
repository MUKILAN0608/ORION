"""Topology-guided semantic traversal (UMAP / graph topology / hyperbolic approx)."""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

import numpy as np

from semantic_engine.config import QIPSRConfig, get_config
from semantic_engine.embeddings import cosine_similarity, embed_texts

logger = logging.getLogger("orion.qipsr.topology")


class TopologyReasoner:
    async def process(
        self,
        texts: List[str],
        query: str,
        cfg: Optional[QIPSRConfig] = None,
    ) -> Dict[str, Any]:
        cfg = cfg or get_config()
        if not texts:
            return {"traversal_path": [], "neighborhoods": {}, "layout": []}

        all_vecs = embed_texts([query] + texts, cfg)
        qvec = all_vecs[0]
        vecs = all_vecs[1:]
        sims = [cosine_similarity(qvec, v) for v in vecs]
        order = np.argsort(-np.array(sims))
        k = min(cfg.topology_neighbors, len(texts))
        neighbors = [int(i) for i in order[:k]]

        layout, layout_method = self._layout_2d(vecs, cfg)
        path = self._greedy_path(neighbors, layout, sims)

        return {
            "traversal_path": [{"index": i, "text": texts[i], "similarity": round(sims[i], 4)} for i in path],
            "neighborhoods": {str(i): texts[i] for i in neighbors},
            "layout": [{"index": i, "x": layout[i][0], "y": layout[i][1]} for i in range(len(layout))],
            "method": layout_method,
        }

    async def invoke(self, texts: List[str], query: str) -> Dict[str, Any]:
        return await self.process(texts, query)

    def _layout_2d(self, vecs: np.ndarray, cfg: QIPSRConfig) -> tuple:
        n = len(vecs)
        method = "pca"
        if not cfg.skip_umap:
            try:
                import umap  # type: ignore

                reducer = umap.UMAP(
                    n_components=2,
                    random_state=cfg.seed,
                    n_neighbors=min(15, max(2, n - 1)),
                )
                coords = reducer.fit_transform(vecs)
                method = "umap"
                layout = [(float(coords[i, 0]), float(coords[i, 1])) for i in range(n)]
                return layout, method
            except Exception:
                pass
        try:
            from sklearn.decomposition import PCA  # type: ignore

            pca = PCA(n_components=2, random_state=cfg.seed)
            coords = pca.fit_transform(vecs)
            method = "pca"
        except Exception:
                # Hyperbolic-inspired radial layout from similarities to centroid
                centroid = vecs.mean(axis=0)
                coords = []
                for v in vecs:
                    sim = cosine_similarity(v, centroid)
                    angle = float(np.arctan2(v[1] if v.size > 1 else 0, v[0] if v.size > 0 else 1))
                    r = 1.0 - sim
                    coords.append([r * np.cos(angle), r * np.sin(angle)])
                coords = np.array(coords, dtype=np.float32)
                method = "hyperbolic_approx"

        layout = [(float(coords[i, 0]), float(coords[i, 1])) for i in range(n)]
        return layout, method

    def _greedy_path(
        self,
        neighbor_idx: List[int],
        layout: List[tuple],
        sims: List[float],
    ) -> List[int]:
        if not neighbor_idx:
            return []
        path = [neighbor_idx[0]]
        remaining = set(neighbor_idx[1:])
        while remaining and len(path) < 12:
            last = path[-1]
            best = None
            best_d = 1e9
            for j in remaining:
                d = (layout[last][0] - layout[j][0]) ** 2 + (layout[last][1] - layout[j][1]) ** 2
                if d < best_d:
                    best_d = d
                    best = j
            if best is None:
                break
            path.append(best)
            remaining.discard(best)
        return path


def topology_from_vectors(
    texts: List[str],
    vecs: np.ndarray,
    qvec: np.ndarray,
    cfg: Optional[QIPSRConfig] = None,
) -> Dict[str, Any]:
    """Topology without re-embedding (fast path)."""
    cfg = cfg or get_config()
    if len(texts) == 0:
        return {"traversal_path": [], "neighborhoods": {}, "layout": [], "method": "none"}
    vecs = np.asarray(vecs, dtype=np.float32)
    sims = [cosine_similarity(qvec, v) for v in vecs]
    order = np.argsort(-np.array(sims))
    k = min(cfg.topology_neighbors, len(texts))
    neighbors = [int(i) for i in order[:k]]
    reasoner = TopologyReasoner()
    layout, layout_method = reasoner._layout_2d(vecs, cfg)
    path = reasoner._greedy_path(neighbors, layout, sims)
    return {
        "traversal_path": [{"index": i, "text": texts[i], "similarity": round(sims[i], 4)} for i in path],
        "neighborhoods": {str(i): texts[i] for i in neighbors},
        "layout": [{"index": i, "x": layout[i][0], "y": layout[i][1]} for i in range(len(layout))],
        "method": layout_method,
    }
