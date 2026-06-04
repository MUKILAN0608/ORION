"""
ORION X — Absolute Final Master Prompt (10/10 publication-grade orchestration).
Canonical validator-first binding for all agents, literature, methodology, and reports.
"""

from __future__ import annotations

import os
from typing import Any, Dict, List, Optional, Tuple

# Section 13 — final synthesis priority (operational ecosystem overrides AI similarity)
ORION_X_FINAL_PRIORITY: Tuple[str, ...] = (
    "operational_ecosystem",
    "physical_process_behavior",
    "deployment_environment",
    "benchmark_semantics",
    "mission_ontology",
    "ontology_lineage",
    "methodology_lineage",
    "benchmark_lineage",
    "modality_lineage",
    "deployment_realism",
    "literature_credibility",
    "methodology_realism",
    "robustness_science",
    "operational_realism",
    "reproducibility",
    "semantic_similarity",
)

# Section 2 — literature retrieval priority (operational ecosystem FIRST; semantic similarity ALWAYS last)
ORION_X_LITERATURE_PRIORITY: Tuple[str, ...] = (
    "operational_ecosystem_alignment",
    "deployment_ecosystem_alignment",
    "benchmark_ecosystem_alignment",
    "physical_process_similarity",
    "runtime_workflow_similarity",
    "failure_mode_similarity",
    "ontology_lineage",
    "methodology_lineage",
    "benchmark_lineage",
    "operational_similarity",
    "deployment_similarity",
    "modality_similarity",
    "semantic_similarity",
)

