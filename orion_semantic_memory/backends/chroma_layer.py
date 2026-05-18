"""Optional ChromaDB collection for L1 compressed layer."""

from __future__ import annotations

import logging
import os
from typing import Any, Dict, List, Optional

from orion_semantic_memory.config import SemanticMemoryConfig

logger = logging.getLogger("orion.semmem.chroma")


class ChromaLayerStore:
    def __init__(self, cfg: SemanticMemoryConfig) -> None:
        self._cfg = cfg
        self._collection: Any = None
        self._unavailable = False

    def _lazy(self):
        if self._unavailable or not self._cfg.use_chroma_layer:
            return None
        if self._collection is not None:
            return self._collection
        try:
            import chromadb  # type: ignore
            from chromadb.config import Settings  # type: ignore

            path = self._cfg.chroma_path or ".orion_chroma"
            os.makedirs(path, exist_ok=True)
            client = chromadb.PersistentClient(path=path, settings=Settings(anonymized_telemetry=False))
            self._collection = client.get_or_create_collection(
                name="orion_semantic_memory_l1",
                metadata={"hnsw:space": "cosine"},
            )
            return self._collection
        except Exception as exc:
            logger.debug("Chroma unavailable: %s", exc)
            self._unavailable = True
            return None

    def upsert(self, ids: List[str], documents: List[str], metadatas: Optional[List[Dict[str, Any]]] = None) -> None:
        coll = self._lazy()
        if coll is None:
            return
        try:
            coll.upsert(ids=ids, documents=documents, metadatas=metadatas)
        except Exception as exc:
            logger.warning("Chroma upsert: %s", exc)

    def query(self, text: str, n: int = 5) -> List[Dict[str, Any]]:
        coll = self._lazy()
        if coll is None:
            return []
        try:
            res = coll.query(query_texts=[text], n_results=n)
            out = []
            for i, did in enumerate(res.get("ids", [[]])[0] or []):
                out.append(
                    {
                        "id": did,
                        "document": (res.get("documents", [[]])[0] or [""])[i],
                        "metadata": (res.get("metadatas", [[]])[0] or [{}])[i],
                        "distance": (res.get("distances", [[]])[0] or [0.0])[i],
                    }
                )
            return out
        except Exception as exc:
            logger.warning("Chroma query: %s", exc)
            return []
