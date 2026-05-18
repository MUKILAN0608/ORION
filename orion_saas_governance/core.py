"""SaaS governance orchestrator — delegates to universal core envelope."""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from orion_saas_governance.config import SaaSGovernanceConfig
from orion_saas_governance.scores import SaaSGradeReport
from orion_saas_governance.universal_core import UniversalCoreOrchestrator

logger = logging.getLogger("orion.saas.governance")


class SaaSGovernanceOrchestrator(UniversalCoreOrchestrator):
    """Validator-first scientific operating system envelope (universal core)."""

    def build_grade_report(self, state: Dict[str, Any]) -> SaaSGradeReport:
        report = SaaSGradeReport()
        sc = state.get("semantic_collapse") or {}
        ol = state.get("ontology_lock") or {}

        report.record(
            "ontology_precision",
            float(sc.get("ontology_precision_score", sc.get("ontology_precision", 0))),
            self.cfg.ontology_precision_target,
            float(sc.get("ontology_precision_score", 0)) >= self.cfg.ontology_precision_target * 0.9,
        )
        report.record(
            "benchmark_lineage",
            float((sc.get("benchmark_lineage") or {}).get("benchmark_lineage_confidence", 0.5)),
            0.95,
            float((sc.get("benchmark_lineage") or {}).get("benchmark_lineage_confidence", 0)) >= 0.85,
        )
        route = state.get("saas_routing") or {}
        report.record(
            "routing_purity",
            float(route.get("routing_purity_score", 0.5)),
            self.cfg.routing_purity_target,
            float(route.get("routing_purity_score", 0)) >= self.cfg.routing_purity_target * 0.9,
        )
        cont = state.get("saas_continuity") or {}
        report.record(
            "semantic_alignment",
            float(cont.get("semantic_alignment_score", cont.get("semantic_alignment", 0.5))),
            self.cfg.semantic_alignment_target,
            float(cont.get("semantic_alignment_score", 0)) >= self.cfg.semantic_alignment_target * 0.85,
        )
        lit = state.get("saas_literature") or {}
        report.record(
            "literature_purity",
            float(lit.get("literature_purity_score", 0.5)),
            self.cfg.literature_purity_target,
            bool(lit.get("passed", False)),
        )
        if report.weak_tiers:
            report.status = "degraded"
            report.recommendations.append(
                f"Weak dimensions: {', '.join(report.weak_tiers)} — tighten ontology or literature."
            )
        if sc.get("ontology_drift_probability", 1) > self.cfg.ontology_drift_max:
            report.status = "degraded"
            report.recommendations.append("Ontology drift elevated — re-lock mission ontology.")
        return report

    def build_grade_report_dict(self, state: Dict[str, Any]) -> Dict[str, Any]:
        return self.build_universal_grade_report(state)
