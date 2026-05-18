"""Dynamic agent spawning for swarm clusters."""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from orion_distributed_core.swarm.models import SwarmAgentSpec, SwarmClusterRole, SwarmTask
from orion_distributed_core.swarm.registry import SwarmAgentRegistry, get_swarm_registry

logger = logging.getLogger("orion.swarm.spawning")


class DynamicAgentSpawner:
    """Spawns runtime specialists and binds them to MCP / vNext execution."""

    def __init__(self, registry: Optional[SwarmAgentRegistry] = None) -> None:
        self.registry = registry or get_swarm_registry()

    def spawn_for_task(self, task: SwarmTask) -> SwarmAgentSpec:
        if task.agent_id:
            existing = self.registry.get(task.agent_id)
            if existing:
                return existing

        cluster_id = task.cluster_id or "planning_swarm"
        tag = ""
        tags = task.semantic_context.get("ontology_tags")
        if isinstance(tags, list) and tags:
            tag = str(tags[0])
        spec = self.registry.spawn_specialist(
            cluster_id,
            ontology_tag=tag,
            confidence_floor=max(0.2, task.confidence * 0.85),
        )
        task.agent_id = spec.agent_id
        return spec

    def scale_cluster(
        self,
        cluster_id: str,
        count: int,
        *,
        ontology_tag: str = "",
    ) -> List[SwarmAgentSpec]:
        count = max(1, min(count, 12))
        spawned: List[SwarmAgentSpec] = []
        for _ in range(count):
            spawned.append(
                self.registry.spawn_specialist(cluster_id, ontology_tag=ontology_tag)
            )
        return spawned

    async def execute_agent_brief(
        self,
        spec: SwarmAgentSpec,
        task: SwarmTask,
        topic: str,
        *,
        sandbox_context: str = "",
    ) -> Dict[str, Any]:
        """Run vNext specialist brief when bound; else return structured stub."""
        if not spec.vnext_agent_key:
            return {
                "agent_id": spec.agent_id,
                "summary": f"[{spec.cluster_id}] Placeholder brief for {task.objective[:200]}",
                "confidence": task.confidence,
            }
        try:
            import asyncio

            from agents.vnext_agents import run_specialist_brief

            text = await asyncio.to_thread(
                run_specialist_brief,
                spec.vnext_agent_key,
                topic,
                topic,
                sandbox_context or task.objective,
            )
            conf = min(0.92, 0.45 + 0.02 * min(len(text or ""), 120))
            return {
                "agent_id": spec.agent_id,
                "vnext_key": spec.vnext_agent_key,
                "summary": (text or "")[:4000],
                "confidence": conf,
            }
        except Exception as exc:
            logger.warning("specialist brief %s failed: %s", spec.vnext_agent_key, exc)
            return {
                "agent_id": spec.agent_id,
                "error": str(exc),
                "summary": "",
                "confidence": 0.25,
            }
