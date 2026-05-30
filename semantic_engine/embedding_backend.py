"""
Embedding backends for QIPSR power mode.

Uses dense bi-encoder / contrastive sentence transformers (BGE, E5, MPNet) —
NOT masked-language-model (MLM) fill-mask inference.
"""

from __future__ import annotations

import logging
import os
from typing import List, Optional, Tuple

import numpy as np

logger = logging.getLogger("orion.qipsr.embedding_backend")

_model = None
_model_name = ""
_load_attempted = False
_load_error = ""

_reranker = None
_reranker_name = ""
_reranker_load_attempted = False
_reranker_error = ""

# Best-quality defaults: E5-large bi-encoder + BGE cross-encoder reranker
DEFAULT_POWER_EMBEDDING_MODEL = "intfloat/e5-large-v2"
DEFAULT_CROSS_ENCODER_MODEL = "BAAI/bge-reranker-large"


def should_use_power_embeddings(*, force_power: bool = False) -> bool:
    """True when BGE/E5 power encoder should run instead of MiniLM."""
    if force_power:
        return True
    if os.getenv("ORION_QIPSR_POWER_EMBEDDING_MODEL", "").strip():
        return True
    power_mode = os.getenv("ORION_QIPSR_POWER_MODE", "true").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }
    ultra_fast = os.getenv("ORION_QIPSR_ULTRA_FAST", "false").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }
    return power_mode and not ultra_fast


def resolve_embedding_model_name(*, power: bool = False) -> str:
    """Single source of truth for embedding model selection."""
    if power:
        return (
            os.getenv("ORION_QIPSR_POWER_EMBEDDING_MODEL", "").strip()
            or os.getenv("ORION_QIPSR_EMBEDDING_MODEL", "").strip()
            or os.getenv("ORION_EMBEDDING_MODEL", "").strip()
            or DEFAULT_POWER_EMBEDDING_MODEL
        )
    return (
        os.getenv("ORION_QIPSR_EMBEDDING_MODEL", "").strip()
        or os.getenv("ORION_EMBEDDING_MODEL", "").strip()
        or "sentence-transformers/all-MiniLM-L6-v2"
    )


def resolve_cross_encoder_model_name() -> str:
    return (
        os.getenv("ORION_QIPSR_CROSS_ENCODER_MODEL", "").strip()
        or DEFAULT_CROSS_ENCODER_MODEL
    )


def cross_encoder_rerank_enabled() -> bool:
    return os.getenv("ORION_QNLP_CROSS_ENCODER_RERANK", "true").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def _model_family(name: str) -> str:
    low = str(name or "").lower()
    if "e5" in low or "multilingual-e5" in low:
        return "e5"
    if "bge" in low:
        return "bge"
    if "gte" in low:
        return "gte"
    return "sentence_transformer"


def _prepare_texts(texts: List[str], *, family: str, mode: str) -> List[str]:
    clean = [str(t or " ").strip() or " " for t in texts]
    if family == "e5":
        prefix = "query: " if mode == "query" else "passage: "
        return [prefix + t for t in clean]
    if family == "bge":
        if mode == "query":
            return [f"Represent this sentence for searching relevant passages: {t}" for t in clean]
        return [f"Represent this passage for retrieval: {t}" for t in clean]
    return clean


def load_embedding_model(model_name: Optional[str] = None, *, power: bool = False):
    """Load SentenceTransformer once; returns model or None."""
    global _model, _model_name, _load_attempted, _load_error
    target = str(model_name or resolve_embedding_model_name(power=power)).strip()
    if _load_attempted and _model is not None and _model_name == target:
        return _model
    if _load_attempted and _model is None and _model_name == target:
        return None

    _load_attempted = True
    _model_name = target
    try:
        from sentence_transformers import SentenceTransformer  # type: ignore

        _model = SentenceTransformer(target)
        try:
            _model.max_seq_length = min(getattr(_model, "max_seq_length", 512), 512)
        except Exception:
            pass
        logger.info("Loaded power embedding model %s (family=%s)", target, _model_family(target))
        return _model
    except Exception as exc:
        _load_error = str(exc)
        _model = None
        logger.warning("Embedding model unavailable (%s): %s", target, exc)
        return None


def embedding_dimension(model_name: Optional[str] = None, *, power: bool = False) -> int:
    model = load_embedding_model(model_name, power=power)
    if model is not None:
        try:
            return int(model.get_sentence_embedding_dimension())
        except Exception:
            pass
    name = str(model_name or resolve_embedding_model_name(power=power)).lower()
    if "large" in name or "1024" in name or "e5-large" in name:
        return 1024
    if "bge" in name or "mpnet" in name or "e5-base" in name or "e5-large" in name:
        return 768 if "base" in name and "large" not in name else 1024
    return 384


