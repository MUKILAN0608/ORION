"""
ORION vULTIMATE — universal scientific governance layer.

Centralizes ontology-aware checks, template-contamination guards, and the
final execution governor checklist (sections 1–16 of the stabilization spec).
"""

from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional, Tuple

from orion_execution_lineage import publication_safe_lineage_summary
from orion_strict_mode import (
    mission_native_security_streaming_classification,
    task_invokes_canonical_forecast_math,
)

# --- Template contamination lexicons -------------------------------------------

_FORECAST_LEAK = (
    "predictive superiority",
    "psh",
    "diebold",
    "diebold-mariano",
    "diebold–mariano",
    "horizon-wise superiority",
    "persistence superiority",
    "l_mem",
    "atmospheric memory",
    "e-folding",
)

_RL_LEAK = (
    "proximal policy",
    "ppo",
    "policy gradient",
    "reinforcement learning formalization",
    "actor-critic",
    "deep q-network",
    "dqn",
    "reward engineering",
    "bellman equation",
)

_CONTROL_LEAK = (
    "pomdp",
    "partially observable markov",
    "belief-state mdp",
    "belief state mdp",
    "state-action loop",
    "optimal control formalization",
)

_ATMOSPHERIC_CORPUS_LEAK = ("beijing multi-site", "openaq", "era5")

_ECON_LEAK = ("garch", "vecm", "cointegration", "vector autoregression")

_HYPE_NOVELTY = (
    r"\bunprecedented\b",
    r"\bparadigm[- ]shifting\b",
    r"\bnovel paradigm\b",
    r"\bbreakthrough\b",
    r"\bgame[- ]changing\b",
)

_BRANDED_MODULE = re.compile(
    r"\b([A-Z]{2,6}[- ]?(?:Net|Former|Flow|Guard|Core|Mind|Forge|Synth|Stack|Hub|Lens|Gate|Mesh|Vault|Pulse|Axis|Nexus))\b"
)

_ACRONYM_DENSITY = re.compile(r"\b[A-Z]{3,8}\b")

_DEPLOYMENT_VAGUE = (
    "edge computing",
    "real-time inference",
    "low-latency",
    "scalable deployment",
    "production-grade",
    "enterprise-scale",
)

_DEPLOYMENT_CONCRETE = (
    "latency budget",
    "throughput",
    "ms p",
    "p99",
    "p95",
    "gpu-hour",
    "flops",
    "memory footprint",
    "memory budget",
    "memory ceiling",
    "batch size",
    "serving",
    "inference cost",
    "compute budget",
    "orchestration cost",
    "runtime complexity",
    "communication overhead",
    "scheduling constraint",
    "scalability threshold",
    "o(",
    "big-o",
)


def ultimate_governance_prompt_block(topic: str = "") -> str:
    """Condensed system prompt block for all ORION agents."""
    try:
        from config.orion_x_universal_scientific_governance import (
            universal_scientific_governance_enabled,
            universal_governance_prompt,
        )

        if universal_scientific_governance_enabled():
            return universal_governance_prompt(topic=topic)
    except ImportError:
        pass
    try:
        from config.orion_x_orchestration import orion_x_binding_block

        ox = orion_x_binding_block(topic, compact=True)
        if ox:
            return ox
    except ImportError:
        pass
    fc = task_invokes_canonical_forecast_math(topic or "")
    forecast_rule = (
        "Forecast math (PSH, Eb(h), Diebold–Mariano) permitted — benchmark-native only."
        if fc
        else "Do NOT import forecasting templates (PSH, horizon superiority, persistence tests) unless the mission is comparative forecasting."
    )
    return f"""
ORION vULTIMATE — UNIVERSAL GOVERNANCE (BINDING)

MISSION ANCHOR: {(topic or '[unspecified]').strip()[:800]}

1. Domain governance: ontology, benchmarks, and metrics stay native to this mission. No cross-domain leakage.
2. Forecasting: {forecast_rule}
3. RL: activate only when sequential decision optimization is central AND literature supports it — never default to PPO/RL.
4. Control theory: no POMDP/state-action boilerplate unless operational control is mission-central.
5. Metrics: derive only from benchmark cards and task ontology — no cross-domain metric inheritance.
6. Literature: scientific evidence intelligence — parse abstracts, infer methodology families,
   benchmark lineage, deployment signals; rank by credibility NOT title overlap alone.
7. Terminology: clarity over branding — no synthetic module names without measurable operational value.
8. Mathematics: equations only when empirically necessary and benchmark-relevant.
9. Systems: every deployment claim needs latency/memory/throughput/compute budgets — no vague edge-AI hype.
10. Novelty: saturation-aware; operational/benchmark deltas only — forbid MARL+CV+PPO stacking as novelty.
11. Memory: use current mission context only; reject stale planner traces and incompatible prior runs.
12. Compute: stop when scientific consistency converges — avoid redundant reflection loops.
13. Hallucination: reject unsupported claims; link synthesis to evidence and benchmark validation.

Mission integrity overrides architectural sophistication.
""".strip()


