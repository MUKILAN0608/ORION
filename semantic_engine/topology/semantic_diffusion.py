"""Semantic diffusion over topology neighborhoods."""

from __future__ import annotations

from typing import Dict, List

import numpy as np

from semantic_engine.embeddings import cosine_similarity


def diffuse_semantic_scores(
    seed_scores: Dict[int, float],
    adjacency: List[List[int]],
    steps: int = 2,
    alpha: float = 0.6,
) -> Dict[int, float]:
    n = len(adjacency)
    scores = np.zeros(n, dtype=np.float32)
    for idx, val in seed_scores.items():
        if 0 <= idx < n:
            scores[idx] = val
    for _ in range(steps):
        new = scores.copy()
        for i in range(n):
            neighbors = adjacency[i]
            if not neighbors:
                continue
            spread = np.mean([scores[j] for j in neighbors])
            new[i] = alpha * scores[i] + (1 - alpha) * spread
        scores = new
    return {i: round(float(scores[i]), 6) for i in range(n) if scores[i] > 1e-6}
