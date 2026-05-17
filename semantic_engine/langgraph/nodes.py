"""LangGraph nodes for QIPSR — serializable semantic states, async invoke/process."""

from __future__ import annotations

from typing import Any, Dict, TypedDict

from semantic_engine.convergence.convergence import converge_semantic_state
from semantic_engine.core.representation import SemanticState
from semantic_engine.dependency.probabilistic_influence_engine import ProbabilisticInfluenceEngine
from semantic_engine.dependency.semantic_dependency_graph import SemanticDependencyGraph
from semantic_engine.engine import ProbabilisticSemanticEngine
from semantic_engine.retrieval.probabilistic_retrieval import ProbabilisticSemanticRetriever
from semantic_engine.topology.topology_reasoning import TopologyReasoner


class QIPSRGraphState(TypedDict, total=False):
    query: str
    context: str
    documents: list
    semantic_state: dict
    convergence: dict
    retrieval: dict
    topology: dict
    dependencies: dict
    errors: list


_engine = ProbabilisticSemanticEngine()


async def node_semantic_reasoning(state: QIPSRGraphState) -> QIPSRGraphState:
    out = await _engine.analyze(state.get("query", ""), state.get("context", ""))
    return {
        **state,
        "semantic_state": out.get("state", {}),
        "convergence": out.get("convergence", {}),
    }


async def node_semantic_dependency(state: QIPSRGraphState) -> QIPSRGraphState:
    sem = state.get("semantic_state") or {}
    hyps = [h.get("text", "") for h in sem.get("hypotheses", [])]
    graph = SemanticDependencyGraph()
    graph.build_from_texts(hyps)
    st = SemanticState.from_dict(sem)
    infl = await ProbabilisticInfluenceEngine().process(st, graph)
    return {**state, "dependencies": {"graph": graph.to_dict(), "influence": infl}}


async def node_semantic_convergence(state: QIPSRGraphState) -> QIPSRGraphState:
    sem = state.get("semantic_state") or {}
    st = SemanticState.from_dict(sem)
    conv = converge_semantic_state(st)
    return {**state, "convergence": conv, "semantic_state": st.to_dict()}


async def node_topology_reasoning(state: QIPSRGraphState) -> QIPSRGraphState:
    sem = state.get("semantic_state") or {}
    texts = [h.get("text", "") for h in sem.get("hypotheses", [])]
    topo = await TopologyReasoner().process(texts, state.get("query", ""))
    return {**state, "topology": topo}


async def node_probabilistic_retrieval(state: QIPSRGraphState) -> QIPSRGraphState:
    docs = state.get("documents") or []
    ret = await ProbabilisticSemanticRetriever().process(state.get("query", ""), docs)
    return {**state, "retrieval": ret}


# Sync wrappers for LangGraph sync execution paths
def node_semantic_reasoning_sync(state: QIPSRGraphState) -> QIPSRGraphState:
    import asyncio

    return asyncio.run(node_semantic_reasoning(state))
