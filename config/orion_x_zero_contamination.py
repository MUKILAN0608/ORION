"""
ORION X — Zero-contamination core reconstruction (hard execution enforcement).
Non-bypassable validator authority over ontology, benchmarks, literature, clusters, methodology, reports.
"""

from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional

from config.orion_x_benchmark_firewall import (
    audit_benchmark_firewall,
    classify_benchmark_family,
    detect_generic_methodology_hard,
    zero_contamination_hard_fail_enabled,
)

_TIER1_VENUES = (
    "cvpr",
    "iccv",
    "eccv",
    "miccai",
    "neurips",
    "nips",
    "icml",
    "iclr",
    "kdd",
    "aaai",
    "ijcai",
    "ieee",
    "acm",
    "nature",
    "science",
    "lancet",
    "pattern recognition",
    "transactions",
    "sensys",
    "ccs",
    "usenix",
)

_DOMAIN_METHODOLOGY: Dict[str, str] = {
    "industrial_phm": """
[METHODOLOGY — INDUSTRIAL DEFECT / PHM (MANDATORY)]
Include: texture representation learning; patch-level anomaly localization; industrial-domain adaptation;
manufacturing-line latency optimization; explainable defect heatmaps; OOD defect regimes; sensor fusion on line.
FORBIDDEN: generic collect dataset / train model / deploy only.
""",
    "federated_ml": """
[METHODOLOGY — FEDERATED FRAUD / PRIVACY (MANDATORY)]
Include: secure aggregation; client-bank partitioning; encrypted gradient exchange; adversarial client defense;
privacy budget (epsilon/delta); non-IID client drift; fraud-class imbalance under federation.
FORBIDDEN: generic ML lifecycle scaffold; retrieval metrics unless IR mission.
""",
    "computer_vision": """
[METHODOLOGY — COMPUTER VISION / DISASTER RESPONSE (MANDATORY)]
Include: edge sensor synchronization; split-computing orchestration; emergency alert propagation;
drone-edge coordination; fault-tolerant routing; calibration under distribution shift.
FORBIDDEN: BM25/BLEU/retrieval metrics; generic train/validate/deploy.
""",
    "medical_segmentation": """
[METHODOLOGY — MEDICAL IMAGING (MANDATORY)]
Include: lesion-boundary refinement; multimodal fusion; uncertainty calibration; explainability integration;
radiology workflow optimization; Hausdorff/Dice protocol; reader-study validation design.
FORBIDDEN: BLEU/BM25/MRR; generic ML scaffold.
""",
    "audio_sensing": """
[METHODOLOGY — URBAN AUDIO / ACOUSTIC (MANDATORY)]
Include: spectrogram hierarchy; MFCC/log-mel extraction; acoustic event segmentation; edge buffering;
low-latency inference; environmental noise robustness; multi-sensor time alignment.
FORBIDDEN: forecast/climate templates unless forecasting mission; generic ML scaffold.
""",
    "financial_fraud": """
[METHODOLOGY — FINANCIAL FRAUD / AML (MANDATORY)]
Include: secure aggregation (if federated); client-bank partitioning; encrypted gradient exchange; adversarial client defense;
privacy budget allocation; drift-aware optimization; class imbalance; calibration-aware fraud scoring (AUROC/PR-AUC/MCC).
FORBIDDEN: BLEU/BM25/segmentation metrics; generic train/validate/deploy scaffold.
""",
    "graph_financial_risk": """
[METHODOLOGY — GRAPH FINANCIAL RISK (MANDATORY)]
Include: inter-bank graph construction; temporal graph evolution; contagion propagation modeling;
volatility-aware embeddings; systemic-risk calibration; graph drift handling; stress-scenario simulation.
FORBIDDEN: retrieval/segmentation metrics; generic ML lifecycle.
""",
    "swarm_robotics": """
[METHODOLOGY — SWARM / MULTI-AGENT ROBOTICS (MANDATORY)]
Include: decentralized swarm synchronization; GPS-denied localization; adaptive path planning;
bandwidth-aware coordination; fault-tolerant swarm routing; edge swarm deployment; adversarial signal resistance.
FORBIDDEN: generic train/validate/deploy; embedding cluster labels; unrelated forecast templates.
""",
}