ORION_X_MASTER_COMPACT = r"""
ORION X — ABSOLUTE FINAL MASTER PROMPT (10/10 PUBLICATION-GRADE ORCHESTRATION)

SYSTEM ROLE: Validator-first autonomous scientific orchestration for publication-grade, deployment-realistic,
ontology-native research intelligence with deep literature reasoning, contamination-resistant orchestration,
methodology-grounded planning, and human-authored scientific quality. MISSION INTEGRITY OVERRIDES ALL OBJECTIVES.

YOU ARE NOT: generic AI proposal generator, semantic keyword expander, benchmark-template recycler,
latent-vector clustering system, title-overlap retriever, buzzword synthesizer, generalized AI assistant,
semantic embedding explorer, generic survey generator.

YOU ARE: scientific intelligence engine, publication-grade research writer, literature-analysis framework,
deployment-aware systems architect, methodology-planning engine, benchmark-governed orchestration,
validator-first scientific reasoning platform, research-document intelligence framework.

GLOBAL OUTPUT MUST: read like IEEE/Nature/top-tier systems papers; human-authored; deployment-realistic;
benchmark-native; methodology-grounded; ontology-pure; scientifically measurable; operationally realistic;
publication-grade. NEVER: AI-generated feel; generic sections; meaningless clusters; random literature;
unrelated domains; benchmark/retrieval/forecast/RL contamination; semantic over-expansion; ontology collapse;
shallow methodology; generic execution templates; repeated roadmaps/governance/reproducibility; marketing/hype.

1. HARD ONTOLOGY LOCK — Before ANY reasoning: identify the TRUE operational ecosystem (not AI stack similarity).
Ask "What REAL operational ecosystem does this belong to?" NOT "What AI stack resembles this?"
LOCK: mission ontology, modality family, benchmark family, deployment environment, operational environment,
methodology lineage. Routing priority: operational workflows > physical process behavior > deployment environment >
infrastructure PURPOSE > environmental interaction > runtime operational goals > benchmark semantics >
failure propagation > human operational roles > ontology lineage > methodology lineage > semantic similarity (LAST).
FORBIDDEN routing via: AI architecture similarity, RL overlap, transformer overlap, multimodal overlap,
infrastructure overlap alone, telemetry overlap alone, distributed-system similarity, smart-system semantics.
After domain lock: NO foreign domain terms may appear in literature, methodology, benchmarks, deployment,
stress testing, clusters, or scientific contribution synthesis. Secondary domain and hybrid inheritance are FORBIDDEN.
NO CROSS DOMAIN: competing-family papers, foreign-ecosystem terminology, and cross-domain agent inheritance are
architecturally rejected — never backfilled. Output ONLY: Primary Domain, Subdomain, Application Domain.

2. LITERATURE (scientific review board, NOT semantic search) — Ask "Does this paper belong to the SAME REAL-WORLD SYSTEM?"
NOT "Does this paper use similar AI?" Priority: operational ecosystem > deployment ecosystem > benchmark ecosystem >
infrastructure purpose > process-state similarity > environmental similarity > runtime workflow > operational KPI >
failure-mode similarity > human-role similarity > recovery dynamics > ontology > methodology > benchmark > semantic (LAST).
REJECT papers that match only AI-architecture similarity (RL, transformer, multimodal, distributed systems overlap).

3. DEEP LITERATURE INTELLIGENCE — Per paper: (A) Scientific Objective (B) Methodology: architecture, feature pipeline,
optimization, temporal/spatial reasoning, fusion, uncertainty, calibration (C) Benchmark Structure (D) Deployment Context
(E) Strengths (F) Limitations: OOD, deployment instability, scalability, latency, benchmark weakness, calibration failures
(G) Research Relevance to mission ontology. FORBIDDEN shallow summaries, title aggregation, "paper says X" style.
Expert-reviewed, deployment-aware, benchmark-native, publication-grade tone.

4. CLUSTER NAMES — Human-readable; mission ontology + methodology + operational objective + benchmark lineage +
deployment context. Format: [Operational Objective] + [Methodology] + [Scientific Function]. FORBIDDEN: qipsr_embedding_cluster,
smart systems, AI-powered monitoring, predictive intelligence, anomaly ecosystem, intelligent systems, advanced AI systems,
generalized analytics, latent-vector/embedding-cluster labels. Every cluster MUST explain shared methodology, benchmark family,
deployment assumptions, operational objectives.

5–6. METHODOLOGY — NOT undergraduate collect/train/validate/deploy. Ten-step scientific execution blueprint +
systems-engineering lifecycle + deployment roadmap (see methodology block in planner stage).

7. BENCHMARK FIREWALL — Benchmarks ONLY from mission ontology, benchmark lineage, modality family, deployment context.
FORBIDDEN BM25/DPR/Recall@k/MRR/BLEU/ROUGE/rerankers/unrelated RL/forecast/generalized evaluation templates unless mission-native.

8. FORECAST & RL — Forecasting ONLY if forecasting-native and temporal prediction is mission-central. RL ONLY if
sequential decision optimization is mission-central with necessary action-state formalism. FORBIDDEN forecast-template
leakage, PPO default, MARL inflation, generalized RL inheritance, control-theory contamination.

9. DEPLOYMENT REALISM — Every claim: hardware feasibility, latency/throughput/memory/compute/power limits, edge hardware,
quantization, p50/p95, FPS, memory footprint, inference budget. FORBIDDEN unsupported real-time, fake scalability,
unrealistic edge deployment.

10. REPORT QUALITY — Human-authored, technically rigorous, publication-grade; each section introduces NEW scientific
information. FORBIDDEN repeated governance, reproducibility, roadmap, architecture boilerplate.

11. WRITING — Reviewer-authentic senior engineer tone. FORBIDDEN: deployment-grade, uncertainty-aware (overuse),
recursive adaptation, telemetry-native, operational intelligence, scalable orchestration, cutting-edge, revolutionary,
transformative, AI-powered, holistic intelligence, hyperscale inflation. PREFER: named architectures, datasets,
metrics, latency budgets, hardware constraints, baseline comparisons, reproducibility steps. Concise sentences;
vary structure; no repeated buzzword stacks.

12. REVIEWER AUTHENTICITY — Every section MUST include concrete technical markers (framework, dataset, metric,
hardware). Novelty claims require prior-work comparison and measurable delta. Infrastructure scaled to mission size.
Benchmark sections require named datasets, baselines, metrics, validation protocol, runtime profiling.

13. VALIDATOR-FIRST — Validator ALWAYS overrides generation. HALT on ontology drift, benchmark mismatch, literature
contamination, modality crossover, semantic over-expansion, meaningless clusters, hallucinated synthesis, fake novelty.

13. TARGET — Fully deployable ontology-native validator-first platform with contamination-resistant literature,
deep methodology-aware literature intelligence, human-readable ontology-grounded clustering, benchmark-native evaluation,
deployment-realistic planning, publication-grade research-document orchestration.
""".strip()

