from __future__ import annotations

import json
from typing import Any, Dict, List

from report.research_proposal_format import build_research_proposal_markdown


def _trim(s: str, n: int) -> str:
    v = (s or "").strip()
    if len(v) <= n:
        return v
    return v[: max(1, n - 3)] + "..."


def _refs_table(refs: List[Dict[str, Any]], limit: int = 12) -> str:
    lines = [
        "| Title | Year | Citations | Relevance | Venue |",
        "| --- | ---: | ---: | ---: | --- |",
    ]
    for r in (refs or [])[:limit]:
        title = str(r.get("title", "Unknown")).replace("|", "\\|")
        year = str(r.get("year", r.get("published", "")))
        cites = str(r.get("citations", ""))
        rel = str(r.get("relevance_score", ""))
        venue = _trim(str(r.get("venue", "")), 40).replace("|", "\\|")
        lines.append(f"| {_trim(title, 72)} | {year} | {cites} | {rel} | {venue} |")
    if len(lines) == 2:
        lines.append("| (no ranked references after filters) | | | | |")
    return "\n".join(lines)


def build_dynamic_vnext_report(result: Dict[str, Any]) -> str:
    """
    Evidence-anchored structured view built only from pipeline outputs.
    Replaces legacy hardcoded section templates that caused cross-topic contamination.
    """
    topic = str(result.get("topic", "Not specified"))
    mission = _trim(str(result.get("mission", "")), 1200)
    goals = _trim(str(result.get("goals", "")), 800)
    constraints = str(result.get("constraints", "") or "")
    routed = result.get("routed_domain_agents") or []
    refs = result.get("ranked_references") or result.get("literature_references") or []
    lit_intel = result.get("literature_intelligence") or {}
    bench = result.get("benchmark_intelligence") or {}
    profiling = result.get("profiling") or {}
    stages = profiling.get("stage_seconds") or {}
    semantic = str(result.get("semantic_consistency_signal", "") or "")
    novelty_val = str(result.get("novelty_validation", "") or "")
    explain = str(result.get("explainability_trace", "") or "")
    failure = str(result.get("failure_diagnostics", "") or "")
    integrity = str(result.get("integrity_report", "") or "")
    halluc = str(result.get("hallucination_report", "") or "")
    council = str(result.get("scientific_council", "") or "")
    warnings = result.get("research_pipeline_warnings") or []

    exec_summary = str(result.get("executive_summary", "") or "")
    final_report = str(result.get("final_report", "") or "")

    lines: List[str] = []
    lines.append("# ORION structured synthesis (dynamic)")
    lines.append("")
    lines.append("This document is assembled from live pipeline outputs (not a static domain template).")
    lines.append("")
    lines.append("## 1. Topic and mission")
    lines.append(f"- **Topic:** {topic}")
    if goals:
        lines.append(f"- **Stated goals:** {_trim(goals, 900)}")
    if constraints.strip():
        lines.append(f"- **Constraints:** {_trim(constraints, 600)}")
    if mission:
        lines.append("")
        lines.append("### Mission block")
        lines.append(mission)
    lines.append("")
    lines.append("## 2. Routing and agents")
    lines.append("- **Routed domain experts:** " + (", ".join(str(x) for x in routed[:16]) or "(none)"))
    lines.append("")
    lines.append("## 3. Literature (ranked; recency-filtered upstream)")
    lines.append(_refs_table(list(refs), limit=14))
    if isinstance(lit_intel, dict) and lit_intel:
        lines.append("")
        lines.append("### Literature intelligence (computed)")
        lines.append("```json")
        lines.append(_trim(json.dumps(lit_intel, ensure_ascii=True, indent=2), 6000))
        lines.append("```")
    lines.append("")
    lines.append("## 4. Benchmarks and rigor hooks")
    baselines = bench.get("mandatory_baselines") if isinstance(bench, dict) else None
    risks = bench.get("benchmark_risks") if isinstance(bench, dict) else None
    if baselines:
        lines.append("- **Mandatory baselines:** " + "; ".join(str(x) for x in baselines[:12]))
    if risks:
        lines.append("- **Benchmark risks:** " + "; ".join(str(x) for x in risks[:10]))
    lines.append("")
    lines.append("## 5. Semantic consistency and novelty")
    if semantic.strip():
        lines.append(_trim(semantic, 1400))
    else:
        lines.append("_No semantic consistency signal recorded._")
    lines.append("")
    if novelty_val.strip():
        lines.append(_trim(novelty_val, 2000))
    lines.append("")
    lines.append("## 6. Explainability and failure diagnostics")
    if explain.strip():
        lines.append(_trim(explain, 1600))
    lines.append("")
    if failure.strip():
        lines.append(_trim(failure, 1600))
    lines.append("")
    lines.append("## 7. Publication-grade research proposal (ORION schema)")
    proposal_md = str(result.get("research_proposal_markdown") or "").strip()
    if not proposal_md:
        proposal_md = build_research_proposal_markdown(result)
    lines.append(_trim(proposal_md, 18000))
    lines.append("")
    lines.append("## 8. Integrity, hallucination checks, scientific council")
    if integrity.strip():
        lines.append("### Integrity")
        lines.append(_trim(integrity, 2200))
    if halluc.strip():
        lines.append("")
        lines.append("### Hallucination prevention")
        lines.append(_trim(halluc, 2200))
    if council.strip():
        lines.append("")
        lines.append("### Scientific council (parallel critique)")
        lines.append(_trim(council, 3200))
    lines.append("")
    lines.append("## 9. Execution profile")
    lines.append(f"- **Stage timings (seconds):** `{json.dumps(stages, ensure_ascii=True)}`")
    lines.append(f"- **Memory MB (best-effort):** {profiling.get('memory_mb')}")
    lines.append(f"- **CPU percent (best-effort):** {profiling.get('cpu_percent')}")
    lines.append("")
    if warnings:
        lines.append("## 10. Pipeline warnings")
        for w in warnings:
            lines.append(f"- {w}")
        lines.append("")
    lines.append("## 11. Governor report (primary manuscript artifact)")
    lines.append(_trim(final_report, 12000) if final_report.strip() else "_No final report text was returned._")
    lines.append("")
    if exec_summary.strip():
        lines.append("## 12. Executive summary (model-generated)")
        lines.append(_trim(exec_summary, 3500))
    return "\n".join(lines).strip()
