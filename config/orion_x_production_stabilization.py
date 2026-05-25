"""
ORION X — Critical full-system production stabilization directive.
Validator-first enforcement beyond prompt binding: literature, benchmarks, reports, methodology.
"""

from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional, Tuple

ORION_X_ROUTING_PRIORITY: Tuple[str, ...] = (
    "mission_ontology",
    "methodology_lineage",
    "benchmark_lineage",
    "modality_lineage",
    "deployment_lineage",
    "operational_similarity",
    "semantic_similarity",
)

ORION_X_METHODOLOGY_STEPS_PRODUCTION: Tuple[str, ...] = (
    "STEP 1 — Scientific Problem Formalization (operational objectives, deployment/sensing/uncertainty/infrastructure assumptions)",
    "STEP 2 — Data & Signal Pipeline (modality sync, preprocessing, temporal alignment, corruption filtering, leakage prevention, OOD handling, augmentation)",
    "STEP 3 — Representation Engineering (feature hierarchy, temporal/spatial encoding, graph reasoning, calibration, uncertainty embedding)",
    "STEP 4 — Architecture Engineering (backbone reasoning, fusion, robustness/uncertainty modules, compression, quantization)",
    "STEP 5 — Optimization Framework (loss engineering, optimization strategy, scheduler, regularization, curriculum, convergence monitoring)",
    "STEP 6 — Benchmark Validation (baseline hierarchy, metric hierarchy, ablations, sensitivity, statistical testing, leakage prevention)",
    "STEP 7 — Robustness & Stress Testing (perturbation, OOD, calibration drift, adversarial, environmental shifts, sensor/communication degradation)",
    "STEP 8 — Deployment Engineering (edge/cloud, inference optimization, quantization, hardware feasibility, latency/throughput/memory/compute/power budgets)",
    "STEP 9 — Failure Analysis (failure modes, uncertainty escalation, fallback logic, operational collapse, recovery)",
    "STEP 10 — Scientific Validation (reproducibility, scalability, cross-region validation, operational feasibility, deployment survivability)",
)

_GENERIC_METHODOLOGY = re.compile(
    r"(?:^|\n)\s*(?:\d+\.?\s*)?(?:collect|finalize)\s+(?:the\s+)?dataset|"
    r"(?:train|implement)\s+(?:the\s+)?model|run\s+validation|deploy\s+(?:the\s+)?(?:model|system)\s*$",
    re.I | re.M,
)

_REPORT_REPETITION = re.compile(
    r"(?:reproducibility\s+checklist|governance\s+envelope|roadmap\s+structure).{0,80}"
    r"(?:reproducibility\s+checklist|governance\s+envelope|roadmap\s+structure)",
    re.I,
)


def production_stabilization_enabled() -> bool:
    val = os.getenv("ORION_X_PRODUCTION_STABILIZATION", "").strip().lower()
    if val in {"0", "false", "no", "off"}:
        return False
    if val in {"1", "true", "yes", "on"}:
        return True
    try:
        from config.orion_x_master_orchestration import orion_x_deployable_master_enabled

        return orion_x_deployable_master_enabled()
    except ImportError:
        return True


def production_methodology_block() -> str:
    if not production_stabilization_enabled():
        return ""
    steps = "\n".join(f"- {s}" for s in ORION_X_METHODOLOGY_STEPS_PRODUCTION)
    return f"""
[ORION X — PRODUCTION METHODOLOGY ENGINE (MANDATORY)]
Publication-grade systems-engineering blueprint — NOT undergraduate collect/train/validate/deploy.
{steps}
Each step MUST be mission-native, deployment-aware, and benchmark-aligned.
""".strip()


def production_report_writing_block() -> str:
    if not production_stabilization_enabled():
        return ""
    return """
[ORION X — SCIENTIFIC REPORT WRITING (MANDATORY)]
IEEE / Nature-engineering tone. Each section MUST introduce NEW scientific information.
FORBIDDEN: repeated governance blocks, duplicated reproducibility/roadmap/architecture/stress-testing boilerplate, marketing hype, template recycling.
MANDATORY: deployment-aware, benchmark-native, operationally grounded claims with measurable targets where applicable.
End report with # REFERENCES (IEEE-style) listing only papers from literature analysis — no hallucinated citations.
""".strip()


def detect_generic_methodology_scaffold(plan: str) -> List[str]:
    if not plan or len(plan) < 80:
        return []
    if _GENERIC_METHODOLOGY.search(plan) and len(re.findall(r"STEP\s+\d", plan, re.I)) < 3:
        return ["methodology_boilerplate:undergraduate_scaffold"]
    return []


def detect_report_template_repetition(report_text: str) -> List[str]:
    if not report_text or len(report_text) < 400:
        return []
    if _REPORT_REPETITION.search(report_text):
        return ["report_repetition:duplicate_governance_or_repro_blocks"]
    return []


def assert_ontology_locked_before_retrieval(ontology_lock: Optional[Dict[str, Any]], topic: str) -> Tuple[bool, str]:
    if not production_stabilization_enabled():
        return True, ""
    if not ontology_lock or not ontology_lock.get("registry_key"):
        return False, "ontology_lock_missing_before_retrieval"
    if len((topic or "").strip()) < 6:
        return False, "mission_topic_too_short"
    return True, ""


def run_production_stabilization_audit(
    *,
    topic: str = "",
    plan: str = "",
    gap_text: str = "",
    report_text: str = "",
    cluster_labels: Optional[List[str]] = None,
    ontology_lock: Optional[Dict[str, Any]] = None,
    ranked_refs: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    violations: List[str] = []
    ok_retrieval, ret_reason = assert_ontology_locked_before_retrieval(ontology_lock, topic)
    if not ok_retrieval:
        violations.append(ret_reason)
    violations.extend(detect_generic_methodology_scaffold(plan))
    violations.extend(detect_report_template_repetition(report_text))
    if report_text and production_stabilization_enabled():
        if "# REFERENCES" not in report_text.upper() and "## REFERENCES" not in report_text.upper():
            violations.append("report_missing_references_section")
    n_refs = len(ranked_refs or [])
    min_refs = int(os.getenv("ORION_GATE_MIN_REFS", "12"))
    if production_stabilization_enabled() and n_refs < min_refs:
        violations.append(f"literature_floor:{n_refs}<{min_refs}")
    try:
        from config.orion_x_master_orchestration import run_orion_x_master_audit

        master = run_orion_x_master_audit(
            topic=topic,
            plan=plan,
            gap_text=gap_text,
            report_text=report_text,
            cluster_labels=cluster_labels,
            ontology_lock=ontology_lock,
        )
        violations.extend(master.get("violations") or [])
    except ImportError:
        pass
    critical_prefixes = (
        "ontology_lock_missing",
        "benchmark_contamination",
        "forecast_leakage",
        "invalid_cluster_name",
        "report_missing_references",
        "literature_floor",
    )
    critical = [v for v in violations if any(v.startswith(p) for p in critical_prefixes)]
    return {
        "enabled": production_stabilization_enabled(),
        "passed": not violations,
        "violations": violations[:35],
        "critical_violations": critical[:15],
        "routing_priority": list(ORION_X_ROUTING_PRIORITY),
        "halt_recommended": bool(critical) and production_stabilization_enabled(),
    }
