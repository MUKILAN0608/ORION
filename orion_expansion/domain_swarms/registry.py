"""Domain-specialized scientific swarms."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

from orion_expansion.config import ExpansionConfig


@dataclass(frozen=True)
class DomainSwarmSpec:
    swarm_id: str
    display_name: str
    ontology_registry_keys: Tuple[str, ...]
    lead_agent: str
    specialists: Tuple[str, ...]
    graph_tags: Tuple[str, ...]
    retrieval_filters: Tuple[str, ...]


DOMAIN_SWARM_REGISTRY: Dict[str, DomainSwarmSpec] = {
    "healthcare_intelligence": DomainSwarmSpec(
        swarm_id="healthcare_intelligence",
        display_name="Healthcare & Clinical Intelligence",
        ontology_registry_keys=("healthcare", "clinical", "biomedical"),
        lead_agent="healthcare_research_director",
        specialists=("clinical_trial_analyst", "biomedical_literature", "fda_regulatory"),
        graph_tags=("clinical", "biomedical", "trial"),
        retrieval_filters=("pubmed", "clinical"),
    ),
    "robotics_intelligence": DomainSwarmSpec(
        swarm_id="robotics_intelligence",
        display_name="Robotics & Embodied AI",
        ontology_registry_keys=("robotics", "embodied_ai", "control"),
        lead_agent="robotics_research_director",
        specialists=("motion_planning", "sim2real", "manipulation"),
        graph_tags=("robotics", "control", "perception"),
        retrieval_filters=("iros", "icra"),
    ),
    "cybersecurity_intelligence": DomainSwarmSpec(
        swarm_id="cybersecurity_intelligence",
        display_name="Cybersecurity Intelligence",
        ontology_registry_keys=("cybersecurity", "threat_detection"),
        lead_agent="security_research_director",
        specialists=("intrusion_detection", "malware_analysis", "zero_trust"),
        graph_tags=("security", "network", "threat"),
        retrieval_filters=("ndss", "ccs"),
    ),
    "climate_intelligence": DomainSwarmSpec(
        swarm_id="climate_intelligence",
        display_name="Climate & Environmental Intelligence",
        ontology_registry_keys=("climate", "environmental", "hydrology"),
        lead_agent="climate_research_director",
        specialists=("forecasting", "remote_sensing", "carbon_modeling"),
        graph_tags=("climate", "forecast", "environment"),
        retrieval_filters=("climate", "agronomy"),
    ),
    "wireless_intelligence": DomainSwarmSpec(
        swarm_id="wireless_intelligence",
        display_name="Wireless & 6G Systems",
        ontology_registry_keys=("wireless", "6g", "rf"),
        lead_agent="wireless_research_director",
        specialists=("channel_modeling", "beamforming", "mimo"),
        graph_tags=("wireless", "ofdm", "spectrum"),
        retrieval_filters=("ieee_comsoc", "wcnc"),
    ),
    "rl_research": DomainSwarmSpec(
        swarm_id="rl_research",
        display_name="Reinforcement Learning Research",
        ontology_registry_keys=("reinforcement_learning", "sequential_decision"),
        lead_agent="rl_research_director",
        specialists=("policy_gradient", "multi_agent_rl", "offline_rl"),
        graph_tags=("rl", "mdp", "policy"),
        retrieval_filters=("rl", "icml"),
    ),
    "quantum_computing": DomainSwarmSpec(
        swarm_id="quantum_computing",
        display_name="Quantum Computing Research",
        ontology_registry_keys=("quantum_computing", "quantum_ml"),
        lead_agent="quantum_research_director",
        specialists=("variational_circuits", "error_mitigation", "quantum_algorithms"),
        graph_tags=("quantum", "qubit", "circuit"),
        retrieval_filters=("quantum", "qip"),
    ),
    "bioinformatics_intelligence": DomainSwarmSpec(
        swarm_id="bioinformatics_intelligence",
        display_name="Bioinformatics Intelligence",
        ontology_registry_keys=("bioinformatics", "genomics"),
        lead_agent="bioinformatics_director",
        specialists=("sequence_analysis", "pathway_modeling", "single_cell"),
        graph_tags=("genomics", "protein", "pathway"),
        retrieval_filters=("genomics", "bioinformatics"),
    ),
}


def match_domain_swarms(
    ontology_lock: Dict[str, Any],
    topic: str = "",
    *,
    cfg: Optional[ExpansionConfig] = None,
) -> Dict[str, Any]:
    cfg = cfg or ExpansionConfig.from_env()
    reg = str(ontology_lock.get("registry_key", "")).lower()
    topic_l = (topic or "").lower()
    matched: List[Dict[str, Any]] = []

    for spec in DOMAIN_SWARM_REGISTRY.values():
        keys = spec.ontology_registry_keys
        hit = any(k in reg or k in topic_l for k in keys)
        if hit:
            matched.append(
                {
                    "swarm_id": spec.swarm_id,
                    "display_name": spec.display_name,
                    "lead_agent": spec.lead_agent,
                    "specialists": list(spec.specialists),
                    "graph_tags": list(spec.graph_tags),
                }
            )

    return {
        "matched_swarms": matched[:4],
        "interdisciplinary_coordination": len(matched) > 1,
        "engine": "domain_specialized_swarm_registry",
    }


def build_domain_pipeline(
    swarm_id: str,
    *,
    topic: str,
    workflow_id: str = "",
) -> Dict[str, Any]:
    spec = DOMAIN_SWARM_REGISTRY.get(swarm_id)
    if not spec:
        return {"error": f"unknown_swarm:{swarm_id}"}
    return {
        "swarm_id": spec.swarm_id,
        "pipeline": {
            "retrieval_filters": list(spec.retrieval_filters),
            "graph_tags": list(spec.graph_tags),
            "agents": [spec.lead_agent, *spec.specialists],
        },
        "workflow_id": workflow_id,
        "topic": topic,
    }