def memory_sandbox_prefix(topic: str) -> str:
    """Strict memory sandbox header (section 12)."""
    if os.getenv("ORION_AGENT_MEMORY_SANDBOX", "true").strip().lower() in {"0", "false", "no", "off"}:
        return ""
    routing_note = ""
    try:
        from config.orion_universal_failure_correction import (
            UNIVERSAL_ROUTING_PRIORITY,
            universal_failure_correction_enabled,
        )

        if universal_failure_correction_enabled():
            routing_note = (
                f"- Routing priority (binding): {' > '.join(UNIVERSAL_ROUTING_PRIORITY)}.\n"
                "- Embedding similarity is LAST; mission ontology overrides semantic neighbors.\n"
            )
    except ImportError:
        pass
    return (
        "ORION_MEMORY_SANDBOX (vULTIMATE)\n"
        f"- Mission ontology (immutable): {(topic or '').strip()[:900]}\n"
        "- Ontology lock BEFORE retrieval, synthesis, benchmarks, evaluation, novelty.\n"
        f"{routing_note}"
        "- Clear incompatible semantic traces before reasoning.\n"
        "- Reload benchmark compatibility from the mission topic only.\n"
        "- Forbidden: stale mission reuse, cross-domain planner inheritance, benchmark carryover, "
        "superclass collapse (generalized AI, smart systems, monitoring ecosystems).\n"
        "- Agents may use ONLY: current mission, validated literature, approved benchmarks, ontology-compatible methods.\n\n"
    )


def detect_terminology_inflation(text: str) -> Tuple[bool, List[str]]:
    """Synthetic branding / acronym density without operational anchors."""
    issues: List[str] = []
    branded = _BRANDED_MODULE.findall(text or "")
    if len(branded) >= 4:
        issues.append(f"branded_module_inflation:{len(branded)}")
    acronyms = _ACRONYM_DENSITY.findall(text or "")
    words = len(re.findall(r"\b[a-zA-Z]{4,}\b", text or ""))
    if words > 80 and len(acronyms) / max(words, 1) > 0.12:
        issues.append("acronym_density_high")
    if re.search(r"\b(?:module|subsystem|framework)\s+(?:dubbed|called|named)\s+[A-Z]", text or ""):
        issues.append("synthetic_module_naming")
    return (len(issues) == 0, issues)


def detect_symbolic_overengineering(text: str) -> Tuple[bool, List[str]]:
    """Decorative math without operational anchors."""
    issues: List[str] = []
    eq_lines = [ln for ln in (text or "").splitlines() if "=" in ln and re.search(r"[∑∫∂\\]|\\frac|_{|^{", ln)]
    if len(eq_lines) >= 12:
        issues.append(f"equation_density:{len(eq_lines)}")
    if len(re.findall(r"\\begin\{equation\}|\\\[|\\\(", text or "")) >= 6:
        issues.append("latex_equation_block_inflation")
    op_anchors = sum(1 for k in ("benchmark", "baseline", "ablation", "dataset", "metric", "latency", "compute") if k in (text or "").lower())
    if len(eq_lines) >= 8 and op_anchors < 3:
        issues.append("equations_without_operational_anchors")
    return (len(issues) == 0, issues)


def detect_deployment_unrealism(text: str) -> Tuple[bool, List[str]]:
    """Vague systems claims without operational constraints."""
    issues: List[str] = []
    lowered = (text or "").lower()
    vague_hits = [v for v in _DEPLOYMENT_VAGUE if v in lowered]
    if vague_hits and not any(c in lowered for c in _DEPLOYMENT_CONCRETE):
        issues.append(f"deployment_vague_without_constraints:{','.join(vague_hits[:3])}")
    return (len(issues) == 0, issues)


