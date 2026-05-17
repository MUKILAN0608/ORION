"""Standard ORION Kafka topic names."""

from __future__ import annotations

SEMANTIC_EVENTS = "orion.semantic.events"
AGENT_OUTPUTS = "orion.agent.outputs"
MEMORY_UPDATES = "orion.memory.updates"
GRAPH_EVENTS = "orion.graph.events"
TELEMETRY = "orion.telemetry"
PAPER_INGESTION = "orion.paper.ingestion"
NOVELTY_ANALYSIS = "orion.novelty.analysis"
WORKFLOW_EXECUTION = "orion.workflow.execution"
QUANTUM_NLP_STATES = "orion.quantum_nlp.states"

ALL_TOPICS = [
    SEMANTIC_EVENTS,
    AGENT_OUTPUTS,
    MEMORY_UPDATES,
    GRAPH_EVENTS,
    TELEMETRY,
    PAPER_INGESTION,
    NOVELTY_ANALYSIS,
    WORKFLOW_EXECUTION,
    QUANTUM_NLP_STATES,
]

EVENT_TYPE_ROUTING = {
    "agent.output": AGENT_OUTPUTS,
    "semantic.transition": SEMANTIC_EVENTS,
    "memory.update": MEMORY_UPDATES,
    "graph.update": GRAPH_EVENTS,
    "telemetry": TELEMETRY,
    "paper.ingestion": PAPER_INGESTION,
    "novelty.analysis": NOVELTY_ANALYSIS,
    "workflow.execution": WORKFLOW_EXECUTION,
    "quantum_nlp.state": QUANTUM_NLP_STATES,
}
