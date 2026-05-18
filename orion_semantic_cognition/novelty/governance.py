"""Advanced novelty governance — multi-signal collision, tiered actions, FAISS-assisted priors."""

from __future__ import annotations

import logging
from typing import List, Optional, Tuple

from orion_semantic_cognition.config import HGFCConfig
from orion_semantic_cognition.models import GovernanceTier, GovernanceVerdict, NoveltyFingerprint
from orion_semantic_cognition.novelty.collision_index import NoveltyCollisionIndex
from orion_semantic_cognition.novelty.fingerprint import cosine_sim

logger = logging.getLogger("orion.hgfc.governance")


class NoveltyGovernanceEngine:
    def __init__(self, cfg: HGFCConfig) -> None:
        self.cfg = cfg
        self._history: List[NoveltyFingerprint] = []
        self._index = NoveltyCollisionIndex(
            dim=cfg.embedding_dim,
            use_faiss=cfg.use_faiss_collision_index,
        )

    def register_history(self, fps: List[NoveltyFingerprint]) -> None:
        self._history = list(fps[-500:])
        self._index.register_batch(self._history)

    def assess(
        self,
        fp: NoveltyFingerprint,
        *,
        prior_fps: Optional[List[NoveltyFingerprint]] = None,
        graph_saturation: float = 0.0,
        field_saturation: float = 0.0,
    ) -> GovernanceVerdict:
        priors = prior_fps if prior_fps is not None else self._history
        reasons: List[str] = []
        max_sem = 0.0
        max_topo = 0.0
        max_meth = 0.0
        max_emb = 0.0
        cross_user_hash_collision = False

        for p in priors:
            same_user = not p.user_id or not fp.user_id or p.user_id == fp.user_id
            if p.semantic_fingerprint == fp.semantic_fingerprint:
                max_sem = 1.0
                if not same_user:
                    cross_user_hash_collision = True
            if same_user:
                if p.topology_signature == fp.topology_signature:
                    max_topo = 0.95
                if p.methodology_fingerprint == fp.methodology_fingerprint:
                    max_meth = 0.9
                max_emb = max(max_emb, cosine_sim(fp.novelty_embedding, p.novelty_embedding))

        index_max, nearest_hits = self._index.nearest_collision(
            fp.novelty_embedding,
            user_id=fp.user_id,
            top_k=3,
        )
        max_emb = max(max_emb, index_max)
        nearest_id = nearest_hits[0][0] if nearest_hits else ""
        nearest_sim = nearest_hits[0][1] if nearest_hits else 0.0

        if cross_user_hash_collision:
            reasons.append("cross_user_semantic_hash_collision")

        # Multi-signal collision probability (calibrated blend)
        collision_prob = round(
            min(
                1.0,
                0.30 * max_sem
                + 0.22 * max_topo
                + 0.18 * max_meth
                + 0.38 * max_emb
                + 0.12 * field_saturation
                + 0.08 * graph_saturation
                + (0.15 if cross_user_hash_collision else 0.0),
            ),
            4,
        )
        recursive_risk = round(
            min(
                1.0,
                collision_prob * 0.82
                + field_saturation * 0.22
                + graph_saturation * 0.18
                + (0.12 if max_sem >= 1.0 else 0.0),
            ),
            4,
        )
        originality = round(
            max(
                0.0,
                1.0
                - collision_prob * 0.68
                - recursive_risk * 0.22
                + fp.semantic_entropy * 0.18
                - field_saturation * 0.08,
            ),
            4,
        )

        accepted = (
            collision_prob < self.cfg.collision_threshold
            and recursive_risk < self.cfg.recursive_risk_threshold
            and originality >= self.cfg.originality_min_score
        )

        tier, action = self._resolve_tier(
            accepted=accepted,
            collision_prob=collision_prob,
            recursive_risk=recursive_risk,
            originality=originality,
        )

        if collision_prob >= self.cfg.collision_threshold:
            reasons.append(f"collision_probability={collision_prob} >= threshold={self.cfg.collision_threshold}")
        if recursive_risk >= self.cfg.recursive_risk_threshold:
            reasons.append(f"recursive_novelty_risk={recursive_risk}")
        if originality < self.cfg.originality_min_score:
            reasons.append(f"originality_score={originality} below minimum={self.cfg.originality_min_score}")
        if nearest_sim > 0.85:
            reasons.append(f"nearest_prior_similarity={nearest_sim} id={nearest_id}")

        sparse_hints: List[str] = []
        if tier in (GovernanceTier.EXPLORE_SPARSE, GovernanceTier.DIVERGE, GovernanceTier.REJECT):
            sparse_hints = [
                "Traverse interdisciplinary bridge nodes between weakly connected concept clusters.",
                "Increase hop depth into low-degree frontier nodes (sparse topology).",
                "Reframe methodology fingerprint — avoid dominant literature methodology clusters.",
                "Apply semantic divergence penalty against quarantined novelty in this workflow.",
            ]

        confidence_band = (
            "high"
            if abs(collision_prob - self.cfg.collision_threshold) > 0.15
            else "medium"
            if abs(collision_prob - self.cfg.collision_threshold) > 0.05
            else "low"
        )

        fp.collision_probability = collision_prob
        fp.originality_score = originality
        self._index.add(fp)

        return GovernanceVerdict(
            accepted=accepted,
            collision_probability=collision_prob,
            originality_score=originality,
            recursive_risk=recursive_risk,
            saturation_estimate=round(max(field_saturation, graph_saturation), 4),
            action=action,
            tier=tier,
            confidence_band=confidence_band,
            nearest_prior_id=nearest_id,
            nearest_prior_similarity=round(nearest_sim, 4),
            reasons=reasons,
            sparse_exploration_hints=sparse_hints,
        )

    def _resolve_tier(
        self,
        *,
        accepted: bool,
        collision_prob: float,
        recursive_risk: float,
        originality: float,
    ) -> Tuple[GovernanceTier, str]:
        if accepted and collision_prob < self.cfg.governance_tier_monitor_threshold:
            return GovernanceTier.ACCEPT, "accept"
        if accepted:
            return GovernanceTier.MONITOR, "accept_with_monitoring"
        if recursive_risk >= self.cfg.recursive_risk_threshold:
            return GovernanceTier.REJECT, "reject_recursive_collapse"
        if collision_prob >= self.cfg.collision_threshold and self.cfg.force_sparse_on_collision:
            return GovernanceTier.EXPLORE_SPARSE, "reject_or_explore_sparse"
        if collision_prob >= self.cfg.collision_threshold * 0.85:
            return GovernanceTier.DIVERGE, "force_semantic_divergence"
        return GovernanceTier.REJECT, "reject_low_originality"
