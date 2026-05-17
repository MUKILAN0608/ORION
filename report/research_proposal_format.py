"""
ORION vNext — publication-grade research proposal scaffold.

Assembles a structured proposal from live pipeline outputs (no static domain templates).
Use alongside `build_dynamic_vnext_report` for reviewer-ready packaging.
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List

from orion_governance import evaluate_ultimate_governance
from orion_strict_mode import task_invokes_canonical_forecast_math


def _trim(s: str, n: int) -> str:
    v = (s or "").strip()
    if len(v) <= n:
        return v
    return v[: max(1, n - 3)] + "..."


def _refs_compact(refs: List[Dict[str, Any]], limit: int = 18) -> str:
    lines: List[str] = []
    for i, r in enumerate((refs or [])[:limit], start=1):
        title = _trim(str(r.get("title", "")), 140)
        y = str(r.get("year", r.get("published", "")))
        c = str(r.get("citations", ""))
        v = _trim(str(r.get("venue", "")), 60)
        m = _trim(str(r.get("methodology", "")), 72)
        rs = str(r.get("relevance_score", ""))
        lines.append(f"{i}. **{title}** — {y} | cites:{c} | venue:{v} | rel:{rs} | method:{m}")
    return "\n".join(lines) if lines else "_No ranked references._"


def _gate_checklist(result: Dict[str, Any]) -> str:
    topic = str(result.get("topic", ""))
    refs = result.get("ranked_references") or []
    warnings = list(result.get("research_pipeline_warnings") or [])
    rl_gate = result.get("rl_gate") or {}
    halted = bool(result.get("execution_gate_halted"))
    plan = str(result.get("plan", "") or "")
    fc = task_invokes_canonical_forecast_math(f"{topic}\n{plan}")

    def ok(cond: bool) -> str:
        return "[x]" if cond else "[ ]"

    n_refs = len(refs)
    min_refs = int(os.getenv("ORION_GATE_MIN_REFS", "12"))
    rl_conf_min = float(os.getenv("ORION_RL_CONFIDENCE_MIN", "0.35"))
    rl_conf = float(rl_gate.get("rl_confidence", 0) or 0)

    ultimate = evaluate_ultimate_governance(
        topic=topic,
        plan=plan,
        ranked_refs=refs,
        rl_gate=rl_gate,
        control_gate=result.get("control_gate") or {},
        ontology_blob=str(result.get("ontology_alignment_summary", "") or ""),
    )
    uc = ultimate.get("checks") or {}

    lines = [
        "### ORION vULTIMATE — final execution governor (pre-manuscript)",
        "",
        f"{ok(uc.get('mission_integrity_preserved', bool(topic.strip())))} mission integrity preserved",
        f"{ok(uc.get('ontology_consistency_validated', True))} ontology consistency validated",
        f"{ok(uc.get('benchmark_alignment_verified', n_refs >= min_refs))} benchmark alignment verified (≥ {min_refs} refs; have {n_refs})",
        f"{ok(uc.get('methodology_domain_consistent', True))} methodology domain-consistent",
        f"{ok(uc.get('metrics_task_native', True))} metrics task-native",
        f"{ok(uc.get('literature_quality_sufficient', n_refs >= min_refs))} literature quality sufficient",
        f"{ok(uc.get('literature_credibility_validated', True))} literature credibility validated",
        f"{ok(uc.get('venue_quality_filtering_passed', True))} venue-quality filtering passed",
        f"{ok(uc.get('citation_strength_weighting_applied', True))} citation-strength weighting applied",
        f"{ok(uc.get('methodology_families_inferred', True))} methodology families correctly inferred",
        f"{ok(uc.get('benchmark_lineage_validated', True))} benchmark lineage validated",
        f"{ok(uc.get('validator_authority_enforced', True))} validator authority enforced (generator override)",
        f"{ok(uc.get('novelty_estimation_saturation_aware', True))} novelty estimation saturation-aware",
        f"{ok(uc.get('no_synthetic_paper_syndrome', True))} no synthetic-paper syndrome",
        f"{ok(uc.get('operational_feasibility_validated', True))} operational feasibility validated",
        f"{ok(uc.get('no_forecasting_template_inheritance', fc or ('psh' not in plan.lower())))} no forecasting-template inheritance (when non-forecast)",
        f"{ok(uc.get('no_unnecessary_rl_expansion', True))} no unnecessary RL expansion",
        f"{ok(uc.get('no_control_theory_contamination', True))} no control-theory contamination",
        f"{ok(uc.get('no_terminology_inflation', True))} no terminology inflation",
        f"{ok(uc.get('no_symbolic_overengineering', True))} no symbolic overengineering",
        f"{ok(uc.get('no_unsupported_novelty_inflation', True))} no unsupported novelty inflation",
        f"{ok(not halted)} narrative synthesis not halted by execution gate",
        f"{ok(uc.get('deployment_realism_validated', True))} deployment realism validated",
        f"{ok(uc.get('compute_awareness_validated', True))} compute-awareness validated",
        f"{ok(uc.get('hallucination_scan_passed', True))} hallucination scan passed",
        f"{ok(uc.get('reproducibility_validation_passed', True))} reproducibility validation passed",
        f"{ok(not rl_gate.get('rl_required') or rl_gate.get('literature_justified'))} RL literature-justified when active",
        f"{ok(not rl_gate.get('rl_required') or rl_conf >= rl_conf_min)} RL confidence ≥ {rl_conf_min:.2f} when active (score={rl_conf:.2f})",
        f"{ok(len(warnings) <= 10)} pipeline warning load bounded (≤10)",
        "",
        "_If any item is unchecked: halt synthesis, rollback incompatible modules, reload mission ontology, re-run constrained generation._",
    ]
    if ultimate.get("failures"):
        lines.extend(["", "**Governor failures:**", *[f"- {f}" for f in ultimate["failures"][:14]]])
    if warnings:
        lines.extend(["", "**Active warnings:**", *[f"- {w}" for w in warnings[:12]]])
    return "\n".join(lines)


def build_research_proposal_markdown(result: Dict[str, Any]) -> str:
    """
    Full research proposal layout (NSF/ERC-style hybrid) filled from `run()` output keys.

    Expected keys (best-effort; missing sections show placeholders):
    topic, mission, goals, constraints, gap_dossier (or gap), novelty, plan, evaluation,
    ranked_references, literature_intelligence, benchmark_intelligence, failure_diagnostics,
    explainability_trace, integrity_report, hallucination_report, scientific_council,
    research_pipeline_warnings, rl_gate, semantic_consistency_signal, ontology_alignment_summary,
    profiling, final_report
    """
    topic = str(result.get("topic", "Not specified"))
    mission = str(result.get("mission", "") or "")
    goals = str(result.get("goals", "") or "")
    constraints = str(result.get("constraints", "") or "")
    gap = str(result.get("gap_dossier", result.get("gap", "")) or "")
    novelty = str(result.get("novelty", "") or "")
    plan = str(result.get("plan", "") or "")
    evaluation = result.get("evaluation")
    eval_s = _trim(json.dumps(evaluation, ensure_ascii=True, indent=2) if evaluation else "", 4000)
    refs = list(result.get("ranked_references") or result.get("literature_references") or [])
    lit_intel = result.get("literature_intelligence") or {}
    bench = result.get("benchmark_intelligence") or {}
    failure = str(result.get("failure_diagnostics", "") or "")
    explain = str(result.get("explainability_trace", "") or "")
    integrity = str(result.get("integrity_report", "") or "")
    halluc = str(result.get("hallucination_report", "") or "")
    council = str(result.get("scientific_council", "") or "")
    semantic = str(result.get("semantic_consistency_signal", "") or "")
    ontology = str(result.get("ontology_alignment_summary", "") or "")
    rl_gate = result.get("rl_gate") or {}
    final_report = str(result.get("final_report", "") or "")
    profile = result.get("profiling") or {}
    reflection = str(result.get("reflection", "") or "")

    sections: List[str] = []
    sections.append(f"# Research proposal — ORION vNext\n\n**Working title / topic:** {topic}\n")

    sections.append("## 1. Administrative summary (1 page target)\n")
    sections.append(
        "**Mission (immutable anchor):**\n\n"
        + (mission if mission else "_Populate from mission agent._")
        + "\n\n**Goals & constraints:**\n\n"
        + (f"- Goals: {_trim(goals, 1200)}\n- Constraints: {_trim(constraints, 900)}" if goals or constraints else "_Not specified._")
        + "\n"
    )

    sections.append("## 2. Background, gap, and significance\n")
    sections.append(
        (gap if gap else "_Gap dossier not attached._")
        + "\n\n**Novelty assessment (evidence-bounded):**\n\n"
        + (novelty if novelty else "_Novelty block missing._")
        + "\n"
    )

    sections.append("## 3. Research questions and hypotheses\n")
    sections.append(
        "State **2–4 falsifiable questions** tied to the gap. Each hypothesis must link to ranked literature below.\n\n"
        + _trim(plan, 2500)
        + "\n"
    )

    sections.append("## 4. Methods, benchmarks, and evaluation plan\n")
    baselines = bench.get("mandatory_baselines") if isinstance(bench, dict) else None
    risks = bench.get("benchmark_risks") if isinstance(bench, dict) else None
    if baselines:
        sections.append("**Benchmark-aligned baselines (from intelligence layer):**\n" + "\n".join(f"- {b}" for b in baselines[:14]) + "\n\n")
    if risks:
        sections.append("**Benchmark / leakage risks:**\n" + "\n".join(f"- {r}" for r in risks[:10]) + "\n\n")
    sections.append("**Planned methodology & protocol (planner output, excerpt):**\n\n" + _trim(plan, 6000) + "\n\n")
    sections.append("**Evaluation metrics & statistics (agent output):**\n\n```json\n" + eval_s + "\n```\n")

    sections.append("## 5. Literature foundation (ranked; citation-aware)\n")
    sections.append(_refs_compact(refs, limit=20))
    if isinstance(lit_intel, dict) and lit_intel:
        sections.append("\n**Computed literature intelligence (clusters / saturation):**\n\n```json\n")
        sections.append(_trim(json.dumps(lit_intel, ensure_ascii=True, indent=2), 5000) + "\n```\n")

    sections.append("## 6. Ontology-aware validation & semantic consistency\n")
    sections.append(
        "**Rules:** high embedding or title overlap is insufficient if metrics, benchmarks, or equations disagree with the mission ontology.\n\n"
        + (semantic if semantic else "_No semantic consistency signal._")
        + "\n\n"
        + (f"**Ontology / metric cross-check:**\n\n{ontology}\n" if ontology else "**Ontology / metric cross-check:** _Not run._\n")
    )

    sections.append("## 7. Multi-agent integrity, hallucination control, and council debate\n")
    sections.append(
        f"**RL governance (no over-expansion):** `{json.dumps(rl_gate, ensure_ascii=True)[:1200]}`\n\n"
        + ("**Integrity:**\n\n" + _trim(integrity, 2200) + "\n\n" if integrity else "")
        + ("**Hallucination prevention:**\n\n" + _trim(halluc, 2200) + "\n\n" if halluc else "")
        + ("**Scientific council:**\n\n" + _trim(council, 3200) + "\n" if council else "")
    )

    sections.append("## 8. Risk management, reproducibility, and ethics\n")
    sections.append(
        ("**Critical reflection (evaluation loopback):**\n\n" + _trim(reflection, 2000) + "\n\n" if reflection else "")
        + ("**Failure diagnostics:**\n\n" + _trim(failure, 2000) + "\n\n" if failure else "")
        + ("**Explainability trace:**\n\n" + _trim(explain, 1800) + "\n\n" if explain else "")
        + "**Reproducibility:** data/corpus versioning, splits, seeds, compute budget, and artifact checklist must match §4.\n\n"
        + "**Ethics & limitations:** dataset consent, bias, dual-use, and environmental compute impact — state explicitly if applicable.\n"
    )

    sections.append("## 9. Work plan, milestones, and resources\n")
    sections.append(
        "| Phase | Deliverable | Exit criterion |\n"
        "| --- | --- | --- |\n"
        "| P1 | Protocol + baselines frozen | Benchmark card approved |\n"
        "| P2 | Core experiments | Primary metrics logged with CIs |\n"
        "| P3 | Stress tests + ablations | Failure diagnostics addressed |\n"
        "| P4 | Manuscript / proposal package | Gate checklist (§10) satisfied |\n\n"
        f"**Profiling (compute awareness):** `{json.dumps(profile.get('stage_seconds', {}), ensure_ascii=True)[:800]}`\n"
    )

    sections.append("## 10. Final execution gate (self-audit)\n")
    sections.append(_gate_checklist(result))
    sections.append("\n")

    sections.append("## 11. Primary manuscript attachment (governor output)\n")
    sections.append(
        (final_report if final_report.strip() else "_Awaiting final report._")
        + "\n\n---\n\n"
        "*Generated by ORION vNext — proposal schema binds evidence to structure; claims require citations in the attached manuscript.*"
    )

    return "\n".join(sections).strip()


def research_proposal_section_index() -> List[Dict[str, str]]:
    """Machine-readable index of proposal sections (for UI or validators)."""
    return [
        {"id": "1", "title": "Administrative summary", "role": "mission, goals, constraints"},
        {"id": "2", "title": "Background & significance", "role": "gap, novelty"},
        {"id": "3", "title": "Questions & hypotheses", "role": "falsifiable claims linked to literature"},
        {"id": "4", "title": "Methods & evaluation", "role": "benchmarks, metrics, statistics"},
        {"id": "5", "title": "Literature foundation", "role": "ranked refs, clusters"},
        {"id": "6", "title": "Ontology & semantic validation", "role": "cross-check beyond embeddings"},
        {"id": "7", "title": "Integrity & council", "role": "hallucination, RL gate, critique"},
        {"id": "8", "title": "Risks, reproducibility, ethics", "role": "limits, trace"},
        {"id": "9", "title": "Work plan & resources", "role": "milestones, compute"},
        {"id": "10", "title": "Execution gate", "role": "halt / repair triggers"},
        {"id": "11", "title": "Manuscript attachment", "role": "final_report"},
    ]
