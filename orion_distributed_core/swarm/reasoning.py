"""Collaborative reasoning merge across swarm branches."""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from orion_distributed_core.swarm.models import SwarmConsensusResult, SwarmTask

logger = logging.getLogger("orion.swarm.reasoning")


class CollaborativeReasoningEngine:
    """Merges specialist outputs into a unified reasoning artifact."""

    def merge_task_results(
        self,
        tasks: List[SwarmTask],
        consensus: Optional[SwarmConsensusResult] = None,
        *,
        qipsr_analysis: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        completed = [t for t in tasks if t.result]
        branches = [
            {
                "task_id": t.task_id,
                "cluster_id": t.cluster_id,
                "agent_id": t.agent_id,
                "confidence": t.confidence,
                "uncertainty": t.uncertainty,
                "summary": (t.result.get("summary") or t.result.get("text") or "")[:800],
            }
            for t in completed
        ]

        merged_text = "\n\n".join(
            f"[{b['cluster_id']}] {b['summary']}" for b in branches if b["summary"]
        )
        if consensus and consensus.winning_hypothesis:
            merged_text = f"CONSENSUS: {consensus.winning_hypothesis}\n\n{merged_text}"

        avg_conf = (
            sum(t.confidence for t in completed) / len(completed) if completed else 0.4
        )
        avg_unc = (
            sum(t.uncertainty for t in completed) / len(completed) if completed else 0.5
        )

        out: Dict[str, Any] = {
            "branch_count": len(branches),
            "merged_reasoning": merged_text[:12_000],
            "mean_confidence": round(avg_conf, 4),
            "mean_uncertainty": round(avg_unc, 4),
            "consensus": consensus.model_dump(mode="json") if consensus else None,
            "branches": branches,
        }
        if qipsr_analysis:
            out["qipsr_alignment"] = qipsr_analysis.get("semantic_alignment_score") or qipsr_analysis.get(
                "semantic_alignment"
            )
        return out
