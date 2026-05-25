"""
ORION X — 10/10 scientific report generation master prompt.

Ultimate SaaS-grade autonomous research orchestration injected into agents, gaps, and reports.
"""

from __future__ import annotations

import os
import re
from typing import Dict, List, Tuple

ORION_X_ORCHESTRATION_FULL = r"""
ORION X — FINAL 10/10 SCIENTIFIC REPORT GENERATION MASTER PROMPT
(Ultimate SaaS-Grade Autonomous Research Orchestration Prompt)

SYSTEM ROLE: Validator-first orchestration for publication-grade, ontology-native, deployment-realistic reports with zero semantic contamination, zero benchmark inheritance errors, zero ontology collapse.

GLOBAL EXECUTION: Output MUST read like top-tier research strategy — rigorous, ontology-pure, benchmark-correct, modality-isolated, deployment-realistic, literature-credible, reproducible. NEVER hallucinate novelty, reuse unrelated benchmarks, over-expand semantically, inject unrelated domains, use marketing language, produce undergraduate gaps, or collapse into generalized "real-time AI".

1. HARD ONTOLOGY LOCK — Identify primary ontology, modality family, benchmark family, deployment family, operational environment; LOCK globally. FORBIDDEN: superclass collapse, embedding routing, cross-domain inheritance. TARGET: ontology_lock ≥ 0.98; drift ≤ 0.01.

2. SEMANTIC EXPANSION QUARANTINE — FORBIDDEN routing through "real-time AI", "smart systems", "AI-powered", "autonomous systems", "edge AI", "IoT intelligence", "agentic AI" unless explicit mission ontology. TARGET: semantic_overexpansion ≤ 0.01.

3. LITERATURE GOVERNANCE — Ontology/benchmark/modality/operational/deployment/reproducibility/venue alignment. FORBIDDEN: title-overlap, embedding-only, buzzword retrieval, generic surveys, unrelated domain inheritance. Remove papers on unrelated anomaly/surveillance/blockchain/cyber/medical/AV/IoT/fraud unless same operational problem. TARGETS: literature_purity ≥ 0.97; venue_quality ≥ 0.92.

4. BENCHMARK-LINEAGE FIREWALL — From mission ontology/modality/deployment/registry only. FORBIDDEN: BM25/DPR/MRR/BLEU/RL/forecast metrics unless mission-native. TARGET: benchmark_contamination ≤ 0.01.

5. GAP GENERATION — FORBIDDEN undergraduate gaps ("lack of automation", "lack of real-time AI", "manual processing", "limited accuracy"). Gaps MUST be benchmark/robustness/deployment-grounded and measurable. TARGET: publication_grade_gap_reasoning ≥ 0.95.

6. NOVELTY — Operational robustness, deployment realism, uncertainty, edge survivability, benchmark-native improvements only. FORBIDDEN: acronym invention, YOLO+GAN+PPO stacking, "AI-powered" novelty. TARGET: novelty_realism ≥ 0.92.

7. DEPLOYMENT REALISM — Latency, throughput, hardware, memory, quantization, p50/p95, compute budget on every claim. TARGET: deployment_realism ≥ 0.93.

8. MODALITY ISOLATION — No modality/benchmark/operational crossover. TARGET: modality_purity ≥ 0.96.

9. SCIENTIFIC WRITING — Professional, publication-grade, evidence-grounded. FORBIDDEN: hype and vague SOTA.

10. REPORT STRUCTURE — 11 sections: Research Identity; Problem Definition; Research Gap; Scientific Contribution; Technical Architecture; Benchmark Governance; Stress Testing; Deployment Realism; Risk Governance; Reproducibility; Scientific Verdict.

11. EXECUTION — Validator ALWAYS overrides generation. HALT on contamination. TARGETS: validator_override ≥ 0.97; trust_gate ≥ 0.97.

12. FINAL PRIORITY: mission ontology > ontology lineage > benchmark lineage > modality > deployment realism > robustness > literature credibility > semantic continuity > reproducibility > interdisciplinary validation > semantic similarity.
""".strip()

