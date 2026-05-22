"""
Universal core-correction engines — ontology-native, validator-first, contamination-free.

Canonical names for the global SaaS-grade architecture hardening prompt.
Mission integrity > ontology lineage > benchmark lineage > modality > continuity.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from orion_saas_governance.benchmark_firewall import benchmark_lineage_firewall
from orion_saas_governance.config import SaaSGovernanceConfig
from orion_saas_governance.deployment_realism import deployment_realism_envelope
from orion_saas_governance.domain_router import ontology_pure_router
from orion_saas_governance.graceful_governance import graceful_governance_engine
from orion_saas_governance.graph_governance import (
    ontology_constrained_graph_expansion,
    ontology_constrained_graph_governance,
)
from orion_saas_governance.literature_native import ontology_native_literature_engine
from orion_saas_governance.novelty_saas import saas_novelty_governance
from orion_saas_governance.ontology_native import ontology_native_reasoning_core
from orion_saas_governance.semantic_continuity import global_semantic_continuity_engine
from orion_saas_governance.template_firewall import template_memory_firewall

_FORBIDDEN_ONTOLOGY = frozenset({"general_ml", "generic_ai", "general_ai", ""})
_BLEND_PATTERN = re.compile(
    r"\b(general_ml|generic_ai|smart_grid|retrieval|forecasting|robotics)\b.*\b"
    r"(general_ml|generic_ai|smart_grid|retrieval|forecasting|robotics)\b",
    re.I,
)


def universal_ontology_governance_engine(
    ontology_lock: Dict[str, Any],
    *,
    topic: str = "",
    plan: str = "",
    collapsed_ontology: str = "",
    memory_context: str = "",
    qipsr_analysis: Optional[Dict[str, Any]] = None,
    cfg: Optional[SaaSGovernanceConfig] = None,
) -> Dict[str, Any]:
    """
    Preserve exact mission ontology — block generic collapse and multi-domain blending.
    """
    cfg = cfg or SaaSGovernanceConfig.from_env()
    core = ontology_native_reasoning_core(
        ontology_lock,
        topic=topic,
        plan=plan,
        collapsed_ontology=collapsed_ontology,
        qipsr_analysis=qipsr_analysis,
        cfg=cfg,
    )

    violations: List[str] = []
    reg = str(core.get("registry_key", ontology_lock.get("registry_key", "")))
    if reg in _FORBIDDEN_ONTOLOGY:
        violations.append("generic_ontology_collapse")

    collapse_blob = f"{collapsed_ontology} {memory_context} {plan}"[:8000]
    if _BLEND_PATTERN.search(collapse_blob):
        violations.append("multi_domain_ontology_blending")

    if memory_context:
        try:
            from precision_stabilization import semantic_coherence_enforcer

            drift = semantic_coherence_enforcer(
                topic,
                ontology_lock,
                {"collapsed_ontology": collapsed_ontology or ontology_lock.get("registry_key", "")},
                context_excerpt=memory_context[:4000],
            )
            if drift.get("ontology_switch_detected") or drift.get("retrieval_leak_detected"):
                violations.append("embedding_driven_ontology_switch")
                core["ontology_drift_probability"] = max(
                    float(core.get("ontology_drift_probability", 0)),
                    0.15,
                )
        except ImportError:
            pass

    precision = float(core.get("ontology_precision_score", core.get("ontology_precision", 0)))
    drift = float(core.get("ontology_drift_probability", 0.5))
    passed = (
        reg not in _FORBIDDEN_ONTOLOGY
        and not violations
        and precision >= cfg.ontology_precision_target * 0.9
        and drift <= cfg.ontology_drift_max * 1.5
    )

    return {
        **core,
        "violations": violations,
        "ontology_governance_passed": passed,
        "collapse_confidence": round(min(1.0, precision * (1.0 - drift)), 4),
        "mission_integrity_priority": True,
        "engine": "universal_ontology_governance_engine",
    }


def universal_benchmark_lineage_engine(
    text: str,
    ontology_lock: Dict[str, Any],
    *,
    ranked_refs: Optional[List[Dict[str, Any]]] = None,
    memory_context: str = "",
    cfg: Optional[SaaSGovernanceConfig] = None,
) -> Dict[str, Any]:
    """Benchmarks derive only from mission/modality/benchmark family — no cross-domain reuse."""
    cfg = cfg or SaaSGovernanceConfig.from_env()
    combined = f"{text}\n{memory_context}" if memory_context else text
    out = benchmark_lineage_firewall(combined, ontology_lock, ranked_refs=ranked_refs, cfg=cfg)
    contamination = float(out.get("benchmark_contamination_probability", 0))
    conf = float(out.get("benchmark_lineage_confidence", 0))
    passed = (
        contamination <= cfg.benchmark_contamination_max
        and conf >= 0.85
        and bool(out.get("passed", False))
    )
    return {
        **out,
        "benchmark_lineage_passed": passed,
        "engine": "universal_benchmark_lineage_engine",
    }


def universal_novelty_governance_engine(
    novelty_text: str,
    ontology_lock: Dict[str, Any],
    *,
    hgfc_result: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Saturation-aware, deployment-realistic, benchmark-grounded novelty."""
    return {
        **saas_novelty_governance(novelty_text, ontology_lock, hgfc_result=hgfc_result),
        "engine": "universal_novelty_governance_engine",
    }