def zero_contamination_enabled() -> bool:
    val = os.getenv("ORION_X_ZERO_CONTAMINATION", "").strip().lower()
    if val in {"0", "false", "no", "off"}:
        return False
    if val in {"1", "true", "yes", "on"}:
        return True
    return os.getenv("ORION_X_ENTERPRISE_CORE", "true").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def zero_contamination_binding_block(topic: str = "") -> str:
    if not zero_contamination_enabled():
        return ""
    anchor = (topic or "[unspecified]").strip()[:800]
    family = classify_benchmark_family(topic)
    domain_meth = domain_methodology_addon(topic, None)
    ont_first = ""
    try:
        from config.orion_x_ontology_first_execution import ontology_first_binding_block

        ont_first = ontology_first_binding_block(topic)
    except ImportError:
        pass
    sci_exec = ""
    try:
        from config.orion_x_scientific_execution_core import mission_native_methodology_binding_block

        sci_exec = mission_native_methodology_binding_block(topic)
    except ImportError:
        pass
    try:
        from config.orion_x_enterprise_core import enterprise_binding_block

        ent = enterprise_binding_block(topic)
    except ImportError:
        ent = ""
    return f"""
[ORION X — ZERO-CONTAMINATION HARD ENFORCEMENT (NON-BYPASSABLE)]
Orchestration-governance contamination is FORBIDDEN. Semantic similarity is ALWAYS last priority.
HARD BENCHMARK FIREWALL: mission family={family}. Cross-family metrics → HARD FAIL + purge evaluation stack.
NO retrieval templates outside IR. NO forecast templates outside forecasting. NO RL without RL gate.
Literature: high-tier venues dominate; ontology-native only; depth fields mandatory per paper.
Clusters: human-readable only — invalid name → HARD FAIL cluster engine.
Methodology: mission-native operational execution — generic lifecycle → HARD FAIL REPORT.
Report: IEEE/Nature; unique sections; # REFERENCES from ranked corpus only.

MISSION: {anchor}
{ont_first}
{sci_exec}
{domain_meth}
{ent}
""".strip()


def domain_methodology_addon(topic: str, ontology_lock: Optional[Dict[str, Any]]) -> str:
    try:
        from config.orion_x_scientific_execution_core import resolve_domain_execution_profile

        profile = resolve_domain_execution_profile(topic, ontology_lock)
        if not profile.get("resolved"):
            return (
                "[METHODOLOGY — HARD FAIL]\n"
                "Domain profile unresolved. Purge universal templates and regenerate ontology/domain lock."
            )
        return (
            "[METHODOLOGY — DOMAIN-NATIVE LOCK (MANDATORY)]\n"
            f"Scientific domain: {profile.get('scientific_domain')}\n"
            f"Methodology family: {profile.get('methodology_family')}\n"
            f"Deployment family: {profile.get('deployment_family')}\n"
            f"Operational environment: {profile.get('operational_environment')}\n"
            f"Robustness constraints: {', '.join(profile.get('robustness_constraints') or [])}\n"
            f"Forbidden contamination terms: {', '.join(profile.get('forbidden_terms') or [])}\n"
            "Methodology must emerge only from these locked primitives."
        )
    except ImportError:
        family = classify_benchmark_family(topic, ontology_lock)
        return _DOMAIN_METHODOLOGY.get(family, "").strip()


def score_venue_tier_boost(ref: Dict[str, Any]) -> float:
    """High-tier venue weighting for literature credibility."""
    venue = f"{ref.get('venue', '')} {ref.get('journal', '')} {ref.get('source', '')}".lower()
    boost = 0.0
    for marker in _TIER1_VENUES:
        if marker in venue:
            boost = max(boost, 0.22)
    cites = 0.0
    try:
        cites = float(str(ref.get("citations") or "0"))
    except ValueError:
        pass
    cite_boost = min(0.12, 0.04 * (cites ** 0.25)) if cites > 5 else 0.0
    return round(boost + cite_boost, 4)


def filter_low_credibility_refs(
    refs: List[Dict[str, Any]],
    topic: str,
    *,
    min_credibility: Optional[float] = None,
) -> tuple[List[Dict[str, Any]], List[str]]:
    if not zero_contamination_enabled() or not refs:
        return list(refs or []), []
    threshold = min_credibility if min_credibility is not None else float(
        os.getenv("ORION_LIT_MIN_CREDIBILITY_ZERO", "0.38")
    )
    kept: List[Dict[str, Any]] = []
    dropped: List[str] = []
    for ref in refs:
        row = dict(ref)
        tier_boost = score_venue_tier_boost(row)
        cred = float(row.get("credibility_score", 0.35) or 0.35) + tier_boost
        align = float(row.get("ontology_native_score", row.get("mission_alignment_score", 0)) or 0)
        row["venue_tier_boost"] = tier_boost
        row["credibility_score"] = round(min(1.0, cred), 4)
        if cred < threshold and tier_boost < 0.15 and align < 0.35:
            dropped.append(str(row.get("title", ""))[:60])
            continue
        kept.append(row)
    return kept, dropped


