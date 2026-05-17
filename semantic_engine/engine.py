"""Main QIPSR orchestrator — async-ready, orchestration-compatible."""

from __future__ import annotations

import asyncio
import logging
from typing import Any, AsyncIterator, Dict, List, Optional

import numpy as np

from semantic_engine.config import QIPSRConfig, get_config
from semantic_engine.fast_path import fast_analyze, fast_semantic_metrics
from semantic_engine.retrieval.probabilistic_retrieval import ProbabilisticSemanticRetriever
from semantic_engine.telemetry.tracing import trace_span
from semantic_engine.topology.topology_reasoning import TopologyReasoner

logger = logging.getLogger("orion.qipsr.engine")

_ENGINE_SINGLETON: Optional["ProbabilisticSemanticEngine"] = None


def get_engine(cfg: Optional[QIPSRConfig] = None) -> "ProbabilisticSemanticEngine":
    global _ENGINE_SINGLETON
    if _ENGINE_SINGLETON is None:
        _ENGINE_SINGLETON = ProbabilisticSemanticEngine(cfg)
    return _ENGINE_SINGLETON


class ProbabilisticSemanticEngine:
    """
    Quantum-*inspired* probabilistic semantic reasoning engine.

    Does NOT claim physical quantum cognition or true quantum computation.
    """

    def __init__(self, cfg: Optional[QIPSRConfig] = None) -> None:
        self.cfg = cfg or get_config()
        np.random.seed(self.cfg.seed)
        self._retriever = ProbabilisticSemanticRetriever(self.cfg)
        self._topology = TopologyReasoner()

    async def analyze(
        self,
        query: str,
        context: str = "",
        candidates: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        with trace_span("qipsr.analyze", {"query_len": len(query), "power": self.cfg.power_mode}):
            if self.cfg.power_mode:
                from semantic_engine.power_path import power_semantic_analysis

                bundle = await asyncio.to_thread(power_semantic_analysis, query, context, self.cfg)
                result = {
                    "state": {"query": query, "hypothesis_influence": bundle.get("hypothesis_influence")},
                    "convergence": bundle.get("convergence"),
                    "encoded_amplitudes": {
                        "backend": bundle.get("backend"),
                        "pennylane_coherence": bundle.get("pennylane_coherence"),
                    },
                    "uncertainty_measurement": {"normalized_uncertainty": bundle.get("uncertainty")},
                    "influence": {"hypothesis_influence": bundle.get("hypothesis_influence")},
                    "topology": {},
                    "visualization": {},
                    "disclaimer": _DISCLAIMER,
                    "mode": "power",
                    "scores": {
                        "semantic_alignment": bundle.get("semantic_alignment"),
                        "coherence": bundle.get("coherence"),
                        "uncertainty": bundle.get("uncertainty"),
                    },
                }
            else:
                include_topology = not self.cfg.fast_mode
                result = await asyncio.to_thread(
                    fast_analyze,
                    query,
                    context,
                    candidates,
                    self.cfg,
                    include_topology=include_topology,
                    include_graph=True,
                )
            if not self.cfg.fast_mode and self.cfg.use_pennylane:
                try:
                    from semantic_engine.embeddings import embed_texts_batched
                    from semantic_engine.pennylane_ops.semantic_encoder import encode_semantic_amplitudes

                    qvec = embed_texts_batched([query], self.cfg)[0]
                    enc = encode_semantic_amplitudes(qvec, self.cfg)
                    result["encoded_amplitudes"] = {
                        "backend": enc.get("backend"),
                        "n_amplitudes": len(enc.get("amplitudes") or []),
                    }
                    result["mode"] = "full"
                except Exception as exc:
                    logger.debug("PennyLane encode skipped: %s", exc)
            return result

    async def retrieve(
        self,
        query: str,
        documents: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        with trace_span("qipsr.retrieve"):
            return await self._retriever.process(query, documents)

    async def topology(self, query: str, texts: List[str]) -> Dict[str, Any]:
        with trace_span("qipsr.topology"):
            return await self._topology.process(texts, query, self.cfg)

    async def uncertainty(self, text: str) -> Dict[str, Any]:
        with trace_span("qipsr.uncertainty"):
            from semantic_engine.embeddings import embed_texts_batched
            from semantic_engine.fast_path import _uncertainty_from_probs

            vec = embed_texts_batched([text], self.cfg)[0]
            if self.cfg.fast_mode:
                return _uncertainty_from_probs(np.array([1.0], dtype=np.float64))
            from semantic_engine.pennylane_ops.uncertainty_measurement import measure_semantic_uncertainty

            return measure_semantic_uncertainty(vec)

    async def dependencies(
        self,
        texts: List[str],
        source_index: int = 0,
    ) -> Dict[str, Any]:
        with trace_span("qipsr.dependencies"):
            from semantic_engine.dependency.semantic_dependency_graph import SemanticDependencyGraph
            from semantic_engine.dependency.contextual_propagation import propagate_contextual_influence
            from semantic_engine.embeddings import embed_texts_batched

            vecs = embed_texts_batched(texts, self.cfg)
            graph = SemanticDependencyGraph()
            graph.build_from_vectors(texts, vecs)
            nodes = list(graph.graph.nodes)
            src = nodes[min(source_index, len(nodes) - 1)] if nodes else ""
            infl = propagate_contextual_influence(graph, src) if src else {}
            return {"graph": graph.to_dict_fast(), "influence": infl}

    async def process(self, query: str, context: str = "", **kwargs: Any) -> Dict[str, Any]:
        return await self.analyze(query, context, kwargs.get("candidates"))

    async def invoke(self, query: str, context: str = "", **kwargs: Any) -> Dict[str, Any]:
        return await self.process(query, context, **kwargs)

    async def stream_analyze(
        self,
        query: str,
        context: str = "",
    ) -> AsyncIterator[Dict[str, Any]]:
        yield {"event": "start", "query": query}
        result = await self.analyze(query, context)
        yield {"event": "convergence", "data": result.get("convergence")}
        yield {"event": "complete", "data": result}

    def analyze_sync(self, query: str, context: str = "", **kwargs: Any) -> Dict[str, Any]:
        return asyncio.run(self.analyze(query, context, kwargs.get("candidates")))

    def metrics_sync(self, topic: str, context: str) -> Dict[str, float]:
        return fast_semantic_metrics(topic, context, self.cfg)


_DISCLAIMER = (
    "Quantum-inspired probabilistic semantic modeling only. "
    "Not physical quantum cognition, quantum consciousness, or qubit-based AGI."
)