class UniversalCoreOrchestrator:
    """
    Validator-first scientific operating system — full universal envelope.
    """

    PRIORITY_ORDER = [
        "mission_ontology",
        "ontology_lineage",
        "benchmark_lineage",
        "modality_lineage",
        "deployment_realism",
        "robustness_science",
        "literature_credibility",
        "semantic_continuity",
        "interdisciplinary_validation",
        "semantic_similarity",
    ]

    def __init__(self, cfg: Optional[SaaSGovernanceConfig] = None) -> None:
        self.cfg = cfg or SaaSGovernanceConfig.from_env()

    def harden_mission(
        self,
        *,
        topic: str,
        routed_agents: List[str],
        ontology_lock: Dict[str, Any],
    ) -> Dict[str, Any]:
        route = ontology_pure_router(topic, routed_agents, ontology_lock, cfg=self.cfg)
        try:
            from orion_universal_stabilization.engines import two_stage_domain_router

            route = two_stage_domain_router(topic, routed_agents, ontology_lock, cfg=None)
            routed_agents = route.get("stage2_routed_agents", routed_agents)
        except ImportError:
            pass
        ont = universal_ontology_governance_engine(
            ontology_lock, topic=topic, cfg=self.cfg
        )
        ontology_lock = {**ontology_lock, **ont}
        return {
            "routing": route,
            "ontology_native": ont,
            "ontology_lock": ontology_lock,
            "priority_order": self.PRIORITY_ORDER,
        }

    def harden_literature(
        self,
        *,
        topic: str,
        refs: List[Dict[str, Any]],
        ontology_lock: Dict[str, Any],
    ) -> Dict[str, Any]:
        out = ontology_native_literature_engine(topic, refs, ontology_lock, cfg=self.cfg)
        out["engine"] = "ontology_native_literature_engine"
        return out

    def govern_graph_expansion(
        self,
        graph: Any,
        seed_ids: List[str],
        ontology_lock: Dict[str, Any],
        *,
        max_hops: int = 2,
        limit: int = 40,
    ) -> Dict[str, Any]:
        expansion = ontology_constrained_graph_expansion(
            graph, seed_ids, ontology_lock, max_hops=max_hops, limit=limit, cfg=self.cfg
        )
        governed = ontology_constrained_graph_governance(expansion, ontology_lock)
        return governed

    def post_semantic_collapse(
        self,
        *,
        semantic_collapse: Dict[str, Any],
        ontology_lock: Dict[str, Any],
        ranked_refs: List[Dict[str, Any]],
        memory_context: str = "",
        topic: str = "",
    ) -> Dict[str, Any]:
        ont = universal_ontology_governance_engine(
            ontology_lock,
            topic=topic,
            collapsed_ontology=str(semantic_collapse.get("collapsed_ontology", "")),
            memory_context=memory_context,
            qipsr_analysis=semantic_collapse,
            cfg=self.cfg,
        )
        semantic_collapse = {**semantic_collapse, **ont}
        continuity = global_semantic_continuity_engine(
            semantic_collapse,
            ontology_lock=ontology_lock,
            memory_context=memory_context,
            cfg=self.cfg,
        )
        lineage = universal_benchmark_lineage_engine(
            "",
            ontology_lock,
            ranked_refs=ranked_refs,
            memory_context=memory_context,
            cfg=self.cfg,
        )
        return {
            "semantic_collapse": semantic_collapse,
            "continuity": continuity,
            "benchmark_lineage": lineage,
        }

    def pre_synthesis_gate(
        self,
        *,
        text: str,
        ontology_lock: Dict[str, Any],
        semantic_collapse: Dict[str, Any],
        stage: str = "plan",
        critical_failures: Optional[List[str]] = None,
        advisory_failures: Optional[List[str]] = None,
        memory_context: str = "",
    ) -> Dict[str, Any]:
        bench = universal_benchmark_lineage_engine(
            text, ontology_lock, memory_context=memory_context, cfg=self.cfg
        )
        sanitized = bench.get("sanitized_text", text)
        tmpl = template_memory_firewall(sanitized, ontology_lock, stage=stage, cfg=self.cfg)
        sanitized = tmpl.get("sanitized_text", sanitized) if isinstance(tmpl, dict) else sanitized
        deploy = deployment_realism_envelope(sanitized, ontology_lock, stage=stage, cfg=self.cfg)
        graceful = graceful_governance_engine(
            critical_failures=critical_failures or [],
            advisory_failures=advisory_failures,
            semantic_collapse=semantic_collapse,
            cfg=self.cfg,
        )
        if deploy.get("synthesis_appendix"):
            sanitized = sanitized + deploy["synthesis_appendix"]
        return {
            "sanitized_text": sanitized,
            "benchmark_firewall": bench,
            "template_firewall": tmpl,
            "deployment_realism": deploy,
            "graceful": graceful,
            "allow_synthesis": graceful.get("allow_synthesis", True),
            "universal_priority_order": self.PRIORITY_ORDER,
        }

    def build_universal_grade_report(self, state: Dict[str, Any]) -> Dict[str, Any]:
        from orion_saas_governance.scores import SaaSGradeReport

        report = SaaSGradeReport()
        sc = state.get("semantic_collapse") or {}
        ol = state.get("ontology_lock") or {}

        precision = float(sc.get("ontology_precision_score", sc.get("ontology_precision", 0)))
        drift = float(sc.get("ontology_drift_probability", 1))
        report.record(
            "ontology_precision",
            precision,
            self.cfg.ontology_precision_target,
            precision >= self.cfg.ontology_precision_target * 0.9 and drift <= self.cfg.ontology_drift_max,
            detail=f"drift={drift:.3f}",
        )

        bl = state.get("saas_benchmark_lineage") or sc.get("benchmark_lineage") or {}
        bconf = float(bl.get("benchmark_lineage_confidence", 0))
        bcont = float(bl.get("benchmark_contamination_probability", 1))
        report.record(
            "benchmark_lineage",
            bconf,
            0.95,
            bconf >= 0.85 and bcont <= self.cfg.benchmark_contamination_max,
        )

        route = state.get("saas_routing") or {}
        rp = float(route.get("routing_purity_score", 0))
        cross = float(route.get("cross_domain_activation_probability", 0.5))
        report.record(
            "routing_purity",
            rp,
            self.cfg.routing_purity_target,
            rp >= self.cfg.routing_purity_target * 0.9 and cross <= 0.02,
        )

        cont = state.get("saas_continuity") or {}
        align = float(cont.get("semantic_alignment_score", cont.get("semantic_alignment", 0)))
        coh = float(cont.get("context_coherence_score", cont.get("coherence", 0)))
        unc = float(cont.get("uncertainty", 0.5))
        report.record(
            "semantic_continuity",
            (align + coh) / 2,
            self.cfg.semantic_alignment_target,
            align >= self.cfg.semantic_alignment_target * 0.85
            and coh >= self.cfg.coherence_target * 0.85
            and unc <= self.cfg.uncertainty_max * 1.5,
        )

        lit = state.get("saas_literature") or {}
        report.record(
            "literature_purity",
            float(lit.get("literature_purity_score", 0)),
            self.cfg.literature_purity_target,
            bool(lit.get("passed", False)),
        )

        plan_gate = state.get("saas_plan_gate") or state.get("saas_report_gate") or {}
        tmpl_p = float((plan_gate.get("template_firewall") or {}).get("template_contamination_probability", 0))
        report.record(
            "template_contamination",
            1.0 - tmpl_p,
            1.0 - self.cfg.template_contamination_max,
            tmpl_p <= self.cfg.template_contamination_max,
        )

        deploy = (plan_gate.get("deployment_realism") or {})
        report.record(
            "deployment_realism",
            float(deploy.get("deployment_realism_score", 0)),
            0.5,
            bool(deploy.get("passed", True)),
        )

        graceful = plan_gate.get("graceful") or {}
        surv = float(graceful.get("synthesis_survivability", 0.9))
        report.record(
            "governance_survivability",
            surv,
            self.cfg.synthesis_survivability_target,
            surv >= self.cfg.synthesis_survivability_target * 0.85,
        )

        if report.weak_tiers:
            report.status = "degraded"
            report.recommendations.append(
                "Universal core: strengthen weak dimensions before publication synthesis."
            )
        if drift > self.cfg.ontology_drift_max:
            report.status = "degraded"
            report.recommendations.append("Ontology drift elevated — re-lock mission ontology.")

        d = report.to_dict()
        d["system_description"] = (
            "ORION is a fully ontology-native, validator-first autonomous scientific "
            "intelligence SaaS platform with contamination-free reasoning, "
            "ontology-constrained graph governance, benchmark-lineage enforcement, "
            "semantic continuity stabilization, graceful governance, deployment-realistic "
            "planning, and publication-grade scientific orchestration across all domains."
        )
        d["priority_order"] = self.PRIORITY_ORDER
        return d
