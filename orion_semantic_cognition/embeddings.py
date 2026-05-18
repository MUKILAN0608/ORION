"""Semantic embeddings for HGFC novelty fingerprints — sentence-transformers with CPU fallback."""

from __future__ import annotations

import hashlib
import logging
import math
import re
import threading
from typing import List, Optional

logger = logging.getLogger("orion.hgfc.embeddings")

_MODEL = None
_MODEL_LOCK = threading.Lock()
_MODEL_NAME = "all-MiniLM-L6-v2"


def _tokens(text: str) -> List[str]:
    return [t.lower() for t in re.findall(r"[a-zA-Z]{3,}", text or "") if len(t) > 2]


def embed_deterministic(text: str, dim: int = 64) -> List[float]:
    """Fast CPU hash embedding — always available."""
    vec = [0.0] * dim
    for t in _tokens(text)[:240]:
        h = hashlib.sha256(t.encode()).hexdigest()
        i = int(h[:8], 16) % dim
        vec[i] += 1.0 if int(h[8:10], 16) % 2 == 0 else -1.0
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [round(v / norm, 6) for v in vec]


def _load_model():
    global _MODEL
    with _MODEL_LOCK:
        if _MODEL is not None:
            return _MODEL
        try:
            from sentence_transformers import SentenceTransformer

            _MODEL = SentenceTransformer(_MODEL_NAME)
            logger.info("HGFC embedding model loaded: %s", _MODEL_NAME)
        except Exception as exc:
            logger.warning("HGFC sentence-transformers unavailable: %s", exc)
            _MODEL = False
        return _MODEL


def embed_semantic(text: str, *, use_transformer: bool = True, dim: int = 384) -> List[float]:
    """
    Production embedding for novelty collision detection.
    Uses sentence-transformers when enabled; falls back to deterministic hash vectors.
    """
    if not (text or "").strip():
        return embed_deterministic("empty", dim=min(64, dim))
    if use_transformer:
        model = _load_model()
        if model and model is not False:
            try:
                vec = model.encode(text[:4000], normalize_embeddings=True)
                return [round(float(x), 6) for x in vec.tolist()]
            except Exception as exc:
                logger.debug("transformer encode failed: %s", exc)
    return embed_deterministic(text, dim=min(64, dim))


def cosine_similarity(a: List[float], b: List[float]) -> float:
    if not a or not b:
        return 0.0
    n = min(len(a), len(b))
    dot = sum(a[i] * b[i] for i in range(n))
    na = math.sqrt(sum(x * x for x in a[:n])) or 1e-9
    nb = math.sqrt(sum(x * x for x in b[:n])) or 1e-9
    return max(0.0, min(1.0, dot / (na * nb)))
