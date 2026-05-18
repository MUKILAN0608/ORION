"""Hierarchical swarm coordinator — queen / cluster-lead / specialist orchestration."""

from __future__ import annotations

import logging
import time
from typing import Any, Dict, List, Optional

from orion_distributed_core.config import get_config
from orion_distributed_core.kafka.orchestration.event_bus import SemanticEventBus
from orion_distributed_core.mcp.agents.registry import register_default_agents
from orion_distributed_core.mcp.orchestration.coordinator import MCPCoordinator
from orion_distributed_core.swarm.confidence import ConfidenceOrchestrator
from orion_distributed_core.swarm.consensus import SemanticVotingEngine
from orion_distributed_core.swarm.decomposition import SwarmTaskDecomposer
from orion_distributed_core.swarm.models import SwarmTask, SwarmTaskStatus, SwarmWorkflow
from orion_distributed_core.swarm.reasoning import CollaborativeReasoningEngine
from orion_distributed_core.swarm.registry import get_swarm_registry
from orion_distributed_core.swarm.routing import SwarmWorkflowRouter
from orion_distributed_core.swarm.scheduler import AsyncSwarmScheduler
from orion_distributed_core.swarm.spawning import DynamicAgentSpawner
from orion_distributed_core.swarm.store import get_swarm_store
from orion_distributed_core.swarm.telemetry import SwarmTelemetry

logger = logging.getLogger("orion.swarm.coordinator")


