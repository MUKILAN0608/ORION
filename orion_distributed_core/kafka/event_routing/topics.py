"""Standard ORION Kafka topic names."""

from __future__ import annotations

SEMANTIC_EVENTS = "orion.semantic.events"
AGENT_OUTPUTS = "orion.agent.outputs"
MEMORY_UPDATES = "orion.memory.updates"
SEMANTIC_MEMORY_EVENTS = "orion.semantic.memory.events"
GRAPH_EVENTS = "orion.graph.events"
TELEMETRY = "orion.telemetry"
PAPER_INGESTION = "orion.paper.ingestion"
NOVELTY_ANALYSIS = "orion.novelty.analysis"
WORKFLOW_EXECUTION = "orion.workflow.execution"
QUANTUM_NLP_STATES = "orion.quantum_nlp.states"
SWARM_COORDINATION = "orion.swarm.coordination"
SWARM_TASKS = "orion.swarm.tasks"
SWARM_VOTES = "orion.swarm.votes"
EXPANSION_EVENTS = "orion.expansion.events"
ANALYTICS_EVENTS = "orion.analytics.events"

ALL_TOPICS = [
    SEMANTIC_EVENTS,
    AGENT_OUTPUTS,
    MEMORY_UPDATES,
    SEMANTIC_MEMORY_EVENTS,
    GRAPH_EVENTS,
    TELEMETRY,
    PAPER_INGESTION,
    NOVELTY_ANALYSIS,
    WORKFLOW_EXECUTION,
    QUANTUM_NLP_STATES,
    SWARM_COORDINATION,
    SWARM_TASKS,
    SWARM_VOTES,
    EXPANSION_EVENTS,
    ANALYTICS_EVENTS,
]

EVENT_TYPE_ROUTING = {
    "agent.output": AGENT_OUTPUTS,
    "semantic.transition": SEMANTIC_EVENTS,
    "memory.update": MEMORY_UPDATES,
    "semantic.memory.episode": SEMANTIC_MEMORY_EVENTS,
    "semantic.memory.graph": SEMANTIC_MEMORY_EVENTS,
    "semantic.memory.replay": SEMANTIC_MEMORY_EVENTS,
    "semantic.memory.sync": SEMANTIC_MEMORY_EVENTS,
    "semantic.memory.novelty.governance": SEMANTIC_MEMORY_EVENTS,
    "graph.update": GRAPH_EVENTS,
    "telemetry": TELEMETRY,
    "paper.ingestion": PAPER_INGESTION,
    "novelty.analysis": NOVELTY_ANALYSIS,
    "workflow.execution": WORKFLOW_EXECUTION,
    "quantum_nlp.state": QUANTUM_NLP_STATES,
    "swarm.coordination": SWARM_COORDINATION,
    "swarm.task": SWARM_TASKS,
    "swarm.vote": SWARM_VOTES,
    "expansion.workflow.start": EXPANSION_EVENTS,
    "expansion.workflow.complete": EXPANSION_EVENTS,
    "expansion.literature.ready": EXPANSION_EVENTS,
    "expansion.telemetry": EXPANSION_EVENTS,
    "analytics.cluster": ANALYTICS_EVENTS,
    "analytics.trend": ANALYTICS_EVENTS,
}