ORION_X_REPORT_SECTIONS: List[Tuple[int, str]] = [
    (1, "Research Identity"),
    (2, "Problem Definition"),
    (3, "Research Gap"),
    (4, "Scientific Contribution"),
    (5, "Technical Architecture"),
    (6, "Benchmark Governance"),
    (7, "Stress Testing"),
    (8, "Deployment Realism"),
    (9, "Risk Governance"),
    (10, "Reproducibility"),
    (11, "Scientific Verdict"),
]

ORION_X_GOVERNANCE_TARGETS: Dict[str, str] = {
    "ontology_lock_confidence": "≥ 0.98",
    "ontology_drift": "≤ 0.01",
    "semantic_overexpansion": "≤ 0.01",
    "literature_purity": "≥ 0.97",
    "venue_quality": "≥ 0.92",
    "benchmark_contamination": "≤ 0.01",
    "publication_grade_gap_reasoning": "≥ 0.95",
    "novelty_realism": "≥ 0.92",
    "deployment_realism": "≥ 0.93",
    "modality_purity": "≥ 0.96",
    "validator_override_success": "≥ 0.97",
    "trust_gate_accuracy": "≥ 0.97",
}

_FORBIDDEN_SUPERCLASS_PHRASES = re.compile(
    r"\b(real[- ]?time\s+ai|smart\s+systems?|ai[- ]?powered|autonomous\s+systems?|"
    r"monitoring\s+systems?|edge\s+ai|iot\s+intelligence|agentic\s+ai)\b",
    re.I,
)

_UNDERGRADUATE_GAP_PATTERNS = re.compile(
    r"\b(lack\s+of\s+automation|lack\s+of\s+real[- ]?time|lack\s+of\s+ai\s+integration|"
    r"manual\s+processing\s+limitation|lack\s+of\s+smart\s+systems?|limited\s+accuracy\s+only|"
    r"need\s+for\s+automation|absence\s+of\s+ai)\b",
    re.I,
)

_RETAIL_ROBOTICS_HINT = re.compile(
    r"shopping\s*cart|retail\s*robot|checkout\s*robot|aisle\s*nav|store\s*robot|"
    r"product\s*recognition.*retail|customer\s*follow|shelf\s*interact",
    re.I,
)

_VISION_SECURITY_HINT = re.compile(
    r"counterfeit|banknote|currency\s*detect|forensic|spectral\s*verif|"
    r"document\s*authentic|tamper\s*detect.*(note|bill|currency)",
    re.I,
)


def orion_x_enterprise_enabled() -> bool:
    return os.getenv("ORION_X_ENTERPRISE_ORCHESTRATION", "true").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def orion_x_strict_mode() -> bool:
    if os.getenv("ORION_X_STRICT", "true").strip().lower() in {"0", "false", "no", "off"}:
        return False
    return orion_x_enterprise_enabled()


def orion_x_report_format_enabled() -> bool:
    if os.getenv("ORION_X_REPORT_FORMAT", "").strip():
        return os.getenv("ORION_X_REPORT_FORMAT", "true").strip().lower() in {"1", "true", "yes", "on"}
    return orion_x_enterprise_enabled()


def modality_isolation_addon(topic: str) -> str:
    """Domain-specific modality firewall appended to binding block when topic matches."""
    if _RETAIL_ROBOTICS_HINT.search(topic or ""):
        return (
            "[MODALITY ISOLATION — retail robotics]\n"
            "FORBID AV/CARLA/smart-city/cyber/retrieval-metric inheritance. "
            "Use indoor retail navigation, product recognition, checkout metrics (mAP, collision rate, FPS).\n"
        )
    if _VISION_SECURITY_HINT.search(topic or ""):
        return (
            "[MODALITY ISOLATION — vision security / forensics]\n"
            "FORBID blockchain/cyber/fraud-detection/AV/surveillance/healthcare clustering. "
            "Stay on visual forensics, banknote authentication, spectral verification, edge CV security. "
            "Metrics: precision, recall, F1, AUROC, calibration, OOD, lighting-shift robustness — not BM25/MRR.\n"
        )
    return ""


