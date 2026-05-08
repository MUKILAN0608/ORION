from __future__ import annotations

import hashlib
from typing import Dict, List


def _stable_vector(text: str, size: int = 8) -> List[float]:
    values = [0.0] * size
    tokens = (text or "").lower().split()
    for token in tokens:
        digest = hashlib.sha256(token.encode("utf-8")).hexdigest()
        idx = int(digest[:8], 16) % size
        sign = 1.0 if int(digest[8:10], 16) % 2 == 0 else -1.0
        values[idx] += sign
    norm = sum(v * v for v in values) ** 0.5
    if norm == 0:
        return values
    return [v / norm for v in values]


def _fallback_quantum_score(topic: str, context: str) -> float:
    tv = _stable_vector(topic, 8)
    cv = _stable_vector(context, 8)
    dot = sum(a * b for a, b in zip(tv, cv))
    return max(0.0, min(1.0, (dot + 1.0) / 2.0))


def analyze_quantum_semantics(topic: str, context: str) -> Dict[str, float]:
    try:
        import pennylane as qml  # type: ignore
        import numpy as np  # type: ignore

        n_qubits = 3
        dev = qml.device("default.qubit", wires=n_qubits)

        def _as_angles(text: str):
            vec = _stable_vector(text, 2**n_qubits)
            return [float(v) for v in vec[:n_qubits]]

        topic_angles = _as_angles(topic)
        context_angles = _as_angles(context)

        @qml.qnode(dev)
        def circuit():
            for i in range(n_qubits):
                qml.RY(topic_angles[i], wires=i)
            for i in range(n_qubits - 1):
                qml.CNOT(wires=[i, i + 1])
            for i in range(n_qubits):
                qml.RZ(context_angles[i], wires=i)
            return [qml.expval(qml.PauliZ(i)) for i in range(n_qubits)]

        expvals = circuit()
        coherence = float(np.mean([(v + 1.0) / 2.0 for v in expvals]))
        entanglement_proxy = float(np.std(expvals))
        semantic_alignment = max(0.0, min(1.0, coherence - 0.15 * entanglement_proxy))
        return {
            "semantic_alignment": round(semantic_alignment, 4),
            "coherence": round(coherence, 4),
            "entanglement_proxy": round(entanglement_proxy, 4),
        }
    except Exception:
        score = _fallback_quantum_score(topic, context)
        return {
            "semantic_alignment": round(score, 4),
            "coherence": round(score, 4),
            "entanglement_proxy": round(1.0 - score, 4),
        }
