from __future__ import annotations

from typing import Any, Dict, List, Optional

from evidence_intelligence import enrich_references_batch


def _top_titles(refs: List[Dict[str, Any]], limit: int = 4) -> List[str]:
    return [str(r.get("title") or "")[:120] for r in refs[:limit] if str(r.get("title") or "").strip()]


def _append_unique(dst: List[str], values: List[str], limit: int = 6) -> List[str]:
    seen = {str(v).strip().lower() for v in dst}
    for value in values:
        text = str(value or "").strip()
        if not text or text.lower() in seen:
            continue
        dst.append(text[:220])
        seen.add(text.lower())
        if len(dst) >= limit:
            break
    return dst


def build_scientific_gap_intelligence(
    *,
    topic: str,
    ranked_refs: Optional[List[Dict[str, Any]]] = None,
    literature_summary: str = "",
    methodology_bundle: Optional[Dict[str, Any]] = None,
    benchmark_intelligence: Optional[Dict[str, Any]] = None,
    ontology_lock: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    refs = list(ranked_refs or [])[:24]
    enriched = enrich_references_batch(refs, topic) if refs else []
    benchmark_risks = list(((benchmark_intelligence or {}).get("benchmark_risks") or []))
    weak_refs = [r for r in enriched if float(r.get("credibility_score", 0) or 0) < 0.4]
    weak_deploy = [r for r in enriched if bool(r.get("deployment_vague_only"))]
    low_repro = [r for r in enriched if float(r.get("reproducibility_signal", 0) or 0) < 0.35]
    low_rigor = [r for r in enriched if float(r.get("experimental_rigor", 0) or 0) < 0.4]
    low_compute = [
        r for r in enriched if "compute_budget" not in list(r.get("deployment_signals") or []) and "latency_constraints" not in list(r.get("deployment_signals") or [])
    ]
    contradictions = []
    lowered = (literature_summary or "").lower()
    for marker in ("however", "in contrast", "contradict", "mixed evidence", "remains unclear"):
        if marker in lowered:
            contradictions.append(f"Literature summary contains unresolved contradiction marker: '{marker}'.")
    if len({str(r.get('dominant_benchmark_family') or '') for r in enriched if r.get('dominant_benchmark_family')}) > 2:
        contradictions.append("Multiple benchmark families remain active in the same evidence pool; benchmark legitimacy is not yet unified.")

    unresolved_bottlenecks: List[str] = []
    _append_unique(
        unresolved_bottlenecks,
        [
            f"Evidence floor remains limited for {topic[:120]}." if len(enriched) < 8 else "",
            f"Underrepresented methodology ecosystems: {', '.join((methodology_bundle or {}).get('underrepresented_methodologies') or [])}"
            if (methodology_bundle or {}).get("underrepresented_methodologies")
            else "",
        ],
    )

    benchmark_limitations: List[str] = []
    _append_unique(benchmark_limitations, [str(x) for x in benchmark_risks[:6]])
    if weak_refs:
        _append_unique(
            benchmark_limitations,
            [f"Weak authority evidence remains in anchor set: {', '.join(_top_titles(weak_refs, 2))}"],
        )

    deployment_weaknesses: List[str] = []
    if weak_deploy:
        _append_unique(
            deployment_weaknesses,
            [f"Deployment realism is underspecified in: {', '.join(_top_titles(weak_deploy, 3))}"],
        )

    infrastructure_constraints: List[str] = []
    graph = (ontology_lock or {}).get("immutable_ontology_graph") or {}
    infra_lock = (graph.get("infrastructure_assumptions_lock") or {}) if isinstance(graph, dict) else {}
    _append_unique(
        infrastructure_constraints,
        list(infra_lock.get("constraints") or []),
    )
    if not infrastructure_constraints and low_compute:
        _append_unique(
            infrastructure_constraints,
            [f"Compute and serving assumptions are missing from top evidence: {', '.join(_top_titles(low_compute, 3))}"],
        )

    scalability_failures: List[str] = []
    if weak_deploy:
        _append_unique(
            scalability_failures,
            ["Scalability claims are present without explicit throughput, latency, or memory ceilings."],
        )

    robustness_weaknesses: List[str] = []
    if low_rigor:
        _append_unique(
            robustness_weaknesses,
            [f"Experimental rigor is weak in: {', '.join(_top_titles(low_rigor, 3))}"],
        )

    reproducibility_gaps: List[str] = []
    if low_repro:
        _append_unique(
            reproducibility_gaps,
            [f"Reproducibility signals are weak in: {', '.join(_top_titles(low_repro, 3))}"],
        )

    compute_inefficiencies: List[str] = []
    if low_compute:
        _append_unique(
            compute_inefficiencies,
            ["Candidate evidence does not consistently specify compute, memory, or serving budgets."],
        )

    operational_instability: List[str] = []
    if benchmark_risks:
        _append_unique(
            operational_instability,
            [f"Benchmark and deployment risks remain unresolved: {', '.join(str(x) for x in benchmark_risks[:3])}"],
        )

    literature_contradictions: List[str] = []
    _append_unique(literature_contradictions, contradictions)

    categories = {
        "unresolved_scientific_bottlenecks": unresolved_bottlenecks,
        "benchmark_limitations": benchmark_limitations,
        "deployment_weaknesses": deployment_weaknesses,
        "infrastructure_constraints": infrastructure_constraints,
        "scalability_failures": scalability_failures,
        "robustness_weaknesses": robustness_weaknesses,
        "reproducibility_gaps": reproducibility_gaps,
        "compute_inefficiencies": compute_inefficiencies,
        "operational_instability": operational_instability,
        "literature_contradictions": literature_contradictions,
    }
    non_empty = sum(1 for values in categories.values() if values)
    complete = non_empty >= 7 and bool(unresolved_bottlenecks or benchmark_limitations or literature_contradictions)
    summary_lines = [
        "Scientific gap intelligence:",
        f"- evidence_refs: {len(enriched)}",
        f"- categories_populated: {non_empty}/10",
    ]
    for key, values in categories.items():
        if values:
            summary_lines.append(f"- {key.replace('_', ' ')}: {'; '.join(values[:2])}")
    return {
        **categories,
        "complete": complete,
        "category_count": non_empty,
        "summary_markdown": "\n".join(summary_lines),
    }


def gap_intelligence_complete(gap_intelligence: Optional[Dict[str, Any]]) -> bool:
    return bool((gap_intelligence or {}).get("complete"))


def summarize_gap_intelligence_for_planner(gap_intelligence: Optional[Dict[str, Any]]) -> str:
    if not gap_intelligence:
        return ""
    summary = str((gap_intelligence or {}).get("summary_markdown") or "").strip()
    if not summary:
        return ""
    return f"Structured gap intelligence (must be resolved before methodology generation):\n{summary}"
