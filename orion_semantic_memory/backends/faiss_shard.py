"""Optional local FAISS shard for episode embeddings (CPU, flat IP)."""

from __future__ import annotations

import logging
import os
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from orion_semantic_memory.config import SemanticMemoryConfig

logger = logging.getLogger("orion.semmem.faiss")


class FaissEpisodeIndex:
    def __init__(self, cfg: SemanticMemoryConfig) -> None:
        self._cfg = cfg
        self._index = None
        self._ids: List[str] = []
        self._dim = 384

    def _lazy(self):
        if self._index is not None:
            return
        if not self._cfg.use_faiss_local:
            return
        try:
            import faiss  # type: ignore

            self._index = faiss.IndexFlatIP(self._dim)
        except Exception as exc:
            logger.debug("FAISS shard disabled: %s", exc)
            self._index = None

    def add(self, vector_id: str, vector: List[float]) -> None:
        if not self._cfg.use_faiss_local:
            return
        self._lazy()
        if self._index is None:
            return
        arr = np.asarray(vector, dtype=np.float32).reshape(1, -1)
        if arr.shape[1] != self._dim:
            self._dim = int(arr.shape[1])
            import faiss  # type: ignore

            self._index = faiss.IndexFlatIP(self._dim)
        n = np.linalg.norm(arr, axis=1, keepdims=True) + 1e-8
        self._index.add((arr / n).astype(np.float32))
        self._ids.append(vector_id)

    def search(self, query: List[float], k: int = 8) -> List[Tuple[str, float]]:
        if self._index is None or self._index.ntotal == 0:
            return []
        q = np.asarray(query, dtype=np.float32).reshape(1, -1)
        n = np.linalg.norm(q, axis=1, keepdims=True) + 1e-8
        qn = (q / n).astype(np.float32)
        scores, idxs = self._index.search(qn, min(k, self._index.ntotal))
        out: List[Tuple[str, float]] = []
        for j, sc in zip(idxs[0], scores[0]):
            if 0 <= j < len(self._ids):
                out.append((self._ids[j], float(sc)))
        return out

    def persist_npz(self) -> None:
        if not self._cfg.faiss_index_path or self._index is None:
            return
        try:
            import faiss  # type: ignore

            faiss.write_index(self._index, self._cfg.faiss_index_path + ".index")
            np.savez_compressed(self._cfg.faiss_index_path + ".meta.npz", ids=np.array(self._ids, dtype=object))
        except Exception as exc:
            logger.debug("FAISS persist skipped: %s", exc)

    def load_npz(self) -> None:
        path = self._cfg.faiss_index_path
        if not path or not os.path.isfile(path + ".index"):
            return
        try:
            import faiss  # type: ignore

            self._index = faiss.read_index(path + ".index")
            meta = np.load(path + ".meta.npz", allow_pickle=True)
            self._ids = [str(x) for x in meta["ids"].tolist()]
        except Exception as exc:
            logger.debug("FAISS load skipped: %s", exc)
