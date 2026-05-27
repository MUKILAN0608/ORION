"""
Reuse ranked literature from vNext step 2 — no second retrieval, no duplicate Gemini by default.
"""

from __future__ import annotations

import os
from typing import Any, Dict, List, Optional


def pipeline_literature_reuse_enabled() -> bool:
    try:
        from config.pipeline_performance import pipeline_reuse_step2_literature

        return pipeline_reuse_step2_literature()
    except ImportError:
        return os.getenv("ORION_REUSE_PIPELINE_LITERATURE", "true").strip().lower() in {
            "1",
            "true",
            "yes",
            "on",
        }


def build_pipeline_literature_digest(
    topic: str,
    ranked_refs: List[Dict[str, Any]],
    *,
    methodology_bundle: Optional[Dict[str, Any]] = None,
    literature_intelligence: Optional[Dict[str, Any]] = None,
    max_papers: int = 12,
) -> str:
    """Publication-style extractive digest from stabilized ranked refs (ontology-native depth)."""
    refs = list(ranked_refs or [])[: max(1, max_papers)]
    if not refs:
        return (
            "Literature digest: no ranked references available after stabilization. "
            "Check literature retrieval and ontology filters."
        )

    try:
        from integrations.literature.deep_literature_intelligence import enrich_reference_depth_fields
    except ImportError:
        enrich_reference_depth_fields = None  # type: ignore

    lines = [
        "Literature digest grounded in the validated ranked corpus.",
        f"Topic: {topic}",
        f"Papers: {len(refs)}",
        "",
    ]

    bundle = methodology_bundle or {}
    brief = str(bundle.get("gap_novelty_brief") or "").strip()
    if brief:
        lines.append("## Methodology cluster intelligence")
        lines.append(brief[:3500])
        lines.append("")

    clusters = bundle.get("clusters") or literature_intelligence.get("literature_clusters") if literature_intelligence else []
    if clusters:
        lines.append("## Cluster summary")
        for c in clusters[:6]:
            if isinstance(c, dict):
                lines.append(f"- [{c.get('count', 0)}] {c.get('label', '')}")
        lines.append("")

    lines.append("## Paper-wise scientific intelligence")
    for i, ref in enumerate(refs, 1):
        row = dict(ref)
        if enrich_reference_depth_fields:
            row = enrich_reference_depth_fields(row, topic)
        title = str(row.get("title") or "Not specified")
        lines.append(f"### Paper {i}: {title[:200]}")
        fields = (
            ("Scientific objective", "scientific_objective"),
            ("Architecture", "architecture_reasoning"),
            ("Representation", "representation_learning"),
            ("Optimization", "optimization_strategy"),
            ("Benchmark protocol", "benchmark_protocol"),
            ("Deployment assumptions", "deployment_context"),
            ("Infrastructure constraints", "hardware_constraints"),
            ("Computational tradeoffs", "computational_tradeoffs"),
            ("Robustness", "robustness_characteristics"),
            ("Failure modes", "failure_modes"),
            ("Scientific limitations", "limitations"),
            ("Remaining research gaps", "remaining_research_gap"),
        )
        for label, key in fields:
            val = str(row.get(key) or "").strip()
            if val and len(val) > 12:
                lines.append(f"- {label}: {val[:420]}")
        meth = str(row.get("methodology") or row.get("methodology_family") or "")
        if meth:
            lines.append(f"- Methodology lineage: {meth[:200]}")
        lines.append("")

    if literature_intelligence:
        lines.append("## Corpus signals")
        lines.append(
            f"- Mean credibility: {literature_intelligence.get('mean_credibility', 'n/a')}; "
            f"evidence strength: {literature_intelligence.get('mean_evidence_strength', 'n/a')}"
        )
        sat = literature_intelligence.get("research_saturation_estimate")
        nov = literature_intelligence.get("novelty_class_estimate")
        if sat is not None:
            lines.append(f"- Saturation estimate: {sat}; novelty class: {nov}")
        under = literature_intelligence.get("underrepresented_methodologies") or bundle.get(
            "underrepresented_methodologies"
        )
        if under:
            lines.append(f"- Underrepresented methodology families (gap candidates): {', '.join(under[:4])}")
        lines.append("")

    lines.append(
        "Note: Treat the per-paper evidence fields and underrepresented methodology families as the primary basis for gap and novelty reasoning."
    )
    return "\n".join(lines)


def fetch_and_summarize_from_pipeline(
    topic: str,
    ranked_refs: List[Dict[str, Any]],
    *,
    methodology_bundle: Optional[Dict[str, Any]] = None,
    literature_intelligence: Optional[Dict[str, Any]] = None,
    past_context: str = "",
    max_results: Optional[int] = None,
    include_historical_context: bool = False,
) -> str:
    """Step-4 literature without re-running retrieve_evidence_bundle."""
    cap = max_results
    if cap is None:
        try:
            from config.pipeline_performance import literature_summary_cap

            cap = literature_summary_cap()
        except ImportError:
            cap = int(os.getenv("ORION_LITERATURE_SUMMARY_MAX", "12"))
    digest = build_pipeline_literature_digest(
        topic,
        ranked_refs,
        methodology_bundle=methodology_bundle,
        literature_intelligence=literature_intelligence,
        max_papers=cap,
    )
    use_gemini = os.getenv("ORION_LITERATURE_GEMINI_ON_REUSE", "false").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }
    if use_gemini and ranked_refs:
        try:
            from agents.literature_agent import literature_agent

            return literature_agent(topic, max_results=min(cap, 8))
        except Exception:
            pass
    if include_historical_context and past_context and past_context.strip():
        return f"Historical Context:\n{past_context}\n\nLatest Literature Summary:\n{digest}"
    return digest
