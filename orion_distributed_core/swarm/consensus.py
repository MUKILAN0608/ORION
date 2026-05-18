"""Semantic voting and consensus mechanisms."""

from __future__ import annotations

import logging
from collections import defaultdict
from typing import Any, Dict, List, Optional

from orion_distributed_core.swarm.models import SwarmConsensusResult, SwarmVote

logger = logging.getLogger("orion.swarm.consensus")


class SemanticVotingEngine:
    """
    Confidence-weighted semantic voting across swarm agents.
    Uses embedding similarity when available; falls back to text overlap.
    """

    def __init__(self, similarity_threshold: float = 0.72) -> None:
        self.similarity_threshold = similarity_threshold

    def cast_vote(
        self,
        workflow_id: str,
        task_id: str,
        agent_id: str,
        hypothesis: str,
        *,
        confidence: float = 0.5,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> SwarmVote:
        weight = max(0.05, min(1.0, confidence))
        return SwarmVote(
            workflow_id=workflow_id,
            task_id=task_id,
            agent_id=agent_id,
            hypothesis=hypothesis.strip(),
            weight=weight,
            confidence=confidence,
            metadata=metadata or {},
        )

    def aggregate(self, votes: List[SwarmVote]) -> SwarmConsensusResult:
        if not votes:
            return SwarmConsensusResult(
                workflow_id="",
                task_id="",
                winning_hypothesis="",
                consensus_confidence=0.0,
                vote_count=0,
            )

        workflow_id = votes[0].workflow_id
        task_id = votes[0].task_id

        # Cluster similar hypotheses
        buckets: Dict[str, List[SwarmVote]] = defaultdict(list)
        for v in votes:
            key = self._canonical_key(v.hypothesis)
            merged = False
            for bk in list(buckets.keys()):
                if self._hypothesis_similar(bk, key):
                    buckets[bk].append(v)
                    merged = True
                    break
            if not merged:
                buckets[key].append(v)

        best_key = max(buckets.keys(), key=lambda k: sum(x.weight for x in buckets[k]))
        best_votes = buckets[best_key]
        total_weight = sum(v.weight for v in votes) or 1.0
        winner_weight = sum(v.weight for v in best_votes)
        consensus_conf = winner_weight / total_weight
        dissent = 1.0 - (len(best_votes) / max(len(votes), 1))

        winning = max(best_votes, key=lambda v: v.weight).hypothesis

        return SwarmConsensusResult(
            workflow_id=workflow_id,
            task_id=task_id,
            winning_hypothesis=winning,
            consensus_confidence=round(consensus_conf, 4),
            vote_count=len(votes),
            dissent_ratio=round(dissent, 4),
            votes=votes,
            reasoning_merge={
                "bucket_count": len(buckets),
                "winner_agents": [v.agent_id for v in best_votes],
            },
        )

    def _canonical_key(self, text: str) -> str:
        return " ".join((text or "").lower().split()[:24])

    def _hypothesis_similar(self, a: str, b: str) -> bool:
        if a == b:
            return True
        ta, tb = set(a.split()), set(b.split())
        if not ta or not tb:
            return False
        jaccard = len(ta & tb) / len(ta | tb)
        if jaccard >= self.similarity_threshold:
            return True
        try:
            from semantic_engine.embeddings import embed_texts, cosine_similarity

            vecs = embed_texts([a[:500], b[:500]])
            if len(vecs) >= 2:
                return float(cosine_similarity(vecs[0], vecs[1])) >= self.similarity_threshold
        except Exception:
            pass
        return jaccard >= 0.55
