"""Distributed task decomposition for swarm workflows."""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from orion_distributed_core.swarm.clusters import SwarmClusterSpec, clusters_for_ontology
from orion_distributed_core.swarm.models import SwarmTask, SwarmTaskStatus

logger = logging.getLogger("orion.swarm.decomposition")


class SwarmTaskDecomposer:
    """Breaks a scientific mission into cluster-scoped subtasks."""

    def decompose(
        self,
        workflow_id: str,
        topic: str,
        *,
        ontology_lock: Optional[Dict[str, Any]] = None,
        semantic_collapse: Optional[Dict[str, Any]] = None,
        max_depth: int = 2,
    ) -> List[SwarmTask]:
        lock = ontology_lock or {}
        collapse = semantic_collapse or {}
        reg_key = str(lock.get("registry_key") or collapse.get("collapsed_ontology") or "general_ml")
        mission_ont = lock.get("mission_ontology") or {}

        clusters = clusters_for_ontology(reg_key, mission_ont)
        tasks: List[SwarmTask] = []

        # Root coordination task
        tasks.append(
            SwarmTask(
                workflow_id=workflow_id,
                cluster_id="swarm_queen",
                objective=f"Coordinate mission: {topic[:200]}",
                semantic_context={"topic": topic, "registry_key": reg_key, "role": "queen"},
                priority=1.0,
                confidence=float(collapse.get("collapse_confidence", 0.55)),
                uncertainty=float(
                    (collapse.get("semantic_coherence") or {}).get("uncertainty", 0.4)
                ),
                depth=0,
                trace=["decompose:root"],
            )
        )

        for cluster in clusters:
            tasks.append(
                SwarmTask(
                    workflow_id=workflow_id,
                    parent_task_id=tasks[0].task_id,
                    cluster_id=cluster.cluster_id,
                    objective=self._cluster_objective(cluster, topic),
                    semantic_context={
                        "topic": topic,
                        "cluster": cluster.cluster_id,
                        "lead_agent": cluster.lead_agent,
                        "ontology_tags": list(cluster.ontology_tags),
                    },
                    priority=0.85,
                    confidence=0.5,
                    uncertainty=0.45,
                    depth=1,
                    trace=[f"decompose:cluster:{cluster.cluster_id}"],
                )
            )
            if max_depth >= 2:
                for spec_id in cluster.specialist_agents[: cluster.max_workers // 2]:
                    tasks.append(
                        SwarmTask(
                            workflow_id=workflow_id,
                            parent_task_id=tasks[-1].task_id,
                            cluster_id=cluster.cluster_id,
                            agent_id=f"{cluster.cluster_id}__{spec_id}",
                            objective=f"Specialist brief: {spec_id} for {topic[:120]}",
                            semantic_context={
                                "topic": topic,
                                "specialist": spec_id,
                                "cluster": cluster.cluster_id,
                            },
                            priority=0.6,
                            confidence=0.42,
                            uncertainty=0.5,
                            depth=2,
                            status=SwarmTaskStatus.PENDING,
                            trace=[f"decompose:specialist:{spec_id}"],
                        )
                    )

        try:
            from agents.vnext_agents import decompose_research_tasks

            subtasks = decompose_research_tasks(topic, mission_ont)
            for i, st in enumerate(subtasks[:6]):
                label = st if isinstance(st, str) else str(st)
                tasks.append(
                    SwarmTask(
                        workflow_id=workflow_id,
                        parent_task_id=tasks[0].task_id,
                        cluster_id="planning_swarm",
                        objective=label[:300],
                        semantic_context={"vnext_subtask": label, "index": i},
                        priority=0.7,
                        depth=1,
                        trace=["decompose:vnext"],
                    )
                )
        except Exception as exc:
            logger.debug("vNext decompose_research_tasks skipped: %s", exc)

        return tasks

    @staticmethod
    def _cluster_objective(cluster: SwarmClusterSpec, topic: str) -> str:
        return f"[{cluster.display_name}] Analyze and contribute evidence for: {topic[:180]}"