def encode_texts(
    texts: List[str],
    *,
    model_name: Optional[str] = None,
    power: bool = False,
    mode: str = "passage",
    batch_size: int = 32,
) -> np.ndarray:
    """Encode texts with the configured bi-encoder (BGE/E5/MPNet)."""
    if not texts:
        dim = embedding_dimension(model_name, power=power)
        return np.zeros((0, dim), dtype=np.float32)

    name = str(model_name or resolve_embedding_model_name(power=power))
    family = _model_family(name)
    model = load_embedding_model(name, power=power)
    if model is None:
        from semantic_engine.embeddings import _fallback_embed

        dim = embedding_dimension(name, power=power)
        return np.stack([_fallback_embed(t, dim) for t in texts], axis=0)

    prepared = _prepare_texts(texts, family=family, mode=mode)
    bs = max(1, batch_size)
    chunks: List[np.ndarray] = []
    for start in range(0, len(prepared), bs):
        batch = prepared[start : start + bs]
        enc = model.encode(
            batch,
            convert_to_numpy=True,
            show_progress_bar=False,
            normalize_embeddings=True,
            batch_size=min(bs, len(batch)),
        )
        chunks.append(np.asarray(enc, dtype=np.float32))
    return np.vstack(chunks) if chunks else np.zeros((0, embedding_dimension(name, power=power)), dtype=np.float32)


def encode_query_passage_pair(query: str, passages: List[str], **kwargs) -> Tuple[np.ndarray, np.ndarray]:
    """Asymmetric encode for retrieval-style similarity (query vs candidate passages)."""
    q = encode_texts([query], mode="query", **kwargs)
    p = encode_texts(passages, mode="passage", **kwargs)
    return q[0], p


def load_cross_encoder(model_name: Optional[str] = None):
    """Load CrossEncoder for second-stage domain/literature reranking."""
    global _reranker, _reranker_name, _reranker_load_attempted, _reranker_error
    target = str(model_name or resolve_cross_encoder_model_name()).strip()
    if _reranker_load_attempted and _reranker is not None and _reranker_name == target:
        return _reranker
    if _reranker_load_attempted and _reranker is None and _reranker_name == target:
        return None

    _reranker_load_attempted = True
    _reranker_name = target
    try:
        from sentence_transformers import CrossEncoder  # type: ignore

        _reranker = CrossEncoder(target, max_length=512)
        logger.info("Loaded cross-encoder reranker %s", target)
        return _reranker
    except Exception as exc:
        _reranker_error = str(exc)
        _reranker = None
        logger.warning("Cross-encoder unavailable (%s): %s", target, exc)
        return None


def cross_encoder_rerank_scores(
    query: str,
    passages: List[str],
    *,
    model_name: Optional[str] = None,
    batch_size: int = 16,
) -> np.ndarray:
    """
    Second-stage cross-encoder scores (query, passage) pairs.
    Sharper than bi-encoder alone for domain disambiguation.
    """
    if not passages:
        return np.array([], dtype=np.float32)
    if not cross_encoder_rerank_enabled():
        return np.array([], dtype=np.float32)

    model = load_cross_encoder(model_name)
    if model is None:
        return np.array([], dtype=np.float32)

    pairs = [(str(query or " "), str(p or " ")) for p in passages]
    bs = max(1, batch_size)
    scores: List[float] = []
    for start in range(0, len(pairs), bs):
        batch = pairs[start : start + bs]
        raw = model.predict(batch, show_progress_bar=False)
        scores.extend(float(x) for x in np.asarray(raw).ravel())
    return np.asarray(scores, dtype=np.float32)


def two_stage_rerank_scores(
    query: str,
    passages: List[str],
    *,
    batch_size: int = 16,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Stage 1: E5/BGE bi-encoder cosine similarity.
    Stage 2: BGE cross-encoder rerank scores (empty if unavailable).
    """
    if not passages:
        return np.array([], dtype=np.float32), np.array([], dtype=np.float32)

    q_vec, p_mat = encode_query_passage_pair(
        query,
        passages,
        model_name=resolve_embedding_model_name(power=True),
        power=True,
        batch_size=batch_size,
    )
    q = np.asarray(q_vec, dtype=np.float32).ravel()
    p = np.asarray(p_mat, dtype=np.float32)
    qn = q / (float(np.linalg.norm(q)) + 1e-8)
    pn = p / (np.linalg.norm(p, axis=1, keepdims=True) + 1e-8)
    bi_scores = np.clip(pn @ qn, -1.0, 1.0).astype(np.float32)
    ce_scores = cross_encoder_rerank_scores(query, passages, batch_size=batch_size)
    return bi_scores, ce_scores
