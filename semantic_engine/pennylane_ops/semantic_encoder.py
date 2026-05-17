"""PennyLane variational semantic encoding (probabilistic, not physical quantum cognition)."""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

import numpy as np

from semantic_engine.config import QIPSRConfig, get_config

logger = logging.getLogger("orion.qipsr.pennylane")


def encode_semantic_amplitudes(
    embedding: np.ndarray,
    cfg: Optional[QIPSRConfig] = None,
) -> Dict[str, Any]:
    """Map embedding to normalized amplitude vector via variational circuit or torch fallback."""
    cfg = cfg or get_config()
    vec = np.asarray(embedding, dtype=np.float32).ravel()
    if vec.size == 0:
        return {"amplitudes": [1.0 + 0.0j], "backend": "empty"}

    n = min(4, max(2, int(round(np.log2(max(2, vec.size))))) or 2)
    angles = _angles_from_embedding(vec, n)

    if cfg.use_pennylane:
        try:
            return _pennylane_encode(angles, n)
        except Exception as exc:
            logger.debug("PennyLane encode fallback: %s", exc)

    return _torch_encode(angles, cfg)


def _angles_from_embedding(vec: np.ndarray, n_qubits: int) -> List[float]:
    idx = np.linspace(0, len(vec) - 1, n_qubits, dtype=int)
    vals = vec[idx]
    return [float(np.arctan2(v, 1.0)) for v in vals]


def _pennylane_encode(angles: List[float], n_qubits: int) -> Dict[str, Any]:
    import pennylane as qml  # type: ignore

    dev = qml.device("default.qubit", wires=n_qubits)

    @qml.qnode(dev)
    def circuit(params):
        for i, a in enumerate(params):
            qml.RY(a, wires=i)
        for i in range(n_qubits - 1):
            qml.CNOT(wires=[i, i + 1])
        return qml.state()

    state = circuit(angles)
    amps = np.asarray(state).ravel()
    norm = float(np.linalg.norm(amps))
    if norm > 0:
        amps = amps / norm
    return {
        "amplitudes": [complex(a) for a in amps[: 2**n_qubits]],
        "backend": "pennylane",
        "n_qubits": n_qubits,
    }


def _torch_encode(angles: List[float], cfg: QIPSRConfig) -> Dict[str, Any]:
    import torch
    import torch.nn as nn

    device = torch.device("cuda" if cfg.use_gpu and torch.cuda.is_available() else "cpu")
    layer = nn.Sequential(
        nn.Linear(len(angles), 8),
        nn.Tanh(),
        nn.Linear(8, len(angles) * 2),
    ).to(device)
    x = torch.tensor(angles, dtype=torch.float32, device=device)
    with torch.no_grad():
        out = layer(x)
    re, im = out[: len(angles)], out[len(angles) :]
    amps = torch.complex(re, im)
    amps = amps / (torch.linalg.norm(amps) + 1e-8)
    return {
        "amplitudes": [complex(float(a.real), float(a.imag)) for a in amps.cpu()],
        "backend": "torch",
    }
