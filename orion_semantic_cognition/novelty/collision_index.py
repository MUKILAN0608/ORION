"""Fast novelty collision index — in-memory + optional FAISS for prior similarity search."""

from __future__ import annotations

import logging
import threading
from typing import List, Optional, Tuple

from orion_semantic_cognition.embeddings import cosine_similarity
from orion_semantic_cognition.models import NoveltyFingerprint

logger = logging.getLogger("orion.hgfc.collision_index")


class NoveltyCollisionIndex:
    """
    Thread-safe index of quarantined / historical novelty embeddings per user namespace.
    """

    def __init__(self, *, dim: int = 384, use_faiss: bool = True) -> None:
        self._dim = dim
        self._use_faiss = use_faiss
        self._lock = threading.Lock()
        self._fps: List[NoveltyFingerprint] = []
        self._faiss = None
        self._id_map: List[str] = []

    def _rebuild_faiss(self) -> None:
        if not self._use_faiss or not self._fps:
            self._faiss = None
            self._id_map = []
            return
        try:
            import faiss
            import numpy as np

            vecs = []
            ids = []
            for fp in self._fps:
                emb = fp.novelty_embedding
                if not emb:
                    continue
                v = np.array(emb, dtype="float32")
                if v.ndim == 1:
                    vecs.append(v)
                    ids.append(fp.novelty_id)
            if not vecs:
                return
            mat = np.vstack(vecs)
            d = mat.shape[1]
            index = faiss.IndexFlatIP(d)
            faiss.normalize_L2(mat)
            index.add(mat)
            self._faiss = index
            self._id_map = ids
        except Exception as exc:
            logger.debug("FAISS collision index unavailable: %s", exc)
            self._faiss = None

    def add(self, fp: NoveltyFingerprint) -> None:
        with self._lock:
            self._fps.append(fp)
            self._fps = self._fps[-2000:]
            if self._use_faiss and len(self._fps) % 25 == 0:
                self._rebuild_faiss()

    def register_batch(self, fps: List[NoveltyFingerprint]) -> None:
        with self._lock:
            self._fps.extend(fps)
            self._fps = self._fps[-2000:]
            self._rebuild_faiss()

    def nearest_collision(
        self,
        query: List[float],
        *,
        user_id: str = "",
        top_k: int = 5,
    ) -> Tuple[float, List[Tuple[str, float]]]:
        """
        Returns (max_similarity, [(novelty_id, sim), ...]).
        Cross-user: only exact hash matches considered in governance layer.
        """
        if not query:
            return 0.0, []
        with self._lock:
            if self._faiss is not None and self._id_map:
                try:
                    import faiss
                    import numpy as np

                    q = np.array([query], dtype="float32")
                    faiss.normalize_L2(q)
                    k = min(top_k, len(self._id_map))
                    sims, idxs = self._faiss.search(q, k)
                    hits = []
                    max_sim = 0.0
                    for j, idx in enumerate(idxs[0]):
                        if idx < 0 or idx >= len(self._id_map):
                            continue
                        sim = float(sims[0][j])
                        sim = max(0.0, min(1.0, sim))
                        max_sim = max(max_sim, sim)
                        hits.append((self._id_map[idx], sim))
                    return max_sim, hits
                except Exception:
                    pass
            hits: List[Tuple[str, float]] = []
            max_sim = 0.0
            for fp in reversed(self._fps):
                if user_id and fp.user_id and fp.user_id != user_id:
                    continue
                sim = cosine_similarity(query, fp.novelty_embedding)
                if sim > 0.05:
                    hits.append((fp.novelty_id, sim))
                    max_sim = max(max_sim, sim)
            hits.sort(key=lambda x: -x[1])
            return max_sim, hits[:top_k]
