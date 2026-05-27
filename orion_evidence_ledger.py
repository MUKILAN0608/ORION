from __future__ import annotations

import re
from typing import Any, Dict, Iterable, List, Optional


def _clean(text: Any, *, limit: int = 260) -> str:
    value = re.sub(r"\s+", " ", str(text or "")).strip()
    if len(value) <= limit:
        return value
    return value[: limit - 3].rstrip() + "..."


def _dedupe(items: Iterable[str], *, limit: int = 12) -> List[str]:
    out: List[str] = []
    seen = set()
    for item in items:
        cleaned = _clean(item)
        key = cleaned.lower()
        if not cleaned or key in seen:
            continue
        seen.add(key)
        out.append(cleaned)
        if len(out) >= limit:
            break
    return out


def _safe_float(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except Exception:
        return default


def _first_nonempty(*values: Any, fallback: str = "") -> str:
    for value in values:
        cleaned = _clean(value)
        if cleaned:
            return cleaned
    return fallback


def _infer_cluster_label(ref: Dict[str, Any], *, deployment_family: str, benchmark_family: str) -> str:
    deployment = _first_nonempty(
        ", ".join(list(ref.get("deployment_signals") or [])[:2]),
        deployment_family,
        fallback="Operational",
    )
    methodology = _first_nonempty(
        ref.get("methodology_family"),
        ref.get("methodology"),
        fallback="Evidence",
    )
    benchmark = _first_nonempty(
        ref.get("dominant_benchmark_family"),
        benchmark_family,
        fallback="Benchmark",
    )
    tokens = [deployment, methodology, benchmark]
    label = " ".join(_clean(token, limit=48) for token in tokens if token).strip()
    label = re.sub(r"\s+", " ", label)
    if len(label) > 88:
        label = label[:85].rstrip() + "..."
    return label or "Mission-Aligned Evidence Cluster"


def build_evidence_ledger(
    *,
    topic: str,
    ranked_refs: Optional[List[Dict[str, Any]]] = None,
    literature_intelligence: Optional[Dict[str, Any]] = None,
    benchmark_intelligence: Optional[Dict[str, Any]] = None,
    gap_intelligence: Optional[Dict[str, Any]] = None,
    problem_statement_lock: Optional[Dict[str, Any]] = None,
    operational_environment_lock: Optional[Dict[str, Any]] = None,
    infrastructure_assumptions_lock: Optional[Dict[str, Any]] = None,
    benchmark_family_lock: Optional[Dict[str, Any]] = None,
    deployment_family_lock: Optional[Dict[str, Any]] = None,
    report_id: str = "",
) -> Dict[str, Any]:
    refs = list(ranked_refs or [])[:24]
    lit = literature_intelligence or {}
    bench = benchmark_intelligence or {}
    gap = gap_intelligence or {}
    op_env = operational_environment_lock or {}
    infra = infrastructure_assumptions_lock or {}
    bench_lock = benchmark_family_lock or {}
    deploy_lock = deployment_family_lock or {}
    deployment_family = str(deploy_lock.get("family") or op_env.get("environment") or "target workflow")
    benchmark_family = str(bench_lock.get("family") or "mission benchmarks")

    evidence_rows: List[Dict[str, Any]] = []
    cluster_support: Dict[str, Dict[str, Any]] = {}
    for index, ref in enumerate(refs, start=1):
        evidence_id = f"evidence-{index}"
        limitations = _dedupe(
            list(ref.get("limitations") or [])
            + ([str(ref.get("benchmark_importance"))] if ref.get("benchmark_importance") else [])
            + ([str(ref.get("domain_alignment"))] if ref.get("domain_alignment") else []),
            limit=4,
        )
        cluster_label = _infer_cluster_label(
            ref,
            deployment_family=deployment_family,
            benchmark_family=benchmark_family,
        )
        evidence_rows.append(
            {
                "id": evidence_id,
                "title": _clean(ref.get("title"), limit=180),
                "methodology_family": _first_nonempty(ref.get("methodology_family"), ref.get("methodology")),
                "benchmark_family": _first_nonempty(ref.get("dominant_benchmark_family"), ref.get("benchmark_importance")),
                "deployment_signals": _dedupe(list(ref.get("deployment_signals") or []), limit=4),
                "relevance_score": round(max(0.0, min(1.0, _safe_float(ref.get("relevance_score"), 0.0))), 3),
                "credibility_score": round(max(0.0, min(1.0, _safe_float(ref.get("credibility_score"), 0.0))), 3),
                "limitations": limitations,
                "novelty_role": _clean(ref.get("novelty_role"), limit=160),
                "cluster_label": cluster_label,
            }
        )
        cluster_row = cluster_support.setdefault(
            cluster_label,
            {
                "label": cluster_label,
                "paper_ids": [],
                "methodology_families": [],
                "deployment_signals": [],
                "benchmark_families": [],
            },
        )
        cluster_row["paper_ids"].append(evidence_id)
        cluster_row["methodology_families"] = _dedupe(
            cluster_row["methodology_families"] + [_first_nonempty(ref.get("methodology_family"), ref.get("methodology"))],
            limit=4,
        )
        cluster_row["deployment_signals"] = _dedupe(
            cluster_row["deployment_signals"] + list(ref.get("deployment_signals") or []),
            limit=4,
        )
        cluster_row["benchmark_families"] = _dedupe(
            cluster_row["benchmark_families"] + [_first_nonempty(ref.get("dominant_benchmark_family"), ref.get("benchmark_importance"))],
            limit=4,
        )

    operational_failures = _dedupe(
        list(gap.get("operational_instability") or [])
        + list(gap.get("deployment_weaknesses") or [])
        + [item for row in evidence_rows for item in row.get("limitations") or [] if "deploy" in item.lower() or "field" in item.lower()],
        limit=8,
    )
    robustness_failures = _dedupe(
        list(gap.get("robustness_weaknesses") or [])
        + list(gap.get("reproducibility_gaps") or [])
        + [item for row in evidence_rows for item in row.get("limitations") or [] if "robust" in item.lower() or "reproduc" in item.lower()],
        limit=8,
    )
    benchmark_failures = _dedupe(
        list(gap.get("benchmark_limitations") or [])
        + list(bench.get("benchmark_risks") or [])
        + [item for row in evidence_rows for item in row.get("limitations") or [] if "benchmark" in item.lower() or "metric" in item.lower()],
        limit=8,
    )
    workflow_failures = _dedupe(
        list(gap.get("human_workflow_failures") or [])
        + list(gap.get("scalability_limits") or [])
        + list(gap.get("compute_constraints") or []),
        limit=8,
    )

    gap_candidates = [
        {
            "id": "operational_failure",
            "category": "operational_failure",
            "statement": operational_failures[0] if operational_failures else f"Operational deployment for {topic} remains under-specified.",
            "evidence_ids": [row["id"] for row in evidence_rows[:3]],
        },
        {
            "id": "benchmark_failure",
            "category": "benchmark_failure",
            "statement": benchmark_failures[0] if benchmark_failures else f"Benchmark coverage for {topic} does not yet match deployment demands.",
            "evidence_ids": [row["id"] for row in evidence_rows[:3]],
        },
        {
            "id": "robustness_failure",
            "category": "robustness_failure",
            "statement": robustness_failures[0] if robustness_failures else f"Robustness and reproducibility around {topic} remain weak in the current literature.",
            "evidence_ids": [row["id"] for row in evidence_rows[:3]],
        },
    ]
    if workflow_failures:
        gap_candidates.append(
            {
                "id": "workflow_failure",
                "category": "workflow_failure",
                "statement": workflow_failures[0],
                "evidence_ids": [row["id"] for row in evidence_rows[:2]],
            }
        )

    summary_parts = [
        f"Evidence ledger for {topic} is grounded in {len(evidence_rows)} ranked references." if evidence_rows else "",
        f"Primary operational pressure centers on {operational_failures[0].lower()}." if operational_failures else "",
        f"Primary benchmark weakness centers on {benchmark_failures[0].lower()}." if benchmark_failures else "",
        f"Primary robustness weakness centers on {robustness_failures[0].lower()}." if robustness_failures else "",
    ]

    return {
        "report_id": report_id,
        "topic": _clean(topic, limit=220),
        "problem_statement": _clean((problem_statement_lock or {}).get("statement"), limit=400),
        "deployment_family": deployment_family,
        "benchmark_family": benchmark_family,
        "environment_constraints": _dedupe(list(op_env.get("robustness_constraints") or []), limit=6),
        "infrastructure_constraints": _dedupe(
            list(infra.get("assumptions") or []) + list(infra.get("compute_constraints") or []),
            limit=8,
        ),
        "benchmark_requirements": _dedupe(
            list(bench.get("mandatory_baselines") or []) + list(bench_lock.get("allowed_metrics") or []),
            limit=8,
        ),
        "evidence_rows": evidence_rows,
        "cluster_support": list(cluster_support.values())[:8],
        "methodology_families": _dedupe([row.get("methodology_family") or "" for row in evidence_rows], limit=8),
        "deployment_signals": _dedupe([signal for row in evidence_rows for signal in row.get("deployment_signals") or []], limit=8),
        "operational_failures": operational_failures,
        "benchmark_failures": benchmark_failures,
        "robustness_failures": robustness_failures,
        "workflow_failures": workflow_failures,
        "gap_candidates": gap_candidates,
        "credible_anchor_titles": _dedupe(
            [str(item) for item in list(lit.get("credible_anchors") or [])] + [str(row.get("title") or "") for row in evidence_rows[:4]],
            limit=6,
        ),
        "summary": _clean(" ".join(part for part in summary_parts if part), limit=420),
    }


def build_gap_dossier_from_evidence(topic: str, ledger: Optional[Dict[str, Any]]) -> str:
    data = ledger or {}
    gaps = list(data.get("gap_candidates") or [])
    if not gaps:
        return (
            "1) Gap Dossier\n\n"
            f"Gap 1:\n- Statement: Current evidence for {topic} remains too sparse for a publication-grade gap dossier.\n"
            "- Evidence from summary: The evidence ledger did not surface enough validated failure signals.\n"
            "- Why unresolved: Retrieval coverage and benchmark specificity remain limited.\n"
            "- Candidate solution direction: Expand high-authority retrieval under the locked ontology.\n"
        )
    blocks: List[str] = ["1) Gap Dossier", ""]
    for index, gap in enumerate(gaps[:3], start=1):
        evidence_ids = ", ".join(list(gap.get("evidence_ids") or [])[:3]) or "ledger evidence"
        statement = _clean(gap.get("statement"), limit=320)
        blocks.extend(
            [
                f"Gap {index}:",
                f"- Statement: {statement}",
                f"- Evidence from summary: Supported by {evidence_ids} within the retrieval-validated ledger.",
                f"- Why unresolved: Current studies do not simultaneously resolve the deployment, benchmark, and robustness pressures implied by this failure mode.",
                "- Candidate solution direction: Build a domain-native methodology that targets this failure directly under the locked benchmark and deployment families.",
                "",
            ]
        )
    blocks.extend(
        [
            "2) Priority Ranking",
            f"- Highest-priority gap: {_clean(gaps[0].get('statement'), limit=220)}",
            "- Rationale (1 sentence): This gap produces the strongest compound effect across operational deployment, benchmark validity, and scientific robustness.",
            "",
            "3) Gap-to-Solution Trace (exactly 3 bullets)",
        ]
    )
    for gap in gaps[:3]:
        blocks.append(
            f"- {_clean(gap.get('statement'), limit=180)} -> evidence-led methodology stage design under {str(data.get('deployment_family') or 'the target deployment').lower()}"
        )
    return "\n".join(blocks).strip()


def build_novelty_from_evidence(topic: str, ledger: Optional[Dict[str, Any]]) -> str:
    data = ledger or {}
    operational = list(data.get("operational_failures") or [])
    benchmark = list(data.get("benchmark_failures") or [])
    robustness = list(data.get("robustness_failures") or [])
    anchors = list(data.get("credible_anchor_titles") or [])
    methodology = ", ".join(list(data.get("methodology_families") or [])[:3]) or "mission-aligned methodology families"
    novelty_lines = [
        "1. Novelty Assessment",
        "- Novelty Level: Moderate to High",
        "- Innovation Type: Methodological and deployment-native",
        "",
        "2. Why This Is Novel",
        f"- The proposed work for {topic} is grounded in explicit operational failures rather than generic benchmark gains.",
        f"- The methodology is constrained by {str(data.get('deployment_family') or 'the target deployment').lower()} and {str(data.get('benchmark_family') or 'mission benchmarks').lower()}, which prevents generic solution drift.",
        f"- The evidence ledger concentrates on {methodology}, enabling a focused rather than template-driven novelty claim.",
        "",
        "3. Research Impact Potential",
        "- Academic Impact: High",
        "- Practical Impact: High",
        "",
        "4. Feasibility Analysis",
        "- Technical Difficulty: High",
        "- Data Availability Risk: Moderate",
        "- Implementation Complexity: High",
        "",
        "5. Publishability Estimate",
        "- Journal Potential: Strong if the methodology closes the top-ranked operational and benchmark gaps.",
        "- Required Validation Level: Cross-benchmark robustness plus deployment realism validation.",
        "",
        "6. Risk Factors",
        f"- Operational risk remains tied to {_clean(operational[0], limit=180) if operational else 'field integration bottlenecks'}.",
        f"- Benchmark risk remains tied to {_clean(benchmark[0], limit=180) if benchmark else 'weak benchmark lineage'}.",
        f"- Robustness risk remains tied to {_clean(robustness[0], limit=180) if robustness else 'insufficient reproducibility evidence'}.",
        "",
        "7. Recommended Research Positioning",
        "- Frame the work as an evidence-led method for closing deployment-critical and benchmark-critical failure modes under a strict ontology lock.",
        "",
        "8. Uniqueness Opportunities (exactly 3 bullets)",
        f"- Tie deployment decisions to the validated failure modes extracted from {anchors[0] if anchors else 'the ranked evidence corpus'}.",
        "- Differentiate through benchmark-faithful stress testing instead of generic accuracy claims.",
        "- Show that the proposed methodology closes an operational bottleneck and not just a statistical gap.",
    ]
    return "\n".join(novelty_lines).strip()


def build_methodology_plan_from_evidence(
    topic: str,
    ledger: Optional[Dict[str, Any]],
    *,
    problem_statement_lock: Optional[Dict[str, Any]] = None,
    operational_environment_lock: Optional[Dict[str, Any]] = None,
    infrastructure_assumptions_lock: Optional[Dict[str, Any]] = None,
    benchmark_family_lock: Optional[Dict[str, Any]] = None,
    deployment_family_lock: Optional[Dict[str, Any]] = None,
) -> str:
    data = ledger or {}
    problem = _clean((problem_statement_lock or {}).get("statement") or topic, limit=320)
    environment = str((operational_environment_lock or {}).get("environment") or data.get("deployment_family") or "target environment")
    modality = str((operational_environment_lock or {}).get("modality_family") or "mission modality")
    infra = _dedupe(list((infrastructure_assumptions_lock or {}).get("assumptions") or []), limit=4)
    benchmark_family = str((benchmark_family_lock or {}).get("family") or data.get("benchmark_family") or "mission benchmark family")
    deployment_family = str((deployment_family_lock or {}).get("family") or data.get("deployment_family") or environment)
    gap_candidates = list(data.get("gap_candidates") or [])
    top_gap = _clean((gap_candidates[0] or {}).get("statement"), limit=220) if gap_candidates else _clean(topic, limit=220)
    benchmark_requirements = _dedupe(list(data.get("benchmark_requirements") or []), limit=4)
    environment_constraints = _dedupe(list(data.get("environment_constraints") or []), limit=4)
    workflow_failures = _dedupe(list(data.get("workflow_failures") or []), limit=3)
    cluster_labels = [str(item.get("label") or "") for item in list(data.get("cluster_support") or [])[:3]]

    sections = [
        "1) Research Identity",
        f"- Mission topic: {topic}",
        f"- Problem statement: {problem}",
        f"- Locked deployment family: {deployment_family}",
        f"- Locked benchmark family: {benchmark_family}",
        "",
        "2) Hypothesis Set",
        f"- Main hypothesis: A methodology tailored to {top_gap.lower()} will outperform generic baselines when evaluated under {benchmark_family.lower()} and deployed through {deployment_family.lower()}.",
        "- Secondary hypothesis: Failure-aware decision loops and human review will improve deployment realism without reducing scientific rigor.",
        "",
        "3) Gap-to-Solution Traceability Matrix",
        *[
            f"- {_clean(item.get('statement'), limit=180)} -> stage-level mitigation under {deployment_family.lower()}"
            for item in gap_candidates[:3]
        ],
        "",
        "4) Problem Formulation",
        f"- Data acquisition: collect mission-native observations aligned to {modality.lower()} and {environment.lower()}.",
        "- Modality preprocessing: normalize, denoise, synchronize, and quality-check modality-specific inputs before model reasoning.",
        "- Feature extraction: derive task-native spatial, temporal, graph, or multimodal representations from the locked domain context.",
        "- Spatial/temporal/graph reasoning: choose reasoning operators that directly address the dominant failure modes from the evidence ledger.",
        "",
        "5) Dataset Strategy",
        f"- Benchmark protocol: evaluate against {benchmark_family.lower()} with baselines such as {', '.join(benchmark_requirements) or 'mission-native baselines'}.",
        "- Human-in-the-loop validation: include analyst or operator review for ambiguous or high-risk cases.",
        "- OOD robustness: define shift, perturbation, and rare-event checks that match the deployment environment.",
        "",
        "6) Method Design",
        "- Deployment decision loops: use calibrated thresholds, escalation logic, and recovery hooks tied to failure diagnostics.",
        "- Runtime optimization: optimize inference path, batching, and compute allocation for the locked deployment target.",
        "- Explainability: emit interpretable traces for the features, evidence anchors, and benchmark decisions that govern each output.",
        "- Failure recovery: define rollback, fallback, and operator intervention mechanisms for the highest-risk workflow states.",
        "- Scalability orchestration: scale across environments, sites, or workloads without violating ontology or benchmark locks.",
        "- Edge/cloud coordination: partition compute across local and remote resources according to latency and infrastructure limits.",
        "",
        "7) Evaluation Protocol",
        "- Benchmark comparison: compare against mandatory baselines using task-native metrics and cross-condition stratification.",
        "- Risk mitigation: include failure analysis, calibration checks, benchmark leakage checks, and operator safety controls.",
        "",
        "8) Stress Testing",
        *[f"- Environment constraint: {item}" for item in environment_constraints],
        *[f"- Workflow failure: {item}" for item in workflow_failures],
        "",
        "9) Ontology-Native Execution Phases",
        "- Phase 1: topic understanding and ontology lock",
        "- Phase 2: retrieval-first evidence extraction",
        "- Phase 3: evidence-led gap generation",
        "- Phase 4: problem-native methodology synthesis",
        "- Phase 5: deployment realism and benchmark integration",
        "- Phase 6: canonical contract and report composition",
        "",
        "10) Risk Control",
        f"- Infrastructure assumptions: {', '.join(infra) or 'infrastructure limits remain under active validation'}",
        "- Validation governance: enforce silent internal reroute when ontology drift or benchmark contamination appears.",
        "",
        "11) Reproducibility & Packaging",
        "- Record evidence IDs, benchmark lineage, configuration signatures, and deployment assumptions for every run.",
        "- Export structured methodology, literature graph, dashboard metrics, and final report from the same canonical contracts.",
        "",
        "12) Expected Research Contribution",
        f"- Evidence-grounded contribution clusters: {', '.join(cluster_labels) or 'mission-aligned evidence clusters'}.",
        "- Deliver a retrieval-first, deployment-aware scientific workflow instead of a generic model-training template.",
    ]
    return "\n".join(line for line in sections if line is not None).strip()