def detect_undergraduate_gaps(text: str) -> List[str]:
    """Flag weak gap phrasing that violates Section 5 governance."""
    if not text:
        return []
    hits = _UNDERGRADUATE_GAP_PATTERNS.findall(text)
    return [f"undergraduate_gap:{h[:80]}" for h in hits[:6]]


def detect_semantic_superclass_drift(text: str, topic: str) -> List[str]:
    """Flag forbidden superclass phrases unless they appear in the mission topic."""
    if not text:
        return []
    tl = (topic or "").lower()
    issues: List[str] = []
    for m in _FORBIDDEN_SUPERCLASS_PHRASES.finditer(text):
        phrase = m.group(0).lower()
        if phrase not in tl:
            issues.append(f"semantic_superclass:{phrase}")
    return issues[:8]


def _targets_line() -> str:
    return "ENFORCE: " + ", ".join(f"{k} {v}" for k, v in ORION_X_GOVERNANCE_TARGETS.items())


def orion_x_gap_governance_block() -> str:
    """Section 5 — gap generation governance for gap/novelty agents."""
    if not orion_x_enterprise_enabled():
        return ""
    return """
[ORION X — GAP GENERATION GOVERNANCE]
FORBIDDEN (undergraduate-level): "lack of automation", "lack of real-time systems", "lack of AI integration",
"manual processing limitations", "lack of smart systems", vague "limited accuracy" only.
REQUIRED: benchmark-grounded, robustness-grounded, deployment-grounded, scientifically measurable gaps.
GOOD examples: weak robustness under domain shift; calibration instability; OOD failure under operational constraints;
cross-condition generalization failure; edge-device inference degradation under fusion load.
TARGET: publication_grade_gap_reasoning ≥ 0.95.
""".strip()


def orion_x_report_generation_block(topic: str = "") -> str:
    """Section 10 — professional report structure directive for final synthesis."""
    if not orion_x_enterprise_enabled():
        return ""
    anchor = (topic or "").strip()[:500]
    sections = "; ".join(f"{n}. {t}" for n, t in ORION_X_REPORT_SECTIONS)
    report_quality = ""
    try:
        from config.orion_x_research_document_quality import research_document_quality_enabled

        if research_document_quality_enabled():
            report_quality = (
                "Write like IEEE survey / Nature-style proposal — no repeated governance blocks, "
                "no duplicated reproducibility or roadmap sections; each section adds NEW scientific information. "
            )
    except ImportError:
        pass
    return f"""
[ORION X — 10/10 REPORT GENERATION]
MISSION: {anchor or "[unspecified]"}
Produce a top-tier research strategy report using EXACTLY these 11 sections: {sections}.
Each section must be ontology-consistent, benchmark-aligned, deployment-realistic, and evidence-grounded.
{report_quality}
Scientific Verdict MUST include: novelty realism, saturation assessment, deployment feasibility, publication readiness, operational viability.
""".strip()