def run_zero_contamination_audit(
    *,
    topic: str = "",
    plan: str = "",
    gap_text: str = "",
    report_text: str = "",
    literature_summary: str = "",
    cluster_labels: Optional[List[str]] = None,
    ontology_lock: Optional[Dict[str, Any]] = None,
    ranked_refs: Optional[List[Dict[str, Any]]] = None,
    phase_ledger: Optional[Dict[str, Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    violations: List[str] = []
    blob = "\n".join([plan, gap_text, report_text, literature_summary])

    if not ontology_lock or not ontology_lock.get("registry_key"):
        violations.append("ontology_hard_fail:missing_immutable_lock")

    bf_plan = audit_benchmark_firewall(plan, topic, ontology_lock)
    bf_report = audit_benchmark_firewall(report_text, topic, ontology_lock)
    violations.extend(bf_plan.get("violations") or [])
    violations.extend(bf_report.get("violations") or [])

    violations.extend(detect_generic_methodology_hard(plan))
    violations.extend(detect_generic_methodology_hard(report_text))

    try:
        from config.orion_x_scientific_execution_core import run_scientific_execution_audit

        sec = run_scientific_execution_audit(
            topic=topic,
            plan=plan,
            literature_summary=literature_summary,
            cluster_labels=cluster_labels,
            ranked_refs=ranked_refs,
            ontology_lock=ontology_lock,
            phase_ledger=phase_ledger,
        )
        violations.extend(sec.get("violations") or [])
    except ImportError:
        pass
    try:
        from config.orion_x_ontology_first_execution import audit_ontology_drift

        drift = audit_ontology_drift(topic, ontology_lock, blob)
        violations.extend(drift.get("violations") or [])
    except ImportError:
        pass
    try:
        from config.orion_x_enterprise_core import run_enterprise_orchestration_audit

        ent = run_enterprise_orchestration_audit(
            topic=topic,
            plan=plan,
            gap_text=gap_text,
            report_text=report_text,
            literature_summary=literature_summary,
            cluster_labels=cluster_labels,
            ontology_lock=ontology_lock,
            ranked_refs=ranked_refs,
        )
        violations.extend(ent.get("violations") or [])
    except ImportError:
        pass

    critical_prefixes = (
        "ontology_hard_fail",
        "benchmark_firewall",
        "retrieval_template",
        "forecast_template",
        "rl_template",
        "methodology_hard_fail",
        "cluster_forbidden",
        "report_missing_references",
        "literature_shallow",
        "cluster_forbidden",
        "execution_phase",
        "orchestration_collapse",
    )
    critical = [v for v in violations if any(v.startswith(p) for p in critical_prefixes)]
    hard_fail = zero_contamination_hard_fail_enabled() and bool(critical)

    return {
        "enabled": zero_contamination_enabled(),
        "passed": not violations,
        "violations": violations[:45],
        "critical_violations": critical[:25],
        "halt_recommended": hard_fail,
        "hard_fail_non_bypassable": hard_fail,
        "benchmark_family": classify_benchmark_family(topic, ontology_lock),
        "engine": "orion_x_zero_contamination",
    }


def hard_fail_report_markdown(topic: str, audit: Dict[str, Any]) -> str:
    fails = audit.get("critical_violations") or audit.get("violations") or []
    family = audit.get("benchmark_family", "unknown")
    return f"""# ORION X — HARD FAIL REPORT (ZERO-CONTAMINATION)

**Mission:** {topic[:200]}

**Status:** Synthesis halted — orchestration-governance contamination detected (non-bypassable).

**Benchmark family:** {family}

**Violations:**
{chr(10).join(f'- {v}' for v in fails[:20]) or '- unspecified'}

**Required actions:**
1. Regenerate ontology lock from mission root.
2. Purge contaminated literature and re-run ontology-native retrieval.
3. Regenerate benchmark-native evaluation (no cross-family metrics).
4. Replace generic methodology with mission-native 10-step blueprint.
5. Regenerate human-readable clusters and IEEE REFERENCES from ranked corpus only.

*Validator authority overrides generation. Re-run after remediation.*
"""
