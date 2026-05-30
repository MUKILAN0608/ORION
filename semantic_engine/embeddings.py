"""Embedding backend: sentence-transformers with cache + batched encode."""

from __future__ import annotations

import hashlib
import logging
from typing import Dict, List, Optional, Tuple

import numpy as np

from semantic_engine.config import QIPSRConfig, get_config
from semantic_engine.cache import get_cached_embedding, set_cached_embedding, text_key

logger = logging.getLogger("orion.qipsr.embeddings")

_model = None
_model_error = ""
_load_attempted = False
_last_resolved_dim: Optional[int] = None


def _fallback_embed(text: str, dim: int) -> np.ndarray:
    vec = np.zeros(dim, dtype=np.float32)
    tokens = (text or "").lower().split()
    for tok in tokens:
        h = hashlib.sha256(tok.encode("utf-8")).digest()
        idx = int.from_bytes(h[:4], "big") % dim
        sign = 1.0 if h[4] % 2 == 0 else -1.0
        vec[idx] += sign
    norm = float(np.linalg.norm(vec))
    if norm > 0:
        vec /= norm
    return vec


def _load_model(cfg: QIPSRConfig) -> None:
    global _model, _model_error, _load_attempted
    if _load_attempted:
        return
    _load_attempted = True
    try:
        from semantic_engine.embedding_backend import (
            load_embedding_model,
            resolve_embedding_model_name,
            should_use_power_embeddings,
        )

        use_power = should_use_power_embeddings()
        model_name = resolve_embedding_model_name(power=use_power)
        _model = load_embedding_model(model_name, power=use_power)
        if _model is not None:
            logger.info("Loaded embedding model %s (power=%s)", model_name, use_power)
            return
        _model_error = "embedding backend returned no model"
    except Exception as exc:
        _model_error = str(exc)
        logger.warning("embedding backend unavailable: %s", exc)


def _normalize_rows(vecs: np.ndarray) -> np.ndarray:
    vecs = np.atleast_2d(np.asarray(vecs, dtype=np.float32))
    norms = np.linalg.norm(vecs, axis=1, keepdims=True) + 1e-8
    return (vecs / norms).astype(np.float32)


def resolve_embedding_dim(cfg: Optional[QIPSRConfig] = None) -> int:
    """Model-native dimension (avoids cfg.embedding_dim vs model mismatch)."""
    cfg = cfg or get_config()
    if cfg.ultra_fast and cfg.hash_embeddings_only and not cfg.power_mode:
        return cfg.embedding_dim
    try:
        from semantic_engine.embedding_backend import (
            embedding_dimension,
            resolve_embedding_model_name,
            should_use_power_embeddings,
        )

        use_power = should_use_power_embeddings()
        return embedding_dimension(resolve_embedding_model_name(power=use_power), power=use_power)
    except Exception:
        pass
    _load_model(cfg)
    if _model is not None:
        try:
            return int(_model.get_sentence_embedding_dimension())
        except Exception:
            pass
    return cfg.embedding_dim


def _validate_embedding_matrix(vecs: np.ndarray, cfg: QIPSRConfig) -> np.ndarray:
    """Ensure (n, d) with consistent d; drop/repair malformed rows."""
    from semantic_engine.cache import clear_embedding_cache

    m = np.atleast_2d(np.asarray(vecs, dtype=np.float32))
    if m.size == 0:
        return np.zeros((0, resolve_embedding_dim(cfg)), dtype=np.float32)
    expected = resolve_embedding_dim(cfg)
    if m.shape[1] == expected:
        return _normalize_rows(m)
    # Common bug: flattened (k*d,) passed as single row — cannot fix here
    if m.shape[0] == 1 and m.shape[1] % expected == 0 and m.shape[1] != expected:
        clear_embedding_cache()
        raise ValueError(
            f"embedding matrix looks flattened ({m.shape[1]}); expected width {expected}"
        )
    fixed: List[np.ndarray] = []
    for row in m:
        rv = np.asarray(row, dtype=np.float32).ravel()
        if rv.shape[0] == expected:
            fixed.append(rv)
        elif rv.shape[0] > expected:
            fixed.append(rv[:expected])
        else:
            pad = np.zeros(expected, dtype=np.float32)
            pad[: rv.shape[0]] = rv
            fixed.append(pad)
    return _normalize_rows(np.stack(fixed, axis=0))