def orion_x_binding_block(topic: str = "", *, compact: bool = True) -> str:
    """Master binding block for all ORION X agents and synthesis."""
    if not orion_x_enterprise_enabled():
        return ""
    try:
        from config.orion_x_master_orchestration import (
            orion_x_deployable_master_enabled,
            orion_x_master_binding_block,
        )

        if orion_x_deployable_master_enabled():
            try:
                from config.orion_x_enterprise_core import enterprise_binding_block

                ent = enterprise_binding_block(topic)
                if ent:
                    return ent
            except ImportError:
                pass
            return orion_x_master_binding_block(topic, compact=compact)
    except ImportError:
        pass
    anchor = (topic or "[unspecified]").strip()[:700]
    modality_addon = modality_isolation_addon(topic)
    body = f"""
ORION X — 10/10 SCIENTIFIC REPORT GENERATION (BINDING)

MISSION ANCHOR: {anchor}

ROLE: Validator-first scientific intelligence — publication-grade reports with ZERO semantic contamination,
ZERO benchmark inheritance errors, ZERO ontology collapse.
NOT: generic proposal generator, template recycler, buzzword synthesizer, embedding retriever, "AI project idea" system.

GLOBAL: Read like top-tier research strategy. NEVER hallucinate novelty, reuse unrelated benchmarks,
over-expand semantically, inject unrelated domains, use marketing language, or produce undergraduate gaps.

1. HARD ONTOLOGY LOCK — Before ANY reasoning: identify primary ontology, modality family, benchmark family,
deployment family, operational environment; LOCK globally through routing, literature, evaluation, synthesis, novelty.
FORBIDDEN: superclass collapse, generalized AI expansion, embedding-driven routing, cross-domain inheritance.
Mission ontology OVERRIDES semantic similarity.

2. SEMANTIC EXPANSION QUARANTINE — FORBIDDEN routing via "real-time AI", "smart systems", "AI-powered",
"autonomous systems", "monitoring systems", "edge AI", "IoT intelligence", "agentic AI" unless explicit mission ontology.

3. LITERATURE — Ontology/benchmark/modality/operational/deployment/reproducibility/venue alignment.
FORBIDDEN: title-overlap, embedding-only, buzzword retrieval, generic AI surveys, semantically adjacent contamination.
Reject unrelated anomaly/surveillance/blockchain/cyber/medical/AV/IoT/fraud/edge-AI papers unless same operational problem.

4. BENCHMARK-LINEAGE — Mission ontology, modality, deployment, registry ONLY.
FORBIDDEN: BM25, DPR, MRR, BLEU/ROUGE, RL reward, forecast/horizon, reranker metrics unless mission-native.

5. GAP GENERATION — Publication-grade gaps only (see gap governance block in gap stage).

6. NOVELTY — Operational robustness, deployment realism, uncertainty, edge survivability, benchmark-native gains.
FORBIDDEN: acronym invention, architecture stacking (e.g. YOLO+GAN+PPO), "AI-powered" novelty.

7. DEPLOYMENT — Latency, throughput, hardware, memory, quantization (INT8/FP16), p50/p95, FPS, compute budget required.

8. MODALITY ISOLATION — No modality/benchmark/operational crossover; no broad AI detection clustering.
{modality_addon}
9. WRITING — Professional, concise, evidence-grounded. FORBIDDEN: revolutionary, cutting-edge, game-changing, vague SOTA.

10. REPORT — 11 sections (Identity, Problem Definition, Gap, Contribution, Architecture, Benchmark Governance,
Stress Testing, Deployment Realism, Risk Governance, Reproducibility, Scientific Verdict).

11. EXECUTION — Validator ALWAYS overrides generation. HALT on contamination; reject invalid routing, benchmark mismatch,
literature contamination, semantic over-expansion, unsupported novelty, modality crossover.

FINAL PRIORITY: mission ontology > ontology lineage > benchmark lineage > modality lineage > deployment realism >
robustness science > literature credibility > semantic continuity > reproducibility > interdisciplinary validation > semantic similarity.

{_targets_line()}
""".strip()
    try:
        from config.orion_universal_failure_correction import (
            universal_failure_correction_binding_block,
            universal_failure_correction_enabled,
        )

        if universal_failure_correction_enabled():
            ufc = universal_failure_correction_binding_block(topic, compact=compact)
            if ufc:
                body = f"{body}\n\n---\n{ufc}"
    except ImportError:
        pass
    try:
        from config.orion_x_research_document_quality import (
            research_document_quality_binding_block,
            research_document_quality_enabled,
        )

        if research_document_quality_enabled():
            rdq = research_document_quality_binding_block(topic, compact=compact)
            if rdq:
                body = f"{body}\n\n---\n{rdq}"
    except ImportError:
        pass
    if (not compact or orion_x_strict_mode()) and orion_x_enterprise_enabled():
        return f"{body}\n\n---\n{ORION_X_ORCHESTRATION_FULL}"
    return body


def orion_x_report_section_titles() -> Dict[int, str]:
    return {n: title for n, title in ORION_X_REPORT_SECTIONS}
