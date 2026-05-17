"""Differentiable semantic projection layers."""

from __future__ import annotations

from typing import Optional

import numpy as np

from semantic_engine.config import QIPSRConfig, get_config


def project_semantic_embedding(
    embedding: np.ndarray,
    target_dim: Optional[int] = None,
    cfg: Optional[QIPSRConfig] = None,
) -> np.ndarray:
    cfg = cfg or get_config()
    dim = target_dim or cfg.embedding_dim
    vec = np.asarray(embedding, dtype=np.float32).ravel()
    try:
        import torch
        import torch.nn as nn

        device = torch.device("cuda" if cfg.use_gpu and torch.cuda.is_available() else "cpu")
        in_dim = max(1, vec.size)
        proj = nn.Linear(in_dim, dim, bias=False).to(device)
        x = torch.tensor(vec.reshape(1, -1), dtype=torch.float32, device=device)
        with torch.no_grad():
            out = proj(x).cpu().numpy().ravel()
        norm = float(np.linalg.norm(out))
        if norm > 0:
            out = out / norm
        return out.astype(np.float32)
    except Exception:
        # PCA-free resize: repeat/pad/truncate
        if vec.size >= dim:
            out = vec[:dim]
        else:
            reps = int(np.ceil(dim / max(1, vec.size)))
            out = np.tile(vec, reps)[:dim]
        norm = float(np.linalg.norm(out))
        return (out / norm if norm > 0 else out).astype(np.float32)