def embed_texts_batched(texts: List[str], cfg: Optional[QIPSRConfig] = None) -> np.ndarray:
    """Single batch encode with per-text LRU cache (preserves order)."""
    cfg = cfg or get_config()
    clean = [t.strip() or " " for t in texts]
    if not clean:
        return np.zeros((0, resolve_embedding_dim(cfg)), dtype=np.float32)

    keys = [text_key(t) for t in clean]
    out: List[Optional[np.ndarray]] = [None] * len(clean)
    miss_idx: List[int] = []
    miss_texts: List[str] = []

    expected_dim = resolve_embedding_dim(cfg)
    if cfg.enable_embedding_cache:
        for i, key in enumerate(keys):
            hit = get_cached_embedding(key)
            if hit is not None:
                hit = np.asarray(hit, dtype=np.float32).ravel()
                if hit.shape[0] == expected_dim:
                    out[i] = hit
                    continue
            miss_idx.append(i)
            miss_texts.append(clean[i])
    else:
        miss_idx = list(range(len(clean)))
        miss_texts = clean

    if miss_texts:
        from semantic_engine.embedding_backend import should_use_power_embeddings

        if (cfg.ultra_fast or cfg.hash_embeddings_only) and not should_use_power_embeddings():
            dim = resolve_embedding_dim(cfg)
            fresh = np.stack([_fallback_embed(t, dim) for t in miss_texts], axis=0)
        else:
            try:
                from semantic_engine.embedding_backend import (
                    encode_texts,
                    resolve_embedding_model_name,
                    should_use_power_embeddings,
                )

                use_power = should_use_power_embeddings()
                mode = "query" if len(miss_texts) == 1 and len(clean) == 1 else "passage"
                fresh = encode_texts(
                    miss_texts,
                    model_name=resolve_embedding_model_name(power=use_power),
                    power=use_power,
                    mode=mode,
                    batch_size=max(1, cfg.embed_batch_size),
                )
            except Exception:
                _load_model(cfg)
                if _model is not None:
                    bs = max(1, cfg.embed_batch_size)
                    chunks: List[np.ndarray] = []
                    for start in range(0, len(miss_texts), bs):
                        batch = miss_texts[start : start + bs]
                        enc = _model.encode(
                            batch,
                            convert_to_numpy=True,
                            show_progress_bar=False,
                            normalize_embeddings=True,
                            batch_size=min(bs, len(batch)),
                        )
                        chunks.append(np.asarray(enc, dtype=np.float32))
                    dim = resolve_embedding_dim(cfg)
                    fresh = np.vstack(chunks) if chunks else np.zeros((0, dim), dtype=np.float32)
                else:
                    dim = resolve_embedding_dim(cfg)
                    fresh = np.stack([_fallback_embed(t, dim) for t in miss_texts], axis=0)

        fresh = _validate_embedding_matrix(fresh, cfg)
        for j, i in enumerate(miss_idx):
            out[i] = fresh[j]
            if cfg.enable_embedding_cache:
                set_cached_embedding(keys[i], fresh[j])

    dim = resolve_embedding_dim(cfg)
    stacked = np.stack([o if o is not None else np.zeros(dim, dtype=np.float32) for o in out], axis=0)
    return _validate_embedding_matrix(stacked, cfg)


def embed_texts(texts: List[str], cfg: Optional[QIPSRConfig] = None) -> np.ndarray:
    return embed_texts_batched(texts, cfg)


