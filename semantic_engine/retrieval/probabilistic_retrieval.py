"""Probabilistic semantic retrieval: R(d) = Σ P(qᵢ) × similarity(qᵢ, d)."""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

import numpy as np

from semantic_engine.config import QIPSRConfig, get_config
from semantic_engine.core.representation import SemanticState, initialize_state
from semantic_engine.convergence.convergence import converge_semantic_state
from semantic_engine.embeddings import embed_texts_batched
from semantic_engine.topology.topology_reasoning import TopologyReasoner, topology_from_vectors

logger = logging.getLogger("orion.qipsr.retrieval")


class ProbabilisticSemanticRetriever:
    def __init__(self, cfg: Optional[QIPSRConfig] = None) -> None:
        self.cfg = cfg or get_config()
        self._faiss_index = None
        self._doc_texts: List[str] = []
        self._doc_ids: List[str] = []

    def _ensure_faiss(self, doc_embeddings: np.ndarray) -> None:
        try:
            import faiss  # type: ignore

            dim = doc_embeddings.shape[1]
            index = faiss.IndexFlatIP(dim)
            norms = np.linalg.norm(doc_embeddings, axis=1, keepdims=True) + 1e-8
            normed = (doc_embeddings / norms).astype(np.float32)
            index.add(normed)
            self._faiss_index = index
        except Exception as exc:
            logger.debug("FAISS unavailable: %s", exc)
            self._faiss_index = None

    async def process(
        self,
        query: str,
        documents: List[Dict[str, Any]],
        state: Optional[SemanticState] = None,
    ) -> Dict[str, Any]:
        cfg = self.cfg
        texts = [str(d.get("text") or d.get("title") or d.get("content") or "") for d in documents]
        ids = [str(d.get("id", f"d{i}")) for i, d in enumerate(documents)]
        if not texts:
            return {"results": [], "query_state": {}}

        q_variants = [query, f"interpretation: {query}", f"contextual: {query}"][
            : cfg.fast_max_hypotheses if cfg.fast_mode else cfg.max_hypotheses
        ]
        all_vecs = embed_texts_batched(q_variants + texts, cfg)
        q_vecs = all_vecs[: len(q_variants)]
        doc_vecs = all_vecs[len(q_variants) :]
        self._doc_texts = texts
        self._doc_ids = ids
        self._ensure_faiss(doc_vecs)

        if state is None:
            state = initialize_state(query, q_variants, q_vecs, cfg)

        converge_semantic_state(state, cfg)
        probs = np.array([h.probability for h in state.hypotheses], dtype=np.float32)
        q_mat = np.stack(
            [np.asarray(h.embedding, dtype=np.float32) for h in state.hypotheses],
            axis=0,
        )
        # R(d) = sum_i P(q_i) * sim(q_i, d)
        score_vec = probs @ (q_mat @ doc_vecs.T)
        scores = {ids[j]: float(score_vec[j]) for j in range(len(ids))}

        ranked = sorted(scores.items(), key=lambda kv: kv[1], reverse=True)[: cfg.retrieval_top_k]
        qvec = q_vecs[0]
        if cfg.fast_mode:
            topo = topology_from_vectors(texts, doc_vecs, qvec, cfg)
        else:
            topo = await TopologyReasoner().process(texts, query, cfg)

        results = []
        for doc_id, score in ranked:
            idx = ids.index(doc_id)
            results.append(
                {
                    "id": doc_id,
                    "text": texts[idx],
                    "score": round(score, 6),
                    "metadata": documents[idx].get("metadata", {}),
                }
            )

        return {
            "results": results,
            "query_state": state.to_dict(),
            "topology": topo,
            "retrieval_formula": "R(d)=sum_i P(q_i)*sim(q_i,d)",
        }

    async def invoke(
        self,
        query: str,
        documents: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        return await self.process(query, documents)

    async def retrieve_from_memory(
        self,
        query: str,
        topic: str,
        user_id: str = "",
        top_k: int = 10,
        workflow_id: str = "",
    ) -> Dict[str, Any]:
        """Optional Pinecone-backed retrieval via ORION vector store + ADSM auxiliary chunks."""
        try:
            from memmory.vector_store import retrieve_context

            ctx = retrieve_context(topic or query, top_k=top_k, user_id=user_id or None)
            docs = [{"id": f"mem{i}", "text": chunk} for i, chunk in enumerate((ctx or "").split("\n\n")) if chunk.strip()]
            try:
                from orion_semantic_memory.integration import memory_documents_for_retrieval

                extra = await memory_documents_for_retrieval(query, topic or query, user_id, workflow_id)
                docs.extend(extra)
            except Exception:
                pass
            return await self.process(query, docs)
        except Exception as exc:
            logger.warning("Memory retrieval failed: %s", exc)
            return await self.process(query, [])
