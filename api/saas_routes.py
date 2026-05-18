"""SaaS-grade ontology-native governance API."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from fastapi import APIRouter
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api/saas", tags=["saas-governance"])


class BenchmarkFirewallRequest(BaseModel):
    text: str = ""
    ontology_lock: Dict[str, Any] = Field(default_factory=dict)


class LiteratureHardenRequest(BaseModel):
    topic: str = Field(..., min_length=3)
    refs: List[Dict[str, Any]] = Field(default_factory=list)
    ontology_lock: Dict[str, Any] = Field(default_factory=dict)


@router.get("/health")
async def saas_health() -> Dict[str, Any]:
    from orion_saas_governance.config import saas_governance_enabled

    enabled = saas_governance_enabled()
    return {
        "status": "ok" if enabled else "disabled",
        "saas_governance_enabled": enabled,
        "architecture": (
            "ontology-native validator-first benchmark-consistent scientific intelligence"
        ),
    }


@router.get("/architecture")
async def saas_architecture() -> Dict[str, Any]:
    from orion_saas_governance.universal_core import UniversalCoreOrchestrator

    return {
        "modules": [
            "universal_ontology_governance_engine",
            "universal_benchmark_lineage_engine",
            "ontology_constrained_graph_governance",
            "ontology_pure_domain_router",
            "global_semantic_continuity_engine",
            "template_memory_firewall",
            "ontology_native_literature_engine",
            "graceful_governance_engine",
            "deployment_realism_envelope",
            "universal_novelty_governance_engine",
        ],
        "priority_order": UniversalCoreOrchestrator.PRIORITY_ORDER,
        "system_description": (
            "ORION is a fully ontology-native, validator-first autonomous scientific "
            "intelligence SaaS platform with contamination-free reasoning across all domains."
        ),
    }


@router.post("/benchmark/firewall")
async def run_benchmark_firewall(body: BenchmarkFirewallRequest) -> Dict[str, Any]:
    from orion_saas_governance.benchmark_firewall import benchmark_lineage_firewall

    return benchmark_lineage_firewall(body.text, body.ontology_lock)


@router.post("/literature/harden")
async def run_literature_harden(body: LiteratureHardenRequest) -> Dict[str, Any]:
    from orion_saas_governance.integration import saas_harden_literature

    return saas_harden_literature(body.topic, body.refs, body.ontology_lock)


@router.post("/grade/sample")
async def sample_grade(
    ontology_lock: Optional[Dict[str, Any]] = None,
    semantic_collapse: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Score a minimal state dict for integration testing."""
    from orion_saas_governance.core import SaaSGovernanceOrchestrator

    state = {
        "ontology_lock": ontology_lock or {"registry_key": "hydrology.forecasting"},
        "semantic_collapse": semantic_collapse
        or {
            "ontology_precision_score": 0.96,
            "ontology_drift_probability": 0.01,
        },
        "saas_routing": {"routing_purity_score": 0.97},
        "saas_continuity": {"semantic_alignment_score": 0.92},
        "saas_literature": {"literature_purity_score": 0.91, "passed": True},
    }
    report = SaaSGovernanceOrchestrator().build_grade_report(state)
    return report.to_dict()
