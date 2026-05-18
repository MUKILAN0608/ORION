"""Ontology-pure domain router — lineage-based activation, not embedding proximity."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from orion_saas_governance.config import SaaSGovernanceConfig


def ontology_pure_router(
    topic: str,
    routed_agents: List[str],
    ontology_lock: Dict[str, Any],
    *,
    cfg: Optional[SaaSGovernanceConfig] = None,
) -> Dict[str, Any]:
    """Alias + SaaS envelope over ontology_pure_domain_router."""
    cfg = cfg or SaaSGovernanceConfig.from_env()
    try:
        from zero_flaw_governance import ontology_pure_domain_router

        result = ontology_pure_domain_router(topic, routed_agents, ontology_lock)
    except ImportError:
        result = {"routed_agents": routed_agents, "routing_purity_score": 0.5}

    purity = float(result.get("routing_purity_score", 0))
    cross = float(result.get("cross_domain_activation_probability", 0.5))
    passed = purity >= cfg.routing_purity_target * 0.9 and cross <= 0.02
    return {
        **result,
        "routing_passed": passed,
        "engine": "ontology_pure_router",
    }
