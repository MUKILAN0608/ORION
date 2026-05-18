"""Confidence-aware swarm orchestration."""

from __future__ import annotations

from typing import List, Tuple

from orion_distributed_core.swarm.models import SwarmAgentSpec, SwarmTask, SwarmTaskStatus


class ConfidenceOrchestrator:
    """Routes and prunes tasks based on confidence / uncertainty."""

    def __init__(
        self,
        *,
        min_route_confidence: float = 0.28,
        prune_below: float = 0.18,
        dominance_ratio: float = 1.35,
    ) -> None:
        self.min_route_confidence = min_route_confidence
        self.prune_below = prune_below
        self.dominance_ratio = dominance_ratio

    def rank_tasks(self, tasks: List[SwarmTask]) -> List[SwarmTask]:
        return sorted(
            tasks,
            key=lambda t: (t.priority * t.confidence * (1.0 - t.uncertainty * 0.5)),
            reverse=True,
        )

    def should_route(self, task: SwarmTask, agent: SwarmAgentSpec) -> bool:
        if task.confidence < self.prune_below:
            return False
        return task.confidence >= max(self.min_route_confidence, agent.confidence_floor * 0.9)

    def should_prune(self, task: SwarmTask) -> bool:
        return task.confidence < self.prune_below or task.uncertainty > 0.92

    def update_from_result(self, task: SwarmTask, result_confidence: float) -> SwarmTask:
        task.confidence = round(0.55 * task.confidence + 0.45 * result_confidence, 4)
        task.uncertainty = round(max(0.05, 1.0 - task.confidence * 0.85), 4)
        return task

    def select_dominant_branch(self, tasks: List[SwarmTask]) -> Tuple[SwarmTask | None, List[SwarmTask]]:
        ranked = self.rank_tasks([t for t in tasks if t.status != SwarmTaskStatus.PRUNED])
        if not ranked:
            return None, []
        best = ranked[0]
        if len(ranked) < 2:
            return best, ranked[1:]
        second = ranked[1]
        margin = best.confidence / max(second.confidence, 0.01)
        if margin >= self.dominance_ratio:
            return best, ranked[1:]
        return None, ranked
