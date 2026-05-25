"""
ORION X — Research-Document Quality Enforcement Directive
Publication-grade literature governance, cluster stabilization, methodology depth, report quality.
"""

from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional, Tuple

def _literature_priority() -> Tuple[str, ...]:
    try:
        from config.orion_x_master_orchestration import ORION_X_LITERATURE_PRIORITY

        return ORION_X_LITERATURE_PRIORITY
    except ImportError:
        pass
    return (
        "ontology_lineage",
        "methodology_lineage",
        "benchmark_lineage",
        "deployment_realism",
        "operational_similarity",
        "modality_similarity",
        "semantic_similarity",
    )


LITERATURE_RETRIEVAL_PRIORITY: Tuple[str, ...] = _literature_priority()

RESEARCH_DOCUMENT_QUALITY_COMPACT = r"""
ORION X — RESEARCH-DOCUMENT QUALITY ENFORCEMENT (BINDING)

PRIMARY OBJECTIVE: Publication-grade research intelligence documents — NOT semantic clustering reports,
keyword expansion, generic AI proposals, title collectors, or benchmark-template recyclers.

1. LITERATURE CONTAMINATION — Every paper MUST satisfy mission ontology, methodology, modality,
benchmark, deployment, and operational compatibility. REMOVE semantically adjacent but operationally
invalid papers. Retrieval priority: ontology > methodology > benchmark > operational > deployment >
modality > semantic similarity (LAST).

2. CLUSTER NAMES — Structure: [Operational Domain] + [Methodology Family] + [Scientific Objective].
FORBIDDEN: intelligent systems, AI-powered monitoring, smart analytics, autonomous systems, advanced AI,
predictive intelligence, edge intelligence, anomaly ecosystems, generic monitoring AI.
Each cluster MUST explain shared methodology, operational objectives, and benchmark families.

3. LITERATURE DEPTH — Per paper: Core Scientific Objective; Methodology (architecture, pipeline, learning,
fusion); Benchmark & Evaluation; Deployment Context; Strengths; Limitations; Research Relevance.
Each paper MUST yield methodology, deployment, robustness, OR benchmark insight — else REMOVE.

4. METHODOLOGY PLANNING — NOT undergraduate steps (collect dataset / train / validate / deploy only).
Ten-step research execution blueprint: Problem Formalization; Data Strategy; Feature/Representation;
Model Architecture; Optimization Pipeline; Benchmark Protocol; Robustness Validation; Deployment
Engineering; Failure Analysis; Scientific Validation.

5. REPORT QUALITY — Read like IEEE survey / Nature-style proposal / systems whitepaper. FORBIDDEN:
repeated governance blocks, duplicated reproducibility/roadmap sections, repeated architecture prose.
Every section MUST add new scientific information.

6. WRITING — Publication-grade, deployment-aware, benchmark-native. FORBIDDEN: AI-powered, cutting-edge,
revolutionary, next-generation. PREFER: robustness-oriented, deployment-aware, calibration-aware,
ontology-consistent, operationally validated.

TARGET: Zero cross-domain contamination, zero generic clusters, zero methodology boilerplate,
zero literature superficiality, publication-grade depth, deployment-grade methodology realism.
""".strip()

_INVALID_CLUSTER_LABEL = re.compile(
    r"\b(intelligent\s+systems?|intelligent\s+monitoring|ai[- ]?powered|smart\s+analytics|"
    r"advanced\s+intelligence|predictive\s+analytics|generalized\s+analytics|autonomous\s+systems?|"
    r"advanced\s+ai\s+systems?|predictive\s+intelligence|edge\s+intelligence|anomaly\s+ecosystems?|"
    r"monitoring\s+ai|real[- ]?time\s+systems?|generic\s+ai|literature\s+cluster|"
    r"qipsr_embedding|latent[- ]?vector|embedding[- ]?cluster|methodology\s+group\s+\d+$)\b",
    re.I,
)

_BUZZWORD_CLUSTER = re.compile(
    r"^(smart|intelligent|advanced|predictive|autonomous|edge)\s+",
    re.I,
)

_GENERIC_METHODOLOGY_PLAN = re.compile(
    r"(?:^|\n)\s*(?:step\s*)?\d*\.?\s*(?:collect|finalize)\s+dataset|"
    r"(?:implement|train)\s+(?:the\s+)?(?:model|baselines?)|run\s+validation|deploy\s+model",
    re.I,
)

