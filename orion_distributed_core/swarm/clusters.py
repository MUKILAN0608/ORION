"""Specialist swarm cluster definitions mapped to ORION vNext agents."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Tuple

from orion_distributed_core.swarm.models import SwarmClusterRole


@dataclass(frozen=True)
class SwarmClusterSpec:
    cluster_id: str
    display_name: str
    ontology_tags: Tuple[str, ...]
    lead_agent: str
    specialist_agents: Tuple[str, ...]
    role: SwarmClusterRole = SwarmClusterRole.CLUSTER_LEAD
    max_workers: int = 6


SWARM_CLUSTERS: Dict[str, SwarmClusterSpec] = {
    "literature_swarm": SwarmClusterSpec(
        cluster_id="literature_swarm",
        display_name="Literature Intelligence Cluster",
        ontology_tags=("literature", "retrieval", "citation"),
        lead_agent="literature_intelligence",
        specialist_agents=(
            "literature_agent",
            "citation_analyst",
            "reproducibility_auditor",
        ),
        max_workers=8,
    ),
    "semantic_swarm": SwarmClusterSpec(
        cluster_id="semantic_swarm",
        display_name="Quantum Semantic / QIPSR Cluster",
        ontology_tags=("semantic", "qipsr", "nlp", "embedding"),
        lead_agent="semantic_analyst",
        specialist_agents=(
            "quantum_nlp",
            "semantic_graph",
            "debate_moderator",
        ),
        max_workers=6,
    ),
    "planning_swarm": SwarmClusterSpec(
        cluster_id="planning_swarm",
        display_name="Research Planning Cluster",
        ontology_tags=("planning", "gap", "methodology"),
        lead_agent="research_director",
        specialist_agents=(
            "gap_agent",
            "planner_agent",
            "methodology_expert",
        ),
        max_workers=5,
    ),
    "evaluation_swarm": SwarmClusterSpec(
        cluster_id="evaluation_swarm",
        display_name="Benchmark & Evaluation Cluster",
        ontology_tags=("benchmark", "evaluation", "metrics"),
        lead_agent="benchmark_validator",
        specialist_agents=(
            "benchmark_intelligence",
            "scientific_reviewer",
            "hallucination_prevention",
        ),
        max_workers=5,
    ),
    "governance_swarm": SwarmClusterSpec(
        cluster_id="governance_swarm",
        display_name="Governance & Integrity Cluster",
        ontology_tags=("governance", "integrity", "ontology"),
        lead_agent="scientific_critic",
        specialist_agents=(
            "research_integrity",
            "consistency_validation",
            "ontology_guard",
        ),
        max_workers=4,
    ),
    "performance_swarm": SwarmClusterSpec(
        cluster_id="performance_swarm",
        display_name="Performance Control Cluster",
        ontology_tags=("performance", "optimization"),
        lead_agent="perf_execution_optimizer",
        specialist_agents=(
            "perf_load_balancer",
            "perf_branch_pruning",
            "perf_benchmarking",
        ),
        max_workers=4,
    ),
}


def clusters_for_ontology(registry_key: str, mission_ontology: Dict) -> List[SwarmClusterSpec]:
    """Select clusters by mission ontology / registry."""
    key = (registry_key or "").lower()
    tags: List[str] = [key]
    if mission_ontology.get("computer_vision"):
        tags.extend(["vision", "benchmark"])
    if mission_ontology.get("forecasting_mission"):
        tags.extend(["forecasting", "benchmark"])
    if mission_ontology.get("retrieval_mission"):
        tags.append("retrieval")
    if mission_ontology.get("nlp"):
        tags.append("nlp")

    scored: List[tuple[float, SwarmClusterSpec]] = []
    for spec in SWARM_CLUSTERS.values():
        overlap = sum(1 for t in spec.ontology_tags if any(t in tag for tag in tags))
        if overlap > 0:
            scored.append((overlap / max(len(spec.ontology_tags), 1), spec))
    scored.sort(key=lambda x: -x[0])
    if not scored:
        return list(SWARM_CLUSTERS.values())[:3]
    return [s for _, s in scored[:4]]


def all_cluster_ids() -> List[str]:
    return list(SWARM_CLUSTERS.keys())
