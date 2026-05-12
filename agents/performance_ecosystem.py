"""
Performance-oriented control-plane agents for ORION vNext.

These are thin specialist briefs (same pathway as other vNext agents: `run_specialist_brief`).
Enable with ORION_PERFORMANCE_TIER=true. Tune how many run with ORION_PERFORMANCE_AGENT_COUNT (default 4).
"""
from __future__ import annotations

import os

PERFORMANCE_SWARM_IDS: tuple[str, ...] = (
    "perf_load_balancer",
    "perf_health_monitor",
    "perf_context_priority",
    "perf_execution_optimizer",
    "perf_token_efficiency",
    "perf_branch_pruning",
    "perf_benchmarking",
)


def performance_swarm_enabled() -> bool:
    return os.getenv("ORION_PERFORMANCE_TIER", "").strip().lower() in {"1", "true", "yes", "on"}


def performance_swarm_ids() -> list[str]:
    try:
        n = int(os.getenv("ORION_PERFORMANCE_AGENT_COUNT", "4"))
    except ValueError:
        n = 4
    n = max(1, min(n, len(PERFORMANCE_SWARM_IDS)))
    return list(PERFORMANCE_SWARM_IDS[:n])
