"""
ORION X — Validator-first execution bridge.
Wires absolute master orchestration into runtime audits, cluster governance,
benchmark firewall, and halt defaults (validator overrides generation).
"""

from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional

from config.orion_x_master_orchestration import (
    is_forbidden_cluster_label,
    orion_x_deployable_master_enabled,
    run_orion_x_master_audit,
)


def validator_first_enabled() -> bool:
    return orion_x_deployable_master_enabled()


def literature_drop_benchmark_leaks_enabled() -> bool:
    """Drop cross-domain benchmark leaks when deployable master is on (override via env)."""
    explicit = os.getenv("ORION_LIT_DROP_BENCHMARK_LEAK", "").strip().lower()
    if explicit in {"1", "true", "yes", "on"}:
        return True
    if explicit in {"0", "false", "no", "off"}:
        return False
    return validator_first_enabled()


def halt_on_trust_gate_failure_default() -> bool:
    if not validator_first_enabled():
        return False
    return os.getenv("ORION_HALT_ON_TRUST_GATE_FAILURE", "true").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def extract_cluster_labels(methodology_bundle: Optional[Dict[str, Any]]) -> List[str]:
    if not methodology_bundle:
        return []
    labels: List[str] = []
    for cluster in methodology_bundle.get("clusters") or []:
        if not isinstance(cluster, dict):
            continue
        lbl = str(cluster.get("label") or cluster.get("cluster_label") or "").strip()
        if lbl:
            labels.append(lbl)
    return labels


def orion_x_stage_binding_block(topic: str = "", *, compact: bool = True) -> str:
    """Single canonical binding for planner / gap / literature stages."""
    if not validator_first_enabled():
        return ""
    try:
        from config.orion_x_zero_contamination import zero_contamination_binding_block

        zc = zero_contamination_binding_block(topic)
        if zc:
            return zc
    except ImportError:
        pass
    try:
        from config.orion_x_enterprise_core import enterprise_binding_block

        ent = enterprise_binding_block(topic)
        if ent:
            return ent
    except ImportError:
        pass
    try:
        from config.orion_x_master_orchestration import orion_x_master_binding_block

        block = orion_x_master_binding_block(topic, compact=compact)
        if block:
            return block
    except ImportError:
        pass
    try:
        from config.orion_x_research_document_quality import research_document_quality_binding_block

        return research_document_quality_binding_block(topic, compact=compact)
    except ImportError:
        return ""


def run_methodology_cluster_governance(
    topic: str,
    methodology_bundle: Optional[Dict[str, Any]],
    ontology_lock: Optional[Dict[str, Any]] = None,
    *,
    plan: str = "",
    gap_text: str = "",
) -> Dict[str, Any]:
    """Post-QIPSR cluster + ontology audit; recommends halt when master violations are critical."""
    labels = extract_cluster_labels(methodology_bundle)
    audit = run_orion_x_master_audit(
        topic=topic,
        plan=plan,
        gap_text=gap_text,
        ontology_lock=ontology_lock,
        cluster_labels=labels,
    )
    try:
        from config.orion_x_production_stabilization import run_production_stabilization_audit

        prod = run_production_stabilization_audit(
            topic=topic,
            plan=plan,
            gap_text=gap_text,
            ontology_lock=ontology_lock,
            cluster_labels=labels,
        )
        audit["violations"] = list(audit.get("violations") or []) + list(prod.get("violations") or [])
        audit["passed"] = audit.get("passed", True) and prod.get("passed", True)
    except ImportError:
        pass
    violations = list(audit.get("violations") or [])
    for lbl in labels:
        if is_forbidden_cluster_label(lbl):
            tag = f"invalid_cluster_name:{lbl[:48]}"
            if tag not in violations:
                violations.append(tag)
    critical_prefixes = (
        "invalid_cluster_name",
        "benchmark_contamination",
        "forecast_leakage",
        "ontology_superclass",
        "semantic_superclass",
        "literature_contamination",
    )
    critical = [v for v in violations if any(v.startswith(p) for p in critical_prefixes)]
    halt = bool(critical) and validator_first_enabled()
    if halt and os.getenv("ORION_HALT_ON_CLUSTER_FAILURE", "true").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }:
        halt_recommended = True
    else:
        halt_recommended = halt and os.getenv("ORION_HALT_ON_CLUSTER_FAILURE", "false").strip().lower() in {
            "1",
            "true",
            "yes",
            "on",
        }
    return {
        "enabled": validator_first_enabled(),
        "cluster_labels": labels,
        "passed": not violations,
        "violations": violations[:30],
        "critical_violations": critical[:12],
        "halt_recommended": halt_recommended,
        "audit": audit,
    }


