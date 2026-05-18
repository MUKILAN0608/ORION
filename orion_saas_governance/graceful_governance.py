"""Graceful governance — isolate invalid branches, preserve partial-valid synthesis."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from orion_saas_governance.config import SaaSGovernanceConfig


def graceful_governance_engine(
    *,
    critical_failures: List[str],
    advisory_failures: Optional[List[str]] = None,
    semantic_collapse: Optional[Dict[str, Any]] = None,
    cfg: Optional[SaaSGovernanceConfig] = None,
) -> Dict[str, Any]:
    cfg = cfg or SaaSGovernanceConfig.from_env()
    advisory = advisory_failures or []
    try:
        from zero_flaw_governance import graceful_governance_degradation_engine

        deg = graceful_governance_degradation_engine(
            critical_failures,
            advisory_failures=advisory,
            semantic_collapse=semantic_collapse,
        )
    except ImportError:
        survivability = 0.5 if critical_failures else 0.9
        deg = {
            "degraded_mode": bool(critical_failures),
            "synthesis_survivability": survivability,
            "hard_critical_failures": critical_failures,
            "soft_failures": advisory,
            "allow_synthesis": not critical_failures,
        }

    surv = float(deg.get("synthesis_survivability", 0.5))
    allow = bool(deg.get("allow_synthesis", surv >= cfg.synthesis_survivability_target))
    halt = not allow and surv < cfg.synthesis_survivability_target

    return {
        **deg,
        "allow_synthesis": allow,
        "global_halt": halt and surv < 0.3,
        "graceful_degradation": bool(deg.get("degraded_mode")),
        "engine": "graceful_governance_engine",
    }
