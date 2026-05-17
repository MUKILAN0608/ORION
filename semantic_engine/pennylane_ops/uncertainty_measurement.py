"""Uncertainty transforms on semantic amplitudes."""

from __future__ import annotations

from typing import Any, Dict, List

import numpy as np

from semantic_engine.config import get_config
from semantic_engine.pennylane_ops.semantic_encoder import encode_semantic_amplitudes


def measure_semantic_uncertainty(embedding: np.ndarray) -> Dict[str, Any]:
    """Derive von Neumann-style entropy proxy from encoded amplitudes."""
    encoded = encode_semantic_amplitudes(embedding)
    amps = np.array(encoded.get("amplitudes") or [1.0 + 0.0j], dtype=np.complex128)
    probs = np.abs(amps) ** 2
    probs = probs / (probs.sum() + 1e-12)
    entropy = float(-np.sum(probs * np.log(probs + 1e-12)))
    max_ent = float(np.log(len(probs))) if len(probs) > 1 else 1.0
    normalized = entropy / max_ent if max_ent > 0 else 0.0
    return {
        "entropy": round(entropy, 6),
        "normalized_uncertainty": round(normalized, 4),
        "probabilities": [round(float(p), 6) for p in probs],
        "backend": encoded.get("backend", "unknown"),
    }