def preload_embedding_model(cfg: Optional[QIPSRConfig] = None) -> bool:
    """Warm sentence-transformers once per process (avoids multi-second cold start)."""
    global _last_resolved_dim
    cfg = cfg or get_config()
    if cfg.ultra_fast and cfg.hash_embeddings_only and not cfg.power_mode:
        return False
    _load_model(cfg)
    dim = resolve_embedding_dim(cfg)
    if _last_resolved_dim is not None and _last_resolved_dim != dim:
        try:
            from semantic_engine.cache import clear_embedding_cache

            clear_embedding_cache()
        except Exception:
            pass
    _last_resolved_dim = dim
    return _model is not None


def query_passage_similarity(
    query: str,
    passages: List[str],
    cfg: Optional[QIPSRConfig] = None,
) -> np.ndarray:
    """Asymmetric bi-encoder similarity (BGE/E5 query vs passage), not MLM."""
    cfg = cfg or get_config()
    if not passages:
        return np.array([], dtype=np.float32)
    try:
        from semantic_engine.embedding_backend import (
            encode_query_passage_pair,
            resolve_embedding_model_name,
            should_use_power_embeddings,
        )

        use_power = should_use_power_embeddings(force_power=True)
        q_vec, p_mat = encode_query_passage_pair(
            query,
            passages,
            model_name=resolve_embedding_model_name(power=use_power),
            power=use_power,
            batch_size=max(1, cfg.embed_batch_size),
        )
        return batch_cosine_similarity(p_mat, q_vec)
    except Exception:
        vecs = embed_texts_batched([query] + passages, cfg)
        return batch_cosine_similarity(vecs[1:], vecs[0])


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    a = np.asarray(a, dtype=np.float32).ravel()
    b = np.asarray(b, dtype=np.float32).ravel()
    return float(np.clip(np.dot(a, b), -1.0, 1.0))


def similarity_matrix(rows: np.ndarray, cols: np.ndarray) -> np.ndarray:
    """
    Pairwise cosine similarity: rows (n, d) vs cols (m, d) → (n, m).
    Safe for k-means centroids — never flattens multi-row queries.
    """
    a = _normalize_rows(rows)
    b = _normalize_rows(cols)
    if a.shape[1] != b.shape[1]:
        raise ValueError(
            f"embedding dim mismatch: rows d={a.shape[1]} cols d={b.shape[1]}"
        )
    if a.size == 0 or b.size == 0:
        return np.zeros((a.shape[0], b.shape[0]), dtype=np.float32)
    return np.clip(a @ b.T, -1.0, 1.0).astype(np.float32)


def batch_cosine_similarity(matrix: np.ndarray, query: np.ndarray) -> np.ndarray:
    """
    Cosine similarity via dot product on L2-normalized vectors.

    - matrix: (n, d)
    - query: (d,) → returns (n,)
    - query: (m, d) → returns (n, m)
    - query: (m*d,) when m*d divisible by d → auto-reshaped to (m, d) (legacy fix)
    """
    m = _normalize_rows(matrix)
    if m.size == 0:
        return np.array([], dtype=np.float32)
    q = np.asarray(query, dtype=np.float32)
    d = m.shape[1]

    if q.ndim == 1:
        qv = q.ravel()
        if qv.size != d and d > 0 and qv.size % d == 0:
            q = qv.reshape(-1, d)
        elif qv.size == d:
            return np.clip(m @ qv, -1.0, 1.0).astype(np.float32)
        else:
            raise ValueError(
                f"embedding dim mismatch: matrix d={d} query d={qv.size}"
            )

    if q.ndim == 2:
        if q.shape[1] != d:
            raise ValueError(
                f"embedding dim mismatch: matrix d={d} query d={q.shape[1]}"
            )
        return similarity_matrix(m, q)

    raise ValueError(f"query must be 1d or 2d, got shape {q.shape}")
