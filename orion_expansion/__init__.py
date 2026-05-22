"""ORION Advanced Autonomous Scientific Intelligence Expansion Layer."""

from orion_expansion.config import expansion_enabled
from orion_expansion.engine import OrionExpansionEngine
from orion_expansion.integration import get_expansion_engine

__all__ = ["OrionExpansionEngine", "get_expansion_engine", "expansion_enabled"]