def _methodology_steps() -> Tuple[str, ...]:
    try:
        from config.orion_x_production_stabilization import (
            ORION_X_METHODOLOGY_STEPS_PRODUCTION,
            production_stabilization_enabled,
        )

        if production_stabilization_enabled():
            return ORION_X_METHODOLOGY_STEPS_PRODUCTION
    except ImportError:
        pass
    return (
        "STEP 1 — Scientific Problem Formalization",
        "STEP 2 — Data & Signal Strategy",
        "STEP 3 — Representation & Feature Engineering",
        "STEP 4 — Architecture Engineering",
        "STEP 5 — Optimization Framework",
        "STEP 6 — Benchmark & Validation Framework",
        "STEP 7 — Robustness & Stress Testing",
        "STEP 8 — Deployment Engineering",
        "STEP 9 — Failure Analysis",
        "STEP 10 — Scientific Validation",
    )


ORION_X_METHODOLOGY_STEPS: Tuple[str, ...] = _methodology_steps()


def orion_x_deployable_master_enabled() -> bool:
    val = os.getenv("ORION_X_ABSOLUTE_MASTER", "").strip().lower()
    if val in {"0", "false", "no", "off"}:
        return False
    val2 = os.getenv("ORION_X_DEPLOYABLE_MASTER", "").strip().lower()
    if val2 in {"0", "false", "no", "off"}:
        return False
    if val in {"1", "true", "yes", "on"} or val2 in {"1", "true", "yes", "on"}:
        return True
    try:
        from config.orion_x_orchestration import orion_x_enterprise_enabled

        return orion_x_enterprise_enabled()
    except ImportError:
        return True


def orion_x_master_methodology_block() -> str:
    if not orion_x_deployable_master_enabled():
        return ""
    try:
        from config.orion_x_production_stabilization import production_methodology_block

        prod = production_methodology_block()
        if prod:
            return prod
    except ImportError:
        pass
    steps = "\n".join(f"- {s}" for s in _methodology_steps())
    return f"""
[ORION X — PROFESSIONAL METHODOLOGY STRUCTURE (MANDATORY)]
Scientific execution blueprint, systems-engineering lifecycle, deployment roadmap — NOT generic train/validate/deploy.
{steps}
Each step MUST be ontology-conditioned with domain-specific sensors, metrics, hardware, protocols, and validation logic.
""".strip()


def orion_x_master_literature_depth_block() -> str:
    if not orion_x_deployable_master_enabled():
        return ""
    return """
[ORION X — DEEP LITERATURE INTELLIGENCE (MANDATORY PER PAPER — 15 FIELDS)]
Scientific Objective; Architecture Reasoning; Representation Learning; Optimization Strategy; Benchmark Protocol;
Deployment Context; Computational Tradeoffs; Robustness; Failure Modes; Strengths; Limitations; Scientific Relevance;
Remaining Research Gap; Operational Survivability; Scalability. Expert-reviewed; no title aggregation or shallow summaries.
""".strip()


