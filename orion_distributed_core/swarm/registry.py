"""Dynamic swarm agent registry — bridges ORION vNext AgentSpec to swarm workers."""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from orion_distributed_core.swarm.clusters import SWARM_CLUSTERS, SwarmClusterSpec
from orion_distributed_core.swarm.models import SwarmAgentSpec, SwarmClusterRole

logger = logging.getLogger("orion.swarm.registry")


class SwarmAgentRegistry:
    """Registry of spawnable swarm agents with vNext specialist bindings."""

    def __init__(self) -> None:
        self._agents: Dict[str, SwarmAgentSpec] = {}
        self._clusters: Dict[str, SwarmClusterSpec] = dict(SWARM_CLUSTERS)
        self._vnext_registry: Optional[Dict[str, Any]] = None

    def load_vnext_registry(self) -> Dict[str, Any]:
        if self._vnext_registry is None:
            try:
                from agents.vnext_agents import build_agent_registry

                self._vnext_registry = build_agent_registry()
            except ImportError:
                self._vnext_registry = {}
        return self._vnext_registry

    def register(self, spec: SwarmAgentSpec) -> None:
        self._agents[spec.agent_id] = spec

    def get(self, agent_id: str) -> Optional[SwarmAgentSpec]:
        return self._agents.get(agent_id)

    def list_agents(self, cluster_id: Optional[str] = None) -> List[SwarmAgentSpec]:
        if cluster_id:
            return [a for a in self._agents.values() if a.cluster_id == cluster_id]
        return list(self._agents.values())

    def bootstrap_from_clusters(self) -> None:
        """Materialize swarm agents from cluster specs + vNext registry."""
        vnext = self.load_vnext_registry()
        for cluster in self._clusters.values():
            lead_id = f"{cluster.cluster_id}__lead"
            self.register(
                SwarmAgentSpec(
                    agent_id=lead_id,
                    cluster_id=cluster.cluster_id,
                    role=SwarmClusterRole.CLUSTER_LEAD,
                    ontology_tags=list(cluster.ontology_tags),
                    vnext_agent_key=cluster.lead_agent if cluster.lead_agent in vnext else None,
                )
            )
            for spec_id in cluster.specialist_agents:
                aid = f"{cluster.cluster_id}__{spec_id}"
                self.register(
                    SwarmAgentSpec(
                        agent_id=aid,
                        cluster_id=cluster.cluster_id,
                        role=SwarmClusterRole.SPECIALIST,
                        ontology_tags=list(cluster.ontology_tags),
                        vnext_agent_key=spec_id if spec_id in vnext else None,
                    )
                )

    def spawn_specialist(
        self,
        cluster_id: str,
        *,
        ontology_tag: str = "",
        confidence_floor: float = 0.3,
    ) -> SwarmAgentSpec:
        """Dynamically spawn a specialist for a cluster (runtime registration)."""
        import uuid

        spec_id = f"dyn_{uuid.uuid4().hex[:8]}"
        agent_id = f"{cluster_id}__{spec_id}"
        spec = SwarmAgentSpec(
            agent_id=agent_id,
            cluster_id=cluster_id,
            role=SwarmClusterRole.SPECIALIST,
            ontology_tags=[ontology_tag] if ontology_tag else [],
            confidence_floor=confidence_floor,
            metadata={"dynamic": True},
        )
        self.register(spec)
        return spec


_registry: Optional[SwarmAgentRegistry] = None


def get_swarm_registry() -> SwarmAgentRegistry:
    global _registry
    if _registry is None:
        _registry = SwarmAgentRegistry()
        _registry.bootstrap_from_clusters()
    return _registry
