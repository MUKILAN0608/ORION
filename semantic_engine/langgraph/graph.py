"""LangGraph pipeline for QIPSR."""

from __future__ import annotations

import importlib
import logging
from typing import Any, Dict, Optional

from semantic_engine.langgraph.nodes import (
    QIPSRGraphState,
    node_probabilistic_retrieval,
    node_semantic_convergence,
    node_semantic_dependency,
    node_semantic_reasoning,
    node_topology_reasoning,
)

logger = logging.getLogger("orion.qipsr.langgraph")


def build_qipsr_graph():
    try:
        lg = importlib.import_module("langgraph.graph")
        StateGraph = lg.StateGraph
        START = lg.START
        END = lg.END
    except Exception as exc:
        logger.warning("LangGraph unavailable: %s", exc)
        return None

    graph = StateGraph(QIPSRGraphState)
    graph.add_node("semantic_reasoning", node_semantic_reasoning)
    graph.add_node("semantic_dependency", node_semantic_dependency)
    graph.add_node("semantic_convergence", node_semantic_convergence)
    graph.add_node("topology_reasoning", node_topology_reasoning)
    graph.add_node("probabilistic_retrieval", node_probabilistic_retrieval)

    graph.add_edge(START, "semantic_reasoning")
    graph.add_edge("semantic_reasoning", "semantic_dependency")
    graph.add_edge("semantic_dependency", "semantic_convergence")
    graph.add_edge("semantic_convergence", "topology_reasoning")
    graph.add_edge("topology_reasoning", "probabilistic_retrieval")
    graph.add_edge("probabilistic_retrieval", END)
    return graph.compile()


async def run_qipsr_graph(
    query: str,
    context: str = "",
    documents: Optional[list] = None,
) -> Dict[str, Any]:
    compiled = build_qipsr_graph()
    if compiled is None:
        from semantic_engine.engine import ProbabilisticSemanticEngine

        engine = ProbabilisticSemanticEngine()
        return await engine.analyze(query, context)

    initial: QIPSRGraphState = {
        "query": query,
        "context": context,
        "documents": documents or [],
        "errors": [],
    }
    if hasattr(compiled, "ainvoke"):
        return await compiled.ainvoke(initial)
    return compiled.invoke(initial)