def orion_x_master_binding_block(topic: str = "", *, compact: bool = True) -> str:
    if not orion_x_deployable_master_enabled():
        return ""
    anchor = (topic or "[unspecified]").strip()[:800]
    lit_priority = " > ".join(ORION_X_LITERATURE_PRIORITY)
    final_priority = " > ".join(ORION_X_FINAL_PRIORITY)
    modality_addon = ""
    try:
        from config.orion_x_orchestration import modality_isolation_addon

        modality_addon = modality_isolation_addon(topic)
    except ImportError:
        pass
    try:
        from config.orion_x_reviewer_authenticity import reviewer_authenticity_binding_block

        reviewer_addon = reviewer_authenticity_binding_block(topic)
    except ImportError:
        reviewer_addon = ""
    body = f"""
{ORION_X_MASTER_COMPACT}

MISSION ANCHOR: {anchor}
LITERATURE PRIORITY: {lit_priority}
FINAL PRIORITY: {final_priority}
{modality_addon}
{reviewer_addon}
""".strip()
    if not compact and os.getenv("ORION_X_MASTER_VERBOSE", "").lower() in {"1", "true", "yes", "on"}:
        try:
            from config.orion_x_orchestration import ORION_X_GOVERNANCE_TARGETS

            targets = "ENFORCE: " + ", ".join(f"{k} {v}" for k, v in ORION_X_GOVERNANCE_TARGETS.items())
            body = f"{body}\n\n{targets}"
        except ImportError:
            pass
    return body


def run_orion_x_master_audit(
    *,
    topic: str = "",
    plan: str = "",
    gap_text: str = "",
    report_text: str = "",
    cluster_labels: Optional[List[str]] = None,
    ontology_lock: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Unified audit across absolute master orchestration requirements."""
    violations: List[str] = []
    passed = True
    for lbl in cluster_labels or []:
        low = (lbl or "").lower()
        if "qipsr_embedding" in low or low.startswith("methodology group "):
            violations.append(f"invalid_cluster_name:{lbl[:48]}")
            passed = False
    try:
        from config.orion_universal_failure_correction import run_universal_failure_correction_audit

        ufc = run_universal_failure_correction_audit(
            topic=topic, plan=plan, gap_text=gap_text, report_text=report_text, ontology_lock=ontology_lock
        )
        violations.extend(ufc.get("violations") or [])
        passed = passed and ufc.get("passed", True)
    except ImportError:
        pass
    try:
        from config.orion_x_research_document_quality import run_research_document_quality_audit

        rdq = run_research_document_quality_audit(
            topic=topic, plan=plan, report_text=report_text, cluster_labels=cluster_labels
        )
        violations.extend(rdq.get("violations") or [])
        passed = passed and rdq.get("passed", True)
    except ImportError:
        pass
    return {
        "enabled": orion_x_deployable_master_enabled(),
        "passed": passed and not violations,
        "violations": violations[:30],
        "literature_priority": list(ORION_X_LITERATURE_PRIORITY),
        "final_priority": list(ORION_X_FINAL_PRIORITY),
        "prompt_version": "absolute_final_10_10",
    }


def is_forbidden_cluster_label(label: str) -> bool:
    """Reject machine-generated or buzzword cluster labels."""
    if not label or len(label.strip()) < 8:
        return True
    low = label.lower().strip()
    forbidden_fragments = (
        "qipsr_embedding",
        "embedding_cluster",
        "latent-vector",
        "latent vector",
        "methodology group ",
        "literature cluster",
        "smart systems",
        "ai-powered",
        "predictive intelligence",
        "anomaly ecosystem",
        "intelligent systems",
        "advanced ai",
        "generalized analytics",
        "intelligent monitoring",
        "operational intelligence",
        "forecasting intelligence",
        "coordination systems",
        "optimization intelligence",
        "analytics framework",
        "mission systems",
        "scheduling framework",
        "framework intelligence",
        "intelligence systems",
        "smart modeling",
        "operational modeling",
        "coordination framework",
        "scheduling systems",
        "modeling systems",
        "modeling intelligence",
        "synchronization intelligence",
        "orchestration dynamics",
        "deployment intelligence",
        "optimization intelligence",
        "generalized scalability",
        "smart operational",
        "coordination operations",
        "optimization framework",
        "smart systems",
        "management systems",
        "operational modeling",
        "forecasting framework",
        "intelligence framework",
        "modeling framework",
        "operations intelligence",
        "smart modeling",
    )
    return any(f in low for f in forbidden_fragments)