def apply_benchmark_firewall_to_plan(
    topic: str,
    plan: str,
    ontology_lock: Optional[Dict[str, Any]],
    ranked_refs: Optional[List[Dict[str, Any]]] = None,
) -> str:
    if not plan or not ontology_lock or not validator_first_enabled():
        return plan or ""
    try:
        from orion_saas_governance.benchmark_firewall import benchmark_lineage_firewall

        fw = benchmark_lineage_firewall(
            plan,
            ontology_lock,
            ranked_refs=ranked_refs or [],
        )
        if not fw.get("passed"):
            return str(fw.get("sanitized_text") or plan)
        return plan
    except ImportError:
        return plan


def ontology_lineage_prompt_block(ontology_lock: Optional[Dict[str, Any]] = None) -> str:
    """Immutable lineage graph hint for agents (mission → modality → benchmark → deployment → methodology)."""
    if not validator_first_enabled():
        return ""
    mission = ""
    reg = ""
    if ontology_lock:
        mission = str((ontology_lock.get("mission_ontology") or {}).get("primary_label") or "")[:120]
        reg = str(ontology_lock.get("registry_key") or "")[:80]
    return f"""
[ORION X — ONTOLOGY LINEAGE LOCK (IMMUTABLE)]
Routing priority: mission ontology > methodology lineage > benchmark lineage > modality lineage >
deployment lineage > operational similarity > semantic similarity (LAST).
Lineage graph: mission ontology → modality lineage → benchmark lineage → deployment lineage → methodology lineage.
Locked mission: {mission or "[derive from topic]"} | registry: {reg or "pending"}
FORBIDDEN before synthesis: semantic-neighbor expansion, superclass collapse, buzzword propagation, cross-modality inheritance.
On drift: halt synthesis, rollback routing, purge contaminated nodes, regenerate ontology graph.
""".strip()


def sanitize_cluster_fallback_label(topic: str, cid: int, member_blobs: List[str]) -> str:
    """Human-readable fallback when k-means label is missing or forbidden."""
    arch_hint = ""
    try:
        from semantic_engine.literature_methodology_qipsr import _METHOD_ARCH_PATTERN

        arch_m = re.findall(_METHOD_ARCH_PATTERN, "\n".join(member_blobs[:3])[:2000], flags=re.IGNORECASE)
        if arch_m:
            arch_hint = "/".join(dict.fromkeys(a.lower() for a in arch_m))[:40]
    except Exception:
        pass
    op = " ".join(re.findall(r"[a-z]{5,}", (topic or "").lower())[:4]).title() or "Operational"
    meth = arch_hint.replace("/", " ").title() if arch_hint else "Signal-Processing"
    try:
        from config.orion_x_research_document_quality import stabilize_cluster_label

        return stabilize_cluster_label(
            topic,
            f"{op} {meth} Analysis",
            methodology_hint=meth,
            operational_hint=op,
        )
    except ImportError:
        tokens = [t.title() for t in re.findall(r"[a-z]{5,}", (topic or "").lower())[:3]]
        base = " ".join(tokens) if tokens else "Mission"
        return f"{base} {meth} Cluster"