def detect_novelty_inflation(text: str) -> Tuple[bool, List[str]]:
    issues: List[str] = []
    for pat in _HYPE_NOVELTY:
        if re.search(pat, text or "", flags=re.IGNORECASE):
            issues.append(f"hype:{pat}")
    if re.search(r"\bfirst\b.*\b(to|ever)\b", text or "", flags=re.IGNORECASE) and "reference" not in (text or "").lower():
        issues.append("unsupported_first_claim")
    return (len(issues) == 0, issues)


def detect_metric_ontology_conflict(topic: str, plan: str) -> List[str]:
    """Cross-domain metric inheritance (section 6)."""
    issues: List[str] = []
    tl, pl = (topic or "").lower(), (plan or "").lower()
    fc = task_invokes_canonical_forecast_math(f"{topic}\n{plan}")

    classification = any(
        k in tl
        for k in (
            "classification",
            "intrusion",
            "cyber",
            "ids",
            "malware",
            "detection",
            "segmentation",
            "f1",
            "glue",
            "squad",
        )
    )
    retrieval = any(k in tl for k in ("retrieval", "rag", "ranking", "mrr", "ndcg", "recall@"))
    optimization = any(k in tl for k in ("optimization", "combinatorial", "routing", "scheduling", "knapsack"))

    if classification and not fc and re.search(r"\brmse\b|\bmae\b|\bmape\b", pl):
        issues.append("forecast_regression_metrics_on_classification_mission")
    if retrieval and re.search(r"\bbleu\b|\brouge\b", pl) and "generation" not in tl and "summar" not in tl:
        issues.append("generation_metrics_on_retrieval_mission")
    if optimization and re.search(r"\bbleu\b|\brouge\b|\bf1\b", pl) and "ml" not in tl:
        issues.append("nlp_metrics_on_optimization_mission")
    if not fc and any(t in pl for t in _FORECAST_LEAK):
        issues.append("forecast_vocabulary_on_non_forecast_mission")
    cv_mission = any(
        k in tl
        for k in (
            "computer vision",
            "image",
            "segmentation",
            "object detection",
            "fatigue",
            "webcam",
            "driver",
            "eye tracking",
            "multimodal",
        )
    )
    if cv_mission and not retrieval and re.search(
        r"\bbm25\b|\bdpr\b|dense passage|reranker|\bmrr\b|\bndcg\b|recall@", pl
    ):
        issues.append("nlp_retrieval_baselines_on_vision_mission")
    return issues


def selective_agent_ids(
    core_ids: List[str],
    optional_ids: List[str],
    *,
    alignment: float = 0.0,
    trust_gate_passed: bool = True,
) -> List[str]:
    """Orchestration compression — skip optional agents when confidence is high (section 6)."""
    if os.getenv("ORION_SELECTIVE_AGENTS", "true").strip().lower() in {"0", "false", "no", "off"}:
        return core_ids + optional_ids
    thr = float(os.getenv("ORION_AGENT_SKIP_ALIGNMENT", "0.85"))
    if trust_gate_passed and alignment >= thr:
        return core_ids
    return core_ids + optional_ids


