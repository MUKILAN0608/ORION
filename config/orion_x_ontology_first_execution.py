"""
ORION X — Ontology-first execution engine.
Immutable ontology graph governs ALL stages; semantic similarity is explicitly last priority.
"""

from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional, Tuple

EXECUTION_PRIORITY: Tuple[str, ...] = (
    "mission_ontology",
    "methodology_lineage",
    "benchmark_lineage",
    "deployment_lineage",
    "operational_realism",
    "modality_lineage",
    "infrastructure_realism",
    "robustness_constraints",
    "scientific_compatibility",
    "semantic_similarity",
)


def ontology_first_execution_enabled() -> bool:
    val = os.getenv("ORION_X_ONTOLOGY_FIRST_EXECUTION", "").strip().lower()
    if val in {"0", "false", "no", "off"}:
        return False
    if val in {"1", "true", "yes", "on"}:
        return True
    try:
        from config.orion_x_zero_contamination import zero_contamination_enabled

        return zero_contamination_enabled()
    except ImportError:
        return True


def build_immutable_ontology_graph(
    topic: str,
    ontology_lock: Optional[Dict[str, Any]] = None,
    mission_ontology: Optional[Dict[str, Any]] = None,
    *,
    constraints: str = "",
    goals: str = "",
    gap_dossier: str = "",
    failure_memory: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Construct hard immutable execution constraints (Section 2)."""
    lock = ontology_lock or {}
    mission = mission_ontology or lock.get("mission_ontology") or {}
    reg = str(lock.get("registry_key") or "general_ml")
    card = lock.get("benchmark_card") or {}
    route = lock.get("benchmark_routing") or {}
    try:
        from config.orion_x_scientific_execution_core import resolve_domain_execution_profile

        profile = resolve_domain_execution_profile(topic, lock)
    except ImportError:
        profile = {
            "resolved": False,
            "scientific_domain": "unresolved_domain",
            "methodology_family": "unresolved_domain",
            "deployment_family": "unresolved_domain",
            "modality_family": "unresolved_domain",
            "operational_environment": "unresolved_domain",
            "infrastructure_assumptions": [],
            "robustness_constraints": [],
            "optimization_family": "unresolved_domain",
            "uncertainty_requirements": [],
            "hardware_assumptions": [],
            "evaluation_family": "unresolved_domain",
        }

    try:
        from config.orion_x_benchmark_firewall import classify_benchmark_family

        eval_family = classify_benchmark_family(topic, lock)
    except ImportError:
        eval_family = reg

    graph = {
        "immutable": True,
        "non_bypassable": ontology_first_execution_enabled(),
        "mission_ontology": {
            "anchor": (topic or "")[:500],
            "registry_key": reg,
            "scientific_domain": str(profile.get("scientific_domain") or mission.get("mission_native_ontology") or reg),
        },
        "scientific_domain_lock": str(profile.get("scientific_domain") or "unresolved_domain"),
        "methodology_family_lock": str(profile.get("methodology_family") or "unresolved_domain"),
        "methodology_lineage": list(route.get("methodologies") or card.get("mandatory_baselines") or [])[:8],
        "benchmark_lineage": {
            "family": eval_family,
            "allowed_metrics": list(route.get("metrics") or lock.get("allowed_metrics") or [])[:12],
            "forbidden_cross_domain": list(route.get("forbidden") or lock.get("forbidden_cross_domain") or [])[:12],
        },
        "deployment_lineage": {
            "environment": str(profile.get("deployment_family") or "unresolved_domain"),
            "latency_sensitive": "latency" in " ".join(profile.get("robustness_constraints") or []).lower(),
            "constraints": ["compute_budget", "memory_budget", "power_budget"],
        },
        "modality_family": str(profile.get("modality_family") or "unresolved_domain"),
        "operational_environment": str(profile.get("operational_environment") or "unresolved_domain"),
        "infrastructure_assumptions": list(profile.get("infrastructure_assumptions") or []),
        "systems_engineering_assumptions": list(profile.get("systems_engineering_assumptions") or []),
        "communication_assumptions": list(profile.get("communication_assumptions") or []),
        "robustness_constraints": list(profile.get("robustness_constraints") or []),
        "optimization_family": str(profile.get("optimization_family") or "unresolved_domain"),
        "evaluation_family": str(profile.get("evaluation_family") or eval_family),
        "deployment_constraints": list(
            dict.fromkeys(list(profile.get("deployment_constraints") or []) + list(lock.get("allowed_datasets") or [])[:6])
        ),
        "compute_assumptions": {
            "edge_capable": str(profile.get("deployment_family") or "") == "edge_deployment",
            "quantization_expected": str(profile.get("deployment_family") or "") == "edge_deployment",
        },
        "compute_constraints": list(profile.get("compute_constraints") or []),
        "hardware_assumptions": list(profile.get("hardware_assumptions") or []),
        "uncertainty_requirements": list(profile.get("uncertainty_requirements") or []),
        "scalability_assumptions": list(profile.get("scalability_assumptions") or []),
        "regulatory_constraints": list(profile.get("regulatory_constraints") or []),
        "scientific_compatibility_family": str(profile.get("scientific_compatibility_family") or "unresolved_domain"),
        "execution_priority": list(EXECUTION_PRIORITY),
        "semantic_similarity_rank": len(EXECUTION_PRIORITY),  # always last index
        "template_purge_active": True,
        "retrieval_whitelist_active": True,
        "forbidden_execution_modes": [
            "embedding_only_routing",
            "semantic_neighbor_expansion",
            "ontology_superclass_collapse",
            "universal_benchmark_template_inheritance",
            "generic_ml_lifecycle_scaffold",
        ],
    }
    try:
        from config.orion_x_problem_native_locks import build_problem_native_lock_bundle

        graph.update(
            build_problem_native_lock_bundle(
                topic,
                ontology_lock=lock,
                mission_ontology=mission,
                constraints=constraints,
                goals=goals,
                gap_dossier=gap_dossier,
                failure_memory=failure_memory,
            )
        )
    except Exception:
        pass
    return graph


def _infer_operational_env(tl: str, mission: Dict[str, Any]) -> str:
    if any(k in tl for k in ("manufacturing", "defect", "inspection", "industrial")):
        return "industrial_operations"
    if any(k in tl for k in ("fraud", "bank", "financial", "transaction")):
        return "financial_operations"
    if any(k in tl for k in ("disaster", "emergency", "rescue")):
        return "emergency_operations"
    if any(k in tl for k in ("hospital", "clinical", "medical", "radiology")):
        return "clinical_operations"
    if any(k in tl for k in ("urban", "city", "pollution", "noise")):
        return "urban_sensing"
    if mission.get("forecasting"):
        return "environmental_forecasting"
    return "general_scientific_operations"


def _infer_infrastructure(tl: str) -> List[str]:
    items: List[str] = []
    if "federated" in tl:
        items.extend(["multi_client", "secure_aggregation", "non_iid_partitions"])
    if any(k in tl for k in ("edge", "embedded")):
        items.extend(["edge_hardware", "on_device_inference"])
    if any(k in tl for k in ("cloud", "gpu", "datacenter")):
        items.append("accelerator_cluster")
    if not items:
        items.append("standard_compute_cluster")
    return items


def validate_immutable_ontology_graph(graph: Optional[Dict[str, Any]]) -> List[str]:
    violations: List[str] = []
    if not graph or not graph.get("immutable"):
        violations.append("ontology_graph:not_immutable")
        return violations
    mission = (graph.get("mission_ontology") or {})
    if not str(mission.get("registry_key") or "").strip():
        violations.append("ontology_graph:missing_registry_key")
    if str(graph.get("scientific_domain_lock") or "").strip() in {"", "unresolved_domain"}:
        violations.append("ontology_graph:missing_scientific_domain_lock")
    if str(graph.get("methodology_family_lock") or "").strip() in {"", "unresolved_domain"}:
        violations.append("ontology_graph:missing_methodology_family_lock")
    bench = graph.get("benchmark_lineage") or {}
    if str(bench.get("family") or "").strip() in {"", "unresolved_domain"}:
        violations.append("ontology_graph:missing_benchmark_family")
    if str((graph.get("deployment_lineage") or {}).get("environment") or "").strip() in {"", "unresolved_domain"}:
        violations.append("ontology_graph:missing_deployment_family")
    if str(((graph.get("problem_statement_lock") or {}).get("statement")) or "").strip() == "":
        violations.append("ontology_graph:missing_problem_statement_lock")
    if str(((graph.get("scientific_gap_lock") or {}).get("summary")) or "").strip() == "":
        violations.append("ontology_graph:missing_scientific_gap_lock")
    if str(((graph.get("benchmark_family_lock") or {}).get("family")) or "").strip() in {"", "unresolved_domain"}:
        violations.append("ontology_graph:missing_benchmark_family_lock")
    if str(((graph.get("deployment_family_lock") or {}).get("family")) or "").strip() in {"", "unresolved_domain"}:
        violations.append("ontology_graph:missing_deployment_family_lock")
    if str(((graph.get("operational_environment_lock") or {}).get("environment")) or "").strip() in {"", "unresolved_domain"}:
        violations.append("ontology_graph:missing_operational_environment_lock")
    if not list(((graph.get("infrastructure_assumptions_lock") or {}).get("assumptions")) or []):
        violations.append("ontology_graph:missing_infrastructure_assumptions_lock")
    if str(((graph.get("methodology_signature_lock") or {}).get("methodology_signature")) or "").strip() == "":
        violations.append("ontology_graph:missing_methodology_signature_lock")
    try:
        from config.orion_x_problem_native_locks import validate_problem_native_lock_bundle

        violations.extend(validate_problem_native_lock_bundle(graph))
    except Exception:
        pass
    priority = graph.get("execution_priority") or []
    if priority and priority[-1] != "semantic_similarity":
        violations.append("ontology_graph:semantic_similarity_not_last")
    return violations


def attach_immutable_execution_graph(
    ontology_lock: Dict[str, Any],
    topic: str,
    mission_ontology: Optional[Dict[str, Any]] = None,
    *,
    constraints: str = "",
    goals: str = "",
    gap_dossier: str = "",
    failure_memory: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Merge immutable ontology graph into ontology_lock for global pipeline use."""
    out = dict(ontology_lock or {})
    graph = build_immutable_ontology_graph(
        topic,
        out,
        mission_ontology,
        constraints=constraints,
        goals=goals,
        gap_dossier=gap_dossier,
        failure_memory=failure_memory,
    )
    out["immutable_ontology_graph"] = graph
    out["execution_priority"] = graph.get("execution_priority")
    out["ontology_first_execution"] = ontology_first_execution_enabled()
    for key in (
        "problem_statement_lock",
        "scientific_gap_lock",
        "operational_environment_lock",
        "infrastructure_assumptions_lock",
        "benchmark_family_lock",
        "deployment_family_lock",
        "failure_memory_lock",
        "methodology_signature_lock",
    ):
        if graph.get(key) is not None:
            out[key] = graph.get(key)
    violations = validate_immutable_ontology_graph(graph)
    out["ontology_graph_valid"] = not violations
    if violations:
        out["ontology_graph_violations"] = violations
    try:
        from config.orion_x_domain_intelligence import resolve_domain_intelligence

        intelligence = resolve_domain_intelligence(topic, ontology_lock=out)
        out["domain_intelligence"] = intelligence
        out["registry_key"] = intelligence.get("canonical_family") or out.get("registry_key")
        out["specialized_agent"] = intelligence.get("specialized_agent")
        out["immutability_profile"] = intelligence.get("immutability_profile")
        graph["scientific_domain_lock"] = intelligence.get("canonical_family")
    except Exception:
        pass
    return out


def ontology_first_binding_block(topic: str = "", ontology_lock: Optional[Dict[str, Any]] = None) -> str:
    if not ontology_first_execution_enabled():
        return ""
    graph = (ontology_lock or {}).get("immutable_ontology_graph")
    if not graph and ontology_lock:
        graph = build_immutable_ontology_graph(topic, ontology_lock)
    priority = " > ".join(graph.get("execution_priority") or EXECUTION_PRIORITY) if graph else " > ".join(EXECUTION_PRIORITY)
    family = (graph.get("benchmark_lineage") or {}).get("family", "unknown") if graph else "unknown"
    return f"""
[ORION X — ONTOLOGY-FIRST EXECUTION (NON-BYPASSABLE)]
Destroy template inheritance: NO embedding-driven routing, NO semantic-neighbor expansion, NO universal benchmark scaffolds.
Immutable graph governs retrieval, clustering, literature, methodology, benchmarks, evaluation, novelty, deployment, report writing.
Benchmark family locked: {family}
Execution priority: {priority}
Semantic similarity is LAST — never primary.
On ontology drift: HARD FAIL, halt, rollback retrieval, purge contaminated nodes, regenerate from mission root.
""".strip()


def audit_ontology_drift(
    topic: str,
    ontology_lock: Optional[Dict[str, Any]],
    text: str,
) -> Dict[str, Any]:
    """Detect ontology drift in generated plan/report text."""
    violations: List[str] = []
    graph = (ontology_lock or {}).get("immutable_ontology_graph") or {}
    forbidden_modes = graph.get("forbidden_execution_modes") or []
    blob = (text or "").lower()
    if re.search(r"\b(smart\s+systems?|general(?:ized)?\s+ai|embedding[- ]?cluster)\b", blob):
        violations.append("ontology_drift:superclass_or_embedding_language")
    try:
        from config.orion_x_benchmark_firewall import audit_benchmark_firewall

        bf = audit_benchmark_firewall(text, topic, ontology_lock)
        violations.extend(bf.get("violations") or [])
    except ImportError:
        pass
    if graph.get("immutable"):
        violations.extend(validate_immutable_ontology_graph(graph))
    hard = ontology_first_execution_enabled() and bool(violations)
    try:
        from config.orion_x_benchmark_firewall import zero_contamination_hard_fail_enabled

        hard = hard and zero_contamination_hard_fail_enabled()
    except ImportError:
        pass
    return {
        "passed": not violations,
        "violations": violations[:25],
        "halt_recommended": hard,
        "forbidden_modes": forbidden_modes,
    }