_CROSS_DOMAIN_LITERATURE_MARKERS = (
    ("blockchain", ("air quality", "pm2.5", "forecast", "pollution")),
    ("surveillance", ("food freshness", "agriculture", "crop")),
    ("autonomous driving", ("banknote", "currency", "counterfeit")),
    ("fraud detection", ("volcanic", "seismic", "eruption")),
    ("smart city iot", ("medical imaging", "pathology", "radiology")),
)

_PAPER_DEPTH_SECTIONS = """
Per-paper analysis (MANDATORY when abstract text exists):
- Core Scientific Objective (operational problem solved)
- Methodology (architecture, pipeline, learning/optimization/fusion)
- Benchmark & Evaluation (datasets, metrics, protocol, validation)
- Deployment Context (edge/cloud, compute, latency, sensing)
- Strengths (robustness, deployment, methodological, operational)
- Limitations (OOD, scalability, compute, benchmark weaknesses)
- Research Relevance (why it matters, unresolved gap, mission ontology link)
"""


def research_document_quality_enabled() -> bool:
    val = os.getenv("ORION_X_RESEARCH_DOCUMENT_QUALITY", "").strip().lower()
    if val in {"0", "false", "no", "off"}:
        return False
    if val in {"1", "true", "yes", "on"}:
        return True
    try:
        from config.orion_x_orchestration import orion_x_enterprise_enabled

        return orion_x_enterprise_enabled()
    except ImportError:
        return True


def research_document_quality_binding_block(topic: str = "", *, compact: bool = True) -> str:
    if not research_document_quality_enabled():
        return ""
    anchor = (topic or "[unspecified]").strip()[:700]
    priority = " > ".join(LITERATURE_RETRIEVAL_PRIORITY)
    return f"""
{RESEARCH_DOCUMENT_QUALITY_COMPACT}

MISSION ANCHOR: {anchor}
LITERATURE RETRIEVAL PRIORITY: {priority}
""".strip()


def orion_x_methodology_structure_block() -> str:
    """Ten-step professional methodology format for planner agents."""
    if not research_document_quality_enabled():
        return ""
    try:
        from config.orion_x_master_orchestration import orion_x_master_methodology_block

        master = orion_x_master_methodology_block()
        if master:
            return master
    except ImportError:
        pass
    return """
[ORION X — PROFESSIONAL METHODOLOGY STRUCTURE (MANDATORY)]
Structure the experimental plan as a research execution blueprint with these sections (use exact headings):

STEP 1 — Scientific Problem Formalization
STEP 2 — Data & Signal Strategy
STEP 3 — Representation & Feature Learning
STEP 4 — Architecture Engineering
STEP 5 — Optimization Pipeline
STEP 6 — Benchmark & Validation Framework
STEP 7 — Robustness & Stress Testing
STEP 8 — Deployment Engineering
STEP 9 — Failure Analysis
STEP 10 — Scientific Validation

FORBIDDEN: generic-only "finalize dataset → train model → validate → deploy" without domain-specific substance.
""".strip()


def literature_synthesis_depth_block() -> str:
    if not research_document_quality_enabled():
        return ""
    try:
        from config.orion_x_master_orchestration import orion_x_master_literature_depth_block

        master = orion_x_master_literature_depth_block()
        if master:
            return master
    except ImportError:
        pass
    return f"""
[ORION X — LITERATURE ANALYSIS DEPTH]
{_PAPER_DEPTH_SECTIONS}
Remove or flag papers that cannot contribute methodology, deployment, robustness, or benchmark insight.
""".strip()


def is_invalid_cluster_label(label: str) -> bool:
    try:
        from config.orion_x_master_orchestration import is_forbidden_cluster_label

        if is_forbidden_cluster_label(label):
            return True
    except ImportError:
        pass
    if not label or len(label.strip()) < 8:
        return True
    if _INVALID_CLUSTER_LABEL.search(label):
        return True
    if _BUZZWORD_CLUSTER.match(label.strip()) and len(label.split()) <= 4:
        return True
    return False


def stabilize_cluster_label(
    topic: str,
    label: str,
    *,
    methodology_hint: str = "",
    operational_hint: str = "",
) -> str:
    """Mission-grounded cluster name: [Domain] + [Methodology] + [Objective]."""
    if not is_invalid_cluster_label(label):
        return label[:110].strip()
    topic_words = [w for w in re.findall(r"[a-z]{4,}", (topic or "").lower()) if w not in {"with", "using", "based", "study", "research"}][:4]
    domain = " ".join(topic_words[:2]).title() if topic_words else "Mission-Native"
    meth = (methodology_hint or "Methodology Family").strip()[:40]
    obj = (operational_hint or "Benchmark-Aligned Objective").strip()[:45]
    if meth and obj:
        built = f"{domain} — {meth} for {obj}"
    else:
        built = f"{domain} — {meth}"
    return built[:110].strip()


