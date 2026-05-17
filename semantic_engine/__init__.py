"""
Quantum-Inspired Probabilistic Semantic Reasoning (QIPSR) for ORION.

Uses quantum-*inspired* probabilistic semantic modeling for uncertainty-aware
reasoning. Does NOT implement physical quantum cognition or true quantum computation.
"""

from semantic_engine.engine import ProbabilisticSemanticEngine
from semantic_engine.core.representation import SemanticHypothesis, SemanticState

__all__ = [
    "ProbabilisticSemanticEngine",
    "SemanticHypothesis",
    "SemanticState",
]
