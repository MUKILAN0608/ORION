"""
ORION Final Universal Core-Stabilization — ontology-native, validator-first orchestration.

Mission integrity overrides all other objectives.
"""

from orion_universal_stabilization.config import (
    StabilizationConfig,
    stabilization_enabled,
)
from orion_universal_stabilization.integration import (
    stabilize_after_ontology_lock,
    stabilize_literature,
    stabilize_memory,
    stabilize_post_collapse,
    stabilize_pre_synthesis,
)
from orion_universal_stabilization.orchestrator import UniversalCoreStabilizationOrchestrator
from orion_universal_stabilization.priority import FINAL_PRIORITY_ORDER

__all__ = [
    "StabilizationConfig",
    "stabilization_enabled",
    "UniversalCoreStabilizationOrchestrator",
    "FINAL_PRIORITY_ORDER",
    "stabilize_after_ontology_lock",
    "stabilize_memory",
    "stabilize_literature",
    "stabilize_post_collapse",
    "stabilize_pre_synthesis",
]
