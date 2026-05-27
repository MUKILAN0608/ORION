from __future__ import annotations

from typing import Any, Dict, List, Optional


def run_pre_generation_suppression_gate(
    *,
    topic: str,
    ontology_lock: Optional[Dict[str, Any]] = None,
    phase_ledger: Optional[Dict[str, Dict[str, Any]]] = None,
    execution_lineage: Optional[Dict[str, Any]] = None,
    ranked_refs: Optional[List[Dict[str, Any]]] = None,
    literature_summary: str = "",
    gap_intelligence: Optional[Dict[str, Any]] = None,
    methodology_bundle: Optional[Dict[str, Any]] = None,
    previous_failure_memory: Optional[Dict[str, Any]] = None,
    user_id: str = "",
    workflow_id: str = "",
) -> Dict[str, Any]:
    violations: List[str] = []
    checks: Dict[str, bool] = {}
    advisories: List[str] = []

    from evidence_intelligence import enrich_reference_evidence
    from literature_governance import literature_credibility_summary, validate_literature_governance
    from orchestration_governance import run_pipeline_governance_gate
    from scientific_gap_intelligence import gap_intelligence_complete
    from semantic_methodology_reuse import assess_semantic_methodology_reuse

    phase_gate = {"passed": True, "violations": []}
    try:
        from config.orion_x_scientific_execution_core import assert_phase_transition

        phase_gate = assert_phase_transition(
            "phase_14_problem_native_methodology_generation",
            phase_ledger,
            ontology_lock=ontology_lock,
        )
    except ImportError:
        pass
    checks["phase_transition_ready"] = bool(phase_gate.get("passed", True))
    violations.extend(list(phase_gate.get("violations") or []))

    normalized_refs: List[Dict[str, Any]] = []
    for ref in list(ranked_refs or []):
        normalized_refs.append(enrich_reference_evidence(dict(ref), topic))

    lit_ok, lit_issues = validate_literature_governance(normalized_refs)
    lit_summary = literature_credibility_summary(normalized_refs)
    borderline_literature_ready = (
        len(normalized_refs) >= 12
        and float(lit_summary.get("mean_credibility", 0.0) or 0.0) >= 0.40
    )
    if not lit_ok and borderline_literature_ready:
        lit_ok = True
    checks["literature_authority_ready"] = lit_ok
    if lit_ok:
        advisories.extend(lit_issues)
    else:
        violations.extend(lit_issues)

    checks["gap_intelligence_complete"] = gap_intelligence_complete(gap_intelligence)
    if not checks["gap_intelligence_complete"]:
        violations.append("gap_intelligence_incomplete")

    cluster_labels = [
        str(c.get("label") or "").strip()
        for c in (methodology_bundle or {}).get("clusters") or []
        if isinstance(c, dict) and str(c.get("label") or "").strip()
    ]
    governance = run_pipeline_governance_gate(
        stage="pre_generation",
        topic=topic,
        ontology_lock=ontology_lock,
        literature_summary=literature_summary[:8000],
        cluster_labels=cluster_labels,
        ranked_refs=normalized_refs,
        phase_ledger=phase_ledger,
        execution_lineage=execution_lineage,
    )
    checks["contamination_scan_passed"] = not bool(governance.get("hard_fail_non_bypassable")) and not bool(
        governance.get("critical_violations") or []
    )
    violations.extend(list(governance.get("violations") or []))

    reuse = assess_semantic_methodology_reuse(
        topic=topic,
        text="\n".join(
            [
                str((gap_intelligence or {}).get("summary_markdown") or ""),
                "\n".join(cluster_labels[:8]),
            ]
        ),
        methodology_bundle=methodology_bundle,
        previous_failure_memory=previous_failure_memory,
        user_id=user_id,
        workflow_id=workflow_id,
        strict_lifecycle=False,
    )
    checks["structural_reuse_clear"] = bool(reuse.get("accepted", True))
    violations.extend(list(reuse.get("reasons") or []))

    allowed = all(checks.values())
    return {
        "allowed": allowed,
        "passed": allowed,
        "checks": checks,
        "advisories": list(dict.fromkeys(str(v) for v in advisories if str(v).strip()))[:20],
        "violations": list(dict.fromkeys(str(v) for v in violations if str(v).strip()))[:30],
        "phase_gate": phase_gate,
        "literature_summary": lit_summary,
        "governance_audit": governance,
        "reuse_audit": reuse,
        "hard_fail_non_bypassable": bool(governance.get("hard_fail_non_bypassable")) or not checks["phase_transition_ready"],
    }