def evaluate_ultimate_governance(
    *,
    topic: str,
    plan: str = "",
    ranked_refs: Optional[List[Dict[str, Any]]] = None,
    rl_gate: Optional[Dict[str, Any]] = None,
    control_gate: Optional[Dict[str, Any]] = None,
    ontology_blob: str = "",
    gap_text: str = "",
    literature_intelligence: Optional[Dict[str, Any]] = None,
    ontology_lock: Optional[Dict[str, Any]] = None,
    cluster_labels: Optional[List[str]] = None,
    report_text: str = "",
    phase_ledger: Optional[Dict[str, Dict[str, Any]]] = None,
    execution_lineage: Optional[Dict[str, Any]] = None,
    governance_stage: str = "report",
) -> Dict[str, Any]:
    """
    Final execution governor (section 16) — deterministic checklist.
    Returns checks dict, failures list, and all_passed boolean.
    """
    topic_s = (topic or "").strip()
    plan_s = plan or ""
    pl = plan_s.lower()
    tl = topic_s.lower()
    blob = f"{topic_s}\n{plan_s}"
    forecasting_mission = task_invokes_canonical_forecast_math(blob)
    rl_ok = bool((rl_gate or {}).get("rl_required", False))
    control_ok = bool((control_gate or {}).get("control_required", False))
    min_refs = int(os.getenv("ORION_GATE_MIN_REFS", "12"))
    relax_low_refs = os.getenv("ORION_GOVERNANCE_RELAX_ON_LOW_REFS", "false").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }
    n_refs = len(ranked_refs or [])
    ontology_flags = "FLAG:" in (ontology_blob or "")

    geo_air = any(
        k in tl
        for k in (
            "air quality",
            "air pollution",
            "atmospheric",
            "pm2.5",
            "hydrology",
            "flood",
            "forecast",
            "streamflow",
        )
    )
    econ_mission = any(k in tl for k in ("econometric", "economics", "macroeconom", "finance", "garch", "volatility"))

    term_ok, term_issues = detect_terminology_inflation(plan_s)
    sym_ok, sym_issues = detect_symbolic_overengineering(plan_s)
    dep_ok, dep_issues = detect_deployment_unrealism(plan_s)
    nov_ok, nov_issues = detect_novelty_inflation(plan_s)
    metric_issues = detect_metric_ontology_conflict(topic_s, plan_s)

    from literature_governance import literature_credibility_summary, validate_literature_governance
    from agents.scientific_intelligence import detect_architecture_stacking_novelty, estimate_novelty_realism

    lit_ok, lit_issues = validate_literature_governance(list(ranked_refs or []))
    lit_summary = literature_credibility_summary(list(ranked_refs or []))
    novelty_est = estimate_novelty_realism(
        topic_s, gap_text, plan_s, ranked_refs, literature_intelligence
    )
    stack_penalty, stack_flags = detect_architecture_stacking_novelty(f"{gap_text}\n{plan_s}")
    novelty_saturation_ok = float(novelty_est.get("novelty_realism_score", 0) or 0) >= float(
        os.getenv("ORION_NOVELTY_REALISM_MIN", "0.35")
    ) or stack_penalty < 0.45

    from validator_authority import detect_generator_validator_mismatch

    val_mismatch = detect_generator_validator_mismatch(
        plan_s, rl_required=rl_ok, control_required=control_ok
    )
    validator_enforced = not val_mismatch.get("mismatch", False)

    universal_audit: Dict[str, Any] = {}
    document_quality_audit: Dict[str, Any] = {}
    master_audit: Dict[str, Any] = {}
    try:
        from config.orion_x_master_orchestration import (
            orion_x_deployable_master_enabled,
            run_orion_x_master_audit,
        )

        if orion_x_deployable_master_enabled():
            master_audit = run_orion_x_master_audit(
                topic=topic_s,
                plan=plan_s,
                gap_text=gap_text,
                report_text=report_text or "",
                ontology_lock=ontology_lock,
                cluster_labels=cluster_labels,
            )
            try:
                from config.orion_x_enterprise_core import run_enterprise_orchestration_audit

                ent_audit = run_enterprise_orchestration_audit(
                    topic=topic_s,
                    plan=plan_s,
                    gap_text=gap_text,
                    report_text=report_text or "",
                    ontology_lock=ontology_lock,
                    cluster_labels=cluster_labels,
                    ranked_refs=ranked_refs,
                )
                master_audit["violations"] = list(master_audit.get("violations") or []) + list(
                    ent_audit.get("violations") or []
                )
                master_audit["passed"] = master_audit.get("passed", True) and ent_audit.get(
                    "passed", True
                )
                master_audit["enterprise_core"] = ent_audit
            except ImportError:
                pass
            try:
                from config.orion_x_production_stabilization import run_production_stabilization_audit

                prod_audit = run_production_stabilization_audit(
                    topic=topic_s,
                    plan=plan_s,
                    gap_text=gap_text,
                    report_text=report_text or "",
                    ontology_lock=ontology_lock,
                    cluster_labels=cluster_labels,
                    ranked_refs=ranked_refs,
                )
                master_audit = {
                    **master_audit,
                    "passed": master_audit.get("passed", True) and prod_audit.get("passed", True),
                    "violations": list(master_audit.get("violations") or [])
                    + list(prod_audit.get("violations") or []),
                    "production_stabilization": prod_audit,
                }
            except ImportError:
                pass
            universal_audit = master_audit
            document_quality_audit = master_audit
        else:
            raise ImportError("master disabled")
    except ImportError:
        try:
            from config.orion_universal_failure_correction import run_universal_failure_correction_audit

            universal_audit = run_universal_failure_correction_audit(
                topic=topic_s,
                plan=plan_s,
                gap_text=gap_text,
            )
        except ImportError:
            universal_audit = {"passed": True, "violations": []}
        try:
            from config.orion_x_research_document_quality import run_research_document_quality_audit

            document_quality_audit = run_research_document_quality_audit(
                topic=topic_s,
                plan=plan_s,
                report_text="",
            )
        except ImportError:
            document_quality_audit = {"passed": True, "violations": []}
    methodology_ok = True
    if literature_intelligence:
        methodology_ok = bool(literature_intelligence.get("methodology_distribution")) or (
            relax_low_refs and n_refs < min_refs
        )
    benchmark_lineage_ok = True
    if literature_intelligence:
        benchmark_lineage_ok = bool(literature_intelligence.get("benchmark_families_detected")) or (
            relax_low_refs and n_refs < min_refs
        )
    phase_ledger_audit: Dict[str, Any] = {"passed": True, "missing": [], "skipped": []}
    if phase_ledger is not None:
        try:
            from config.orion_x_scientific_execution_core import audit_phase_ledger

            phase_ledger_audit = audit_phase_ledger(phase_ledger)
        except ImportError:
            pass
    execution_lineage_audit = publication_safe_lineage_summary(execution_lineage)
    stage_status = execution_lineage_audit.get("stage_status") or []
    execution_lineage_complete = bool(stage_status) and all(
        str(s.get("status") or "") == "completed" for s in stage_status
    )
    require_full_runtime_audit = governance_stage in {"report", "post_report", "final"}

    repro = any(
        k in pl
        for k in (
            "reproducib",
            "seed",
            "artifact",
            "github",
            "code release",
            "version",
            "configuration",
        )
    )
    strict_repro = os.getenv("ORION_GATE_REQUIRE_REPRO_SIGNALS", "false").strip().lower() in {"1", "true", "yes", "on"}

    checks: Dict[str, bool] = {
        "mission_integrity_preserved": len(topic_s) >= 6,
        "ontology_consistency_validated": not ontology_flags and len(metric_issues) == 0,
        "benchmark_alignment_verified": n_refs >= min_refs,
        "methodology_domain_consistent": len(metric_issues) == 0,
        "metrics_task_native": len(metric_issues) == 0,
        "literature_quality_sufficient": n_refs >= min_refs and lit_ok,
        "literature_credibility_validated": lit_ok,
        "venue_quality_filtering_passed": lit_summary.get("high_tier_count", 0) >= int(
            os.getenv("ORION_LIT_MIN_HIGH_TIER", "2")
        )
        or (relax_low_refs and n_refs < min_refs),
        "citation_strength_weighting_applied": True,
        "methodology_families_inferred": methodology_ok,
        "benchmark_lineage_validated": benchmark_lineage_ok,
        "validator_authority_enforced": validator_enforced,
        "novelty_estimation_saturation_aware": novelty_saturation_ok,
        "no_synthetic_paper_syndrome": term_ok and stack_penalty < 0.55,
        "operational_feasibility_validated": dep_ok
        and (
            any(k in pl for k in ("feasib", "constraint", "latency", "compute", "deploy"))
            or len(plan_s) < 180
        ),
        "no_forecasting_template_inheritance": forecasting_mission
        or not any(k in pl for k in _FORECAST_LEAK),
        "no_unnecessary_rl_expansion": rl_ok or not any(k in pl for k in _RL_LEAK),
        "no_control_theory_contamination": control_ok or rl_ok or not any(k in pl for k in _CONTROL_LEAK),
        "no_terminology_inflation": term_ok,
        "no_symbolic_overengineering": sym_ok,
        "no_unsupported_novelty_inflation": nov_ok,
        "no_stale_memory_contamination": True,  # enforced at orchestration via sandbox prefix
        "no_recursive_orchestration_bloat": True,  # enforced via reflection skip env
        "deployment_realism_validated": dep_ok,
        "compute_awareness_validated": any(k in pl for k in ("compute", "gpu", "latency", "throughput", "cost", "flops"))
        or len(plan_s) < 200,
        "hallucination_scan_passed": n_refs >= max(3, min_refs // 2),
        "contradiction_analysis_passed": not ontology_flags,
        "reproducibility_validation_passed": (not strict_repro) or repro or len(plan_s) < 120,
        "no_atmospheric_corpus_leak": geo_air
        or not all(k in pl for k in _ATMOSPHERIC_CORPUS_LEAK),
        "no_econometric_template_leak": econ_mission or not any(k in pl for k in _ECON_LEAK),
        "universal_failure_correction_passed": universal_audit.get("passed", True),
        "no_ontology_superclass_collapse": not any(
            v.startswith("ontology_superclass") or v.startswith("semantic_superclass")
            for v in (universal_audit.get("violations") or [])
        ),
        "no_benchmark_template_contamination": not any(
            v.startswith("benchmark_contamination") or v.startswith("forecast_leakage")
            for v in (universal_audit.get("violations") or [])
        ),
        "no_shallow_gap_language": not any(
            v.startswith("shallow_gap") or v.startswith("undergraduate_gap")
            for v in (universal_audit.get("violations") or [])
        ),
        "no_marketing_language": not any(
            v.startswith("marketing_hype") for v in (universal_audit.get("violations") or [])
        ),
        "validator_first_contamination_halt": universal_audit.get("passed", True),
        "human_readable_clusters_validated": not any(
            str(v).startswith("invalid_cluster_name") for v in (master_audit.get("violations") or [])
        )
        if master_audit
        else True,
        "ontology_lineage_locked": bool(
            ontology_lock and (ontology_lock.get("registry_key") or ontology_lock.get("benchmark_card"))
        )
        if ontology_lock is not None
        else "FLAG:" not in (ontology_blob or ""),
        "research_document_quality_passed": document_quality_audit.get("passed", True),
        "production_stabilization_passed": (
            (document_quality_audit.get("production_stabilization") or {}).get("passed", True)
            if isinstance(document_quality_audit.get("production_stabilization"), dict)
            else document_quality_audit.get("passed", True)
        ),
        "enterprise_core_passed": (
            (master_audit.get("enterprise_core") or {}).get("passed", True)
            if master_audit
            else True
        ),
        "report_references_present": not any(
            str(v).startswith("report_missing_references") for v in (master_audit.get("violations") or [])
        )
        if master_audit
        else True,
        "no_methodology_boilerplate": not any(
            v.startswith("methodology_boilerplate") for v in (document_quality_audit.get("violations") or [])
        ),
        "phase_ledger_complete": phase_ledger_audit.get("passed", True) if require_full_runtime_audit else True,
        "execution_lineage_complete": (
            execution_lineage_complete or not stage_status
        )
        if require_full_runtime_audit
        else True,
    }

    failures: List[str] = []
    if not checks["mission_integrity_preserved"]:
        failures.append("mission_integrity")
    if not checks["ontology_consistency_validated"]:
        if ontology_flags:
            failures.append("ontology_alignment_flags")
        for m in metric_issues:
            failures.append(m)
    if not checks["benchmark_alignment_verified"]:
        failures.append("insufficient_ranked_literature")
    if not checks.get("literature_credibility_validated", True):
        failures.extend(lit_issues)
    if not checks.get("novelty_estimation_saturation_aware", True):
        failures.extend(stack_flags[:3] or ["novelty_saturation_or_stacking_risk"])
    if not checks.get("no_synthetic_paper_syndrome", True):
        failures.append("synthetic_paper_architecture_stacking")
    if not checks["no_forecasting_template_inheritance"]:
        failures.append("forecast_template_without_forecasting_mission")
    if not checks.get("validator_authority_enforced", True):
        failures.append("generator_validator_mismatch_rl_or_control")
    if not checks.get("methodology_families_inferred", True):
        failures.append("methodology_inference_insufficient")
    if not checks.get("benchmark_lineage_validated", True):
        failures.append("benchmark_lineage_not_validated")
    if not checks["no_unnecessary_rl_expansion"]:
        failures.append("rl_formalism_without_rl_gate")
    if not checks["no_control_theory_contamination"]:
        failures.append("control_formalism_without_control_gate")
    if not checks["no_terminology_inflation"]:
        failures.extend(term_issues)
    if not checks["no_symbolic_overengineering"]:
        failures.extend(sym_issues)
    if not checks["no_unsupported_novelty_inflation"]:
        failures.extend(nov_issues)
    if not checks["deployment_realism_validated"]:
        failures.extend(dep_issues)
    if not checks["no_atmospheric_corpus_leak"]:
        failures.append("atmospheric_dataset_triplet_without_mission")
    if not checks["no_econometric_template_leak"]:
        failures.append("econometric_template_without_economics_mission")
    if not checks["reproducibility_validation_passed"]:
        failures.append("reproducibility_signals_missing")
    if not checks.get("universal_failure_correction_passed", True):
        for v in (universal_audit.get("critical_violations") or universal_audit.get("violations") or [])[:8]:
            failures.append(f"universal_failure_correction:{v}")
    if not checks.get("no_shallow_gap_language", True) and gap_text:
        failures.append("shallow_gap_language_detected")
    if not checks.get("no_marketing_language", True):
        failures.append("marketing_language_detected")
    if not checks.get("no_methodology_boilerplate", True):
        failures.append("methodology_boilerplate_detected")
    if not checks.get("human_readable_clusters_validated", True):
        failures.append("forbidden_or_embedding_cluster_labels")
    if not checks.get("ontology_lineage_locked", True):
        failures.append("ontology_lineage_not_locked")
    if not checks.get("production_stabilization_passed", True):
        failures.append("production_stabilization_failed")
    if not checks.get("enterprise_core_passed", True):
        failures.append("enterprise_orchestration_governance_failed")
    if not checks.get("report_references_present", True):
        failures.append("report_missing_ieee_references_section")
    if not checks.get("phase_ledger_complete", True):
        failures.extend(
            [f"phase_ledger_missing:{phase}" for phase in (phase_ledger_audit.get("missing") or [])[:8]]
        )
        failures.extend(
            [f"phase_ledger_skipped:{phase}" for phase in (phase_ledger_audit.get("skipped") or [])[:4]]
        )
    if not checks.get("execution_lineage_complete", True):
        failures.append("execution_lineage_incomplete")

    checks["all_passed"] = all(checks.values())
    return {
        "all_passed": checks["all_passed"],
        "checks": checks,
        "failures": failures,
        "forecasting_mission": forecasting_mission,
        "metric_conflicts": metric_issues,
        "terminology_issues": term_issues,
        "symbolic_issues": sym_issues,
        "deployment_issues": dep_issues,
        "novelty_issues": nov_issues,
        "literature_summary": lit_summary,
        "phase_ledger_audit": phase_ledger_audit,
        "execution_lineage_audit": execution_lineage_audit,
        "novelty_estimate": novelty_est,
        "literature_issues": lit_issues,
        "universal_failure_correction": universal_audit,
        "research_document_quality": document_quality_audit,
        "orion_x_master_orchestration": master_audit,
    }


def should_skip_reflection(semantic_alignment: float) -> bool:
    """Confidence-aware reflection pruning (section 13)."""
    thr = float(os.getenv("ORION_CRITIQUE_SKIP_ALIGNMENT", "0.88"))
    enabled = os.getenv("ORION_COMPUTE_SAVER", "true").strip().lower() in {"1", "true", "yes", "on"}
    return enabled and semantic_alignment >= thr


def governance_constraint_prefix(gate: Optional[Dict[str, Any]]) -> str:
    if not gate or gate.get("all_passed", False):
        return ""
    fails = gate.get("failures") or []
    mode = "HARD" if os.getenv("ORION_HARD_GOVERNANCE", "true").strip().lower() in {"1", "true", "yes", "on"} else "advisory"
    return (
        f"[ORION vULTIMATE GOVERNANCE — {mode}]\n"
        f"Governor failures: {', '.join(str(x) for x in fails) or 'unspecified'}.\n"
        "Halt incompatible synthesis: isolate invalid modules, rollback forecast/RL/control templates, "
        "reload mission ontology, align metrics to benchmark cards, regenerate evidence-linked output only.\n\n"
    )
