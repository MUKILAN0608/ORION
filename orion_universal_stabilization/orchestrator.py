"""Full universal core stabilization envelope."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from orion_universal_stabilization.config import StabilizationConfig
from orion_universal_stabilization.engines import (
    embedding_quarantine_firewall,
    hard_ontology_lock_engine,
    novelty_realism_governor,
    ontology_native_literature_engine,
    pre_synthesis_governance_engine,
    semantic_continuity_engine,
    two_stage_domain_router,
    validator_first_execution_engine,
)
from orion_universal_stabilization.priority import FINAL_PRIORITY_ORDER


class UniversalCoreStabilizationOrchestrator:
    """Validator-first scientific operating system — mission integrity first."""

    def __init__(self, cfg: Optional[StabilizationConfig] = None) -> None:
        self.cfg = cfg or StabilizationConfig.from_env()

    def stabilize_mission(
        self,
        *,
        topic: str,
        routed_agents: List[str],
        ontology_lock: Dict[str, Any],
    ) -> Dict[str, Any]:
        route = two_stage_domain_router(topic, routed_agents, ontology_lock, cfg=self.cfg)
        lock = hard_ontology_lock_engine(ontology_lock, topic=topic, cfg=self.cfg)
        ontology_lock = {
            **ontology_lock,
            "ontology_lock_confidence": lock.get("ontology_lock_confidence"),
            "ontology_drift_probability": lock.get("ontology_drift"),
            "universal_stabilization_locked": lock.get("passed", False),
        }
        return {
            "ontology_lock": ontology_lock,
            "routed_agents": route.get("stage2_routed_agents", routed_agents),
            "two_stage_router": route,
            "hard_ontology_lock": lock,
            "priority_order": FINAL_PRIORITY_ORDER,
            "system_description": (
                "ORION is a fully ontology-native, validator-first autonomous scientific "
                "orchestration platform with hard ontology locking, embedding-quarantined "
                "routing, benchmark-lineage enforcement, modality-native reasoning, "
                "contamination-resistant synthesis, and publication-grade governance."
            ),
        }

    def stabilize_memory(
        self,
        memory_context: str,
        ontology_lock: Dict[str, Any],
    ) -> Dict[str, Any]:
        return embedding_quarantine_firewall(memory_context, ontology_lock, cfg=self.cfg)

    def stabilize_literature(
        self,
        topic: str,
        refs: List[Dict[str, Any]],
        ontology_lock: Dict[str, Any],
    ) -> Dict[str, Any]:
        return ontology_native_literature_engine(topic, refs, ontology_lock, cfg=self.cfg)

    def stabilize_post_collapse(
        self,
        *,
        semantic_collapse: Dict[str, Any],
        ontology_lock: Dict[str, Any],
        memory_context: str = "",
        topic: str = "",
    ) -> Dict[str, Any]:
        continuity = semantic_continuity_engine(
            semantic_collapse,
            ontology_lock,
            memory_context=memory_context,
            cfg=self.cfg,
        )
        lock = hard_ontology_lock_engine(
            ontology_lock,
            topic=topic,
            cfg=self.cfg,
        )
        return {
            "semantic_collapse": {**semantic_collapse, **lock},
            "semantic_continuity": continuity,
            "hard_ontology_lock": lock,
        }

    def stabilize_pre_synthesis(
        self,
        *,
        text: str,
        topic: str,
        ontology_lock: Dict[str, Any],
        semantic_collapse: Dict[str, Any],
        ranked_refs: Optional[List[Dict[str, Any]]] = None,
        memory_context: str = "",
        rl_gate: Optional[Dict[str, Any]] = None,
        critical_failures: Optional[List[str]] = None,
        state: Any = None,
        stage: str = "plan",
    ) -> Dict[str, Any]:
        validator = validator_first_execution_engine(
            text=text,
            topic=topic,
            ontology_lock=ontology_lock,
            semantic_collapse=semantic_collapse,
            state=state,
            stage=stage,
            cfg=self.cfg,
        )
        pre = validator.get("pre_synthesis") or pre_synthesis_governance_engine(
            text=text,
            topic=topic,
            ontology_lock=ontology_lock,
            semantic_collapse=semantic_collapse,
            ranked_refs=ranked_refs,
            memory_context=memory_context,
            rl_gate=rl_gate,
            critical_failures=critical_failures,
            stage=stage,
            cfg=self.cfg,
        )
        return {
            "sanitized_text": validator.get("sanitized_text", pre.get("sanitized_text", text)),
            "allow_synthesis": validator.get("allow_synthesis", False),
            "validator_first": validator,
            "pre_synthesis": pre,
        }

    def govern_novelty(
        self,
        novelty_text: str,
        ontology_lock: Dict[str, Any],
        *,
        hgfc_result: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        return novelty_realism_governor(
            novelty_text, ontology_lock, hgfc_result=hgfc_result, cfg=self.cfg
        )

    def build_stabilization_grade(self, envelope: Dict[str, Any]) -> Dict[str, Any]:
        """Aggregate dimension scores from accumulated stabilization envelopes."""
        dims: Dict[str, float] = {}
        passed_all = True
        for key in (
            "hard_ontology_lock",
            "two_stage_router",
            "embedding_quarantine",
            "literature",
            "semantic_continuity",
            "validator_first",
            "novelty",
        ):
            block = envelope.get(key) or {}
            if not block:
                continue
            if "ontology_lock_confidence" in block:
                dims["ontology_lock"] = float(block["ontology_lock_confidence"])
            if "routing_purity" in block:
                dims["routing_purity"] = float(block["routing_purity"])
            if "embedding_contamination" in block:
                dims["embedding_quarantine"] = 1.0 - float(block["embedding_contamination"])
            if "literature_purity_score" in block:
                dims["literature_purity"] = float(block["literature_purity_score"])
            if "semantic_alignment" in block:
                dims["semantic_alignment"] = float(block["semantic_alignment"])
            if "novelty_realism" in block:
                dims["novelty_realism"] = float(block["novelty_realism"])
            if block.get("passed") is False:
                passed_all = False
        return {
            "status": "ok" if passed_all else "degraded",
            "dimensions": dims,
            "priority_order": FINAL_PRIORITY_ORDER,
            "engine": "universal_core_stabilization",
        }