def detect_generic_methodology_plan(plan: str) -> List[str]:
    if not plan:
        return []
    hits = _GENERIC_METHODOLOGY_PLAN.findall(plan)
    has_structure = bool(re.search(r"step\s*[1-9]\s*—|problem\s+formalization|benchmark\s+protocol", plan, re.I))
    if len(hits) >= 3 and not has_structure and len(plan) < 2500:
        return ["methodology_boilerplate:undergraduate_execution_template"]
    return []


def detect_report_repetition(report: str) -> List[str]:
    if not report:
        return []
    issues: List[str] = []
    lowered = report.lower()
    for phrase in (
        "reproducibility statement",
        "validator-first",
        "ontology-native",
        "deployment-aware",
    ):
        if lowered.count(phrase) >= 4:
            issues.append(f"report_repetition:{phrase.replace(' ', '_')}")
    if re.search(r"(governance|compliance)\s+addendum", lowered) and lowered.count("addendum") >= 3:
        issues.append("report_repetition:governance_addendum_blocks")
    return issues[:6]


def score_mission_alignment(ref: Dict[str, Any], topic: str) -> float:
    """Higher = better mission alignment; semantic overlap alone is insufficient."""
    title = str(ref.get("title", ""))
    summary = str(ref.get("summary", "") or ref.get("abstract", ""))
    text = f"{title} {summary}".lower()
    tl = (topic or "").lower()
    topic_tokens = set(re.findall(r"[a-z]{4,}", tl)) - {"with", "using", "based", "study", "research", "model"}
    if not topic_tokens:
        return 0.5
    overlap = len(topic_tokens.intersection(set(re.findall(r"[a-z]{4,}", text)))) / max(len(topic_tokens), 1)
    penalty = 0.0
    for marker, required_any in _CROSS_DOMAIN_LITERATURE_MARKERS:
        if marker in text and not any(r in tl for r in required_any):
            penalty += 0.45
    cred = float(ref.get("credibility_score", ref.get("literature_credibility", 0.35)) or 0.35)
    ontology_bonus = 0.15 if ref.get("ontology_aligned") or ref.get("methodology_group_id") else 0.0
    return round(max(0.0, min(1.0, 0.35 * overlap + 0.45 * cred + ontology_bonus - penalty)), 4)


def filter_literature_contamination(
    refs: List[Dict[str, Any]],
    topic: str,
    *,
    min_alignment: Optional[float] = None,
) -> Tuple[List[Dict[str, Any]], List[str]]:
    """Remove operationally invalid / cross-domain contaminated papers."""
    if not research_document_quality_enabled() or not refs:
        return list(refs or []), []
    threshold = min_alignment
    if threshold is None:
        try:
            from config.orion_x_production_stabilization import production_stabilization_enabled

            default = "0.28" if production_stabilization_enabled() else "0.22"
        except ImportError:
            default = "0.22"
        threshold = float(os.getenv("ORION_LIT_MIN_MISSION_ALIGNMENT", default))
    kept: List[Dict[str, Any]] = []
    dropped: List[str] = []
    for ref in refs:
        align = score_mission_alignment(ref, topic)
        ref = dict(ref)
        ref["mission_alignment_score"] = align
        if align < threshold:
            dropped.append(str(ref.get("title", "untitled"))[:80])
            continue
        kept.append(ref)
    return kept, dropped


def run_research_document_quality_audit(
    *,
    topic: str = "",
    plan: str = "",
    report_text: str = "",
    cluster_labels: Optional[List[str]] = None,
) -> Dict[str, Any]:
    violations: List[str] = []
    for lbl in cluster_labels or []:
        if is_invalid_cluster_label(lbl):
            violations.append(f"invalid_cluster_name:{lbl[:48]}")
    violations.extend(detect_generic_methodology_plan(plan))
    violations.extend(detect_report_repetition(report_text))
    try:
        from config.orion_universal_failure_correction import detect_marketing_language

        violations.extend(detect_marketing_language(f"{plan}\n{report_text}"))
    except ImportError:
        pass
    return {
        "enabled": research_document_quality_enabled(),
        "violations": violations[:20],
        "passed": not any(
            v.startswith(("invalid_cluster", "methodology_boilerplate"))
            for v in violations
        ),
        "literature_retrieval_priority": list(LITERATURE_RETRIEVAL_PRIORITY),
    }