class HierarchicalSwarmCoordinator:
    """
    Distributed swarm intelligence coordinator.

    Hierarchy:
      Queen → cluster leads → specialists
    Integrates MCP workflows, Kafka events, vNext specialists, QIPSR semantics.
    """

    def __init__(
        self,
        bus: Optional[SemanticEventBus] = None,
        mcp: Optional[MCPCoordinator] = None,
    ) -> None:
        self.bus = bus or SemanticEventBus.get()
        self.mcp = mcp or MCPCoordinator(bus=self.bus)
        register_default_agents(self.mcp)
        self.store = get_swarm_store()
        self.registry = get_swarm_registry()
        self.decomposer = SwarmTaskDecomposer()
        self.spawner = DynamicAgentSpawner(self.registry)
        self.voting = SemanticVotingEngine()
        self.reasoning = CollaborativeReasoningEngine()
        self.confidence = ConfidenceOrchestrator()
        self.router = SwarmWorkflowRouter(self.bus, self.mcp)
        self.scheduler = AsyncSwarmScheduler()
        self.telemetry = SwarmTelemetry(self.bus)

    async def start_swarm_workflow(
        self,
        topic: str,
        *,
        parent_workflow_id: Optional[str] = None,
        ontology_lock: Optional[Dict[str, Any]] = None,
        semantic_collapse: Optional[Dict[str, Any]] = None,
    ) -> SwarmWorkflow:
        cfg = get_config()
        wf = SwarmWorkflow(
            topic=topic,
            parent_workflow_id=parent_workflow_id,
            ontology_lock=ontology_lock or {},
            semantic_collapse=semantic_collapse or {},
            phase="initializing",
        )
        self.router.bind_mcp_workflow(wf)
        self.store.save_workflow(wf)
        await self.router.emit_swarm_phase(wf, "initialized")
        await self.telemetry.record(wf.workflow_id, "swarm.workflow.start", {"topic_len": len(topic)})

        tasks = self.decomposer.decompose(
            wf.workflow_id,
            topic,
            ontology_lock=ontology_lock,
            semantic_collapse=semantic_collapse,
            max_depth=getattr(cfg, "swarm_max_depth", 2),
        )
        for t in tasks:
            self.store.save_task(t)
            await self.router.emit_task_routed(t)

        wf.cluster_ids = list({t.cluster_id for t in tasks if t.cluster_id})
        wf.task_ids = [t.task_id for t in tasks]
        wf.phase = "decomposed"
        self.store.save_workflow(wf)
        return wf

    async def execute_swarm(
        self,
        workflow_id: str,
        *,
        run_consensus: bool = True,
        sandbox_context: str = "",
    ) -> Dict[str, Any]:
        """Full swarm execution: spawn → route → execute → vote → merge."""
        started = time.perf_counter()
        wf = self.store.get_workflow(workflow_id)
        if not wf:
            raise KeyError(f"Swarm workflow not found: {workflow_id}")

        wf.phase = "executing"
        self.store.save_workflow(wf)
        await self.router.emit_swarm_phase(wf, "executing")

        tasks = self.store.list_tasks(workflow_id)
        executable = [
            t
            for t in tasks
            if t.depth > 0 and not self.confidence.should_prune(t)
        ]
        ranked = self.confidence.rank_tasks(executable)

        async def _run_task(task: SwarmTask) -> Dict[str, Any]:
            spec = self.spawner.spawn_for_task(task)
            if not self.confidence.should_route(task, spec):
                task.status = SwarmTaskStatus.PRUNED
                self.store.save_task(task)
                return {"task_id": task.task_id, "pruned": True}

            task.status = SwarmTaskStatus.RUNNING
            self.store.save_task(task)
            result = await self.spawner.execute_agent_brief(
                spec, task, wf.topic, sandbox_context=sandbox_context
            )
            task = self.confidence.update_from_result(task, float(result.get("confidence", 0.4)))
            task.result = result
            task.status = SwarmTaskStatus.COMPLETED
            self.store.save_task(task)

            mcp_id = wf.mcp_workflow_id or workflow_id
            await self.router.emit_agent_output(
                mcp_id,
                spec.agent_id,
                result,
                uncertainty=task.uncertainty,
            )
            return result

        results = await self.scheduler.run_batch(ranked, _run_task)
        await self.telemetry.timing(workflow_id, "execute", started, {"task_count": len(ranked)})

        consensus_results = []
        if run_consensus:
            consensus_results = await self._run_consensus_rounds(wf, ranked)

        merged = self.reasoning.merge_task_results(
            self.store.list_tasks(workflow_id),
            consensus=consensus_results[0] if consensus_results else None,
            qipsr_analysis=wf.semantic_collapse,
        )

        wf.global_confidence = float(merged.get("mean_confidence", 0.5))
        wf.global_uncertainty = float(merged.get("mean_uncertainty", 0.5))
        wf.phase = "completed"
        self.store.save_workflow(wf)
        await self.store.persist_redis(workflow_id)
        await self.router.emit_swarm_phase(wf, "completed", merged)
        if wf.mcp_workflow_id:
            await self.mcp.complete_workflow(wf.mcp_workflow_id, status="completed")

        return {
            "workflow_id": workflow_id,
            "mcp_workflow_id": wf.mcp_workflow_id,
            "phase": wf.phase,
            "task_results": results,
            "consensus": [c.model_dump(mode="json") for c in consensus_results],
            "collaborative_reasoning": merged,
            "telemetry": self.telemetry.snapshot(),
            "replay_events": self.store.replay_events(workflow_id, limit=100),
        }

    async def _run_consensus_rounds(
        self,
        wf: SwarmWorkflow,
        tasks: List[SwarmTask],
    ) -> list:
        outcomes = []
        leaf_tasks = [t for t in tasks if t.status == SwarmTaskStatus.COMPLETED and t.result]
        for task in leaf_tasks[:12]:
            votes = []
            summary = (task.result.get("summary") or "")[:2000]
            if not summary:
                continue
            vote = self.voting.cast_vote(
                wf.workflow_id,
                task.task_id,
                task.agent_id or "unknown",
                summary,
                confidence=task.confidence,
            )
            votes.append(vote)
            self.store.add_vote(vote)
            await self.router.emit_vote(vote)

            task.status = SwarmTaskStatus.VOTING
            consensus = self.voting.aggregate(votes)
            self.store.save_consensus(consensus)
            outcomes.append(consensus)
        return outcomes

    def replay_workflow(self, workflow_id: str, limit: int = 200) -> Dict[str, Any]:
        wf = self.store.get_workflow(workflow_id)
        return {
            "workflow": wf.model_dump(mode="json") if wf else None,
            "tasks": [t.model_dump(mode="json") for t in self.store.list_tasks(workflow_id)],
            "events": self.store.replay_events(workflow_id, limit=limit),
        }


_coordinator: Optional[HierarchicalSwarmCoordinator] = None


def get_swarm_coordinator() -> HierarchicalSwarmCoordinator:
    global _coordinator
    if _coordinator is None:
        _coordinator = HierarchicalSwarmCoordinator()
    return _coordinator
