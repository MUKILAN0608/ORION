"""Probabilistic semantic representation: |ψ⟩ = Σ αᵢ |sᵢ⟩ (amplitude-weighted hypotheses)."""

from __future__ import annotations

import math
import uuid
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

import numpy as np

from semantic_engine.config import QIPSRConfig, get_config


@dataclass
class SemanticHypothesis:
    """Single weighted semantic interpretation."""

    id: str
    text: str
    amplitude: complex
    embedding: Optional[List[float]] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    @property
    def probability(self) -> float:
        return float(abs(self.amplitude) ** 2)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "text": self.text,
            "amplitude_real": float(self.amplitude.real),
            "amplitude_imag": float(self.amplitude.imag),
            "probability": round(self.probability, 6),
            "embedding": self.embedding,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SemanticHypothesis":
        amp = complex(
            float(data.get("amplitude_real", 0.0)),
            float(data.get("amplitude_imag", 0.0)),
        )
        return cls(
            id=str(data.get("id", uuid.uuid4().hex[:12])),
            text=str(data.get("text", "")),
            amplitude=amp,
            embedding=data.get("embedding"),
            metadata=dict(data.get("metadata") or {}),
        )


@dataclass
class SemanticState:
    """Superposition of semantic hypotheses with trace history."""

    query: str
    hypotheses: List[SemanticHypothesis] = field(default_factory=list)
    trace: List[Dict[str, Any]] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def normalize(self) -> None:
        total = sum(h.probability for h in self.hypotheses)
        if total <= 0:
            n = max(1, len(self.hypotheses))
            phase = 1.0 / math.sqrt(n)
            for h in self.hypotheses:
                h.amplitude = complex(phase, 0.0)
            return
        scale = 1.0 / math.sqrt(total)
        for h in self.hypotheses:
            mag = abs(h.amplitude)
            if mag == 0:
                h.amplitude = complex(scale, 0.0)
            else:
                h.amplitude = h.amplitude / mag * scale

    def uncertainty(self) -> float:
        probs = np.array([h.probability for h in self.hypotheses], dtype=np.float64)
        probs = probs[probs > 0]
        if len(probs) <= 1:
            return 0.0
        entropy = -float(np.sum(probs * np.log(probs + 1e-12)))
        max_ent = math.log(len(probs))
        return round(entropy / max_ent if max_ent > 0 else 0.0, 4)

    def confidence(self) -> float:
        if not self.hypotheses:
            return 0.0
        return round(max(h.probability for h in self.hypotheses), 4)

    def top_hypothesis(self) -> Optional[SemanticHypothesis]:
        if not self.hypotheses:
            return None
        return max(self.hypotheses, key=lambda h: h.probability)

    def add_trace(self, event: str, payload: Dict[str, Any]) -> None:
        self.trace.append({"event": event, **payload})

    def to_dict(self) -> Dict[str, Any]:
        return {
            "query": self.query,
            "hypotheses": [h.to_dict() for h in self.hypotheses],
            "uncertainty": self.uncertainty(),
            "confidence": self.confidence(),
            "trace": self.trace,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SemanticState":
        hyps = [SemanticHypothesis.from_dict(h) for h in (data.get("hypotheses") or [])]
        state = cls(
            query=str(data.get("query", "")),
            hypotheses=hyps,
            trace=list(data.get("trace") or []),
            metadata=dict(data.get("metadata") or {}),
        )
        return state


def initialize_state(
    query: str,
    candidate_texts: List[str],
    embeddings: Optional[np.ndarray] = None,
    cfg: Optional[QIPSRConfig] = None,
) -> SemanticState:
    """Build normalized semantic superposition from candidate interpretations."""
    cfg = cfg or get_config()
    texts = candidate_texts[: cfg.max_hypotheses] or [query]
    n = len(texts)
    amp = complex(1.0 / math.sqrt(n), 0.0)
    hyps: List[SemanticHypothesis] = []
    for i, text in enumerate(texts):
        emb = None
        if embeddings is not None and i < len(embeddings):
            emb = embeddings[i].astype(float).tolist()
        hyps.append(
            SemanticHypothesis(
                id=f"h{i}-{uuid.uuid4().hex[:8]}",
                text=text,
                amplitude=amp,
                embedding=emb,
            )
        )
    state = SemanticState(query=query, hypotheses=hyps)
    state.normalize()
    state.add_trace("initialize", {"n_hypotheses": len(hyps)})
    return state
