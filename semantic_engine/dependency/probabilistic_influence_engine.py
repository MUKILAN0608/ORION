"""Probabilistic influence engine combining graph scores with hypothesis probabilities."""

from __future__ import annotations

from typing import Any, Dict, List

from semantic_engine.core.representation import SemanticState
from semantic_engine.dependency.contextual_propagation import propagate_contextual_influence
from semantic_engine.dependency.semantic_dependency_graph import SemanticDependencyGraph


class ProbabilisticInfluenceEngine:
    async def process(
        self,
        state: SemanticState,
        graph: SemanticDependencyGraph,
        source_id: str | None = None,
    ) -> Dict[str, Any]:
        if not graph.graph.nodes:
            texts = [h.text for h in state.hypotheses]
            graph.build_from_texts(texts)
        src = source_id or (next(iter(graph.graph.nodes), None))
        if not src:
            return {"influence": {}, "ranked_nodes": []}
        influence = propagate_contextual_influence(graph, src)
        ranked = sorted(influence.items(), key=lambda kv: kv[1], reverse=True)
        return {
            "influence": influence,
            "ranked_nodes": [{"id": k, "score": v} for k, v in ranked[:20]],
            "source_id": src,
        }

    async def invoke(self, state: SemanticState, graph: SemanticDependencyGraph) -> Dict[str, Any]:
        return await self.process(state, graph)
