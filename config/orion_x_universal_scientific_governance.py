"""
ORION X — Universal Scientific Governance Prompt (system directive).

Reviewer-grade scientific intelligence: domain correctness > completeness.
Wires into LLM prompts, enterprise reports, and pre-return ontology audit.
"""

from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional, Sequence, Tuple

UNIVERSAL_GOVERNANCE_VERSION = "orion_x_universal_scientific_governance_v1"

# 14-section enterprise report (Universal prompt § Report Generation)
UNIVERSAL_ENTERPRISE_REPORT_SECTIONS: Tuple[Tuple[str, str], ...] = (
    ("executive_summary", "1. Executive Summary"),
    ("problem_definition", "2. Problem Definition"),
    ("domain_analysis", "3. Domain Analysis"),
    ("existing_research_landscape", "4. Existing Research Landscape"),
    ("literature_intelligence", "5. Literature Intelligence"),
    ("research_gap", "6. Research Gap"),
    ("proposed_methodology", "7. Proposed Methodology"),
    ("benchmark_governance", "8. Benchmark Governance"),
    ("deployment_realism", "9. Deployment Realism"),
    ("risk_assessment", "10. Risk Assessment"),
    ("scientific_contribution", "11. Scientific Contribution"),
    ("future_scope", "12. Future Scope"),
    ("final_summary", "13. Final Summary"),
    ("reviewer_verdict", "14. Reviewer Verdict"),
)

_ONTOLOGY_AUDIT_KEYS: Tuple[str, ...] = tuple(s for s, _ in UNIVERSAL_ENTERPRISE_REPORT_SECTIONS)


def universal_scientific_governance_enabled() -> bool:
    env = os.getenv("ORION_UNIVERSAL_SCIENTIFIC_GOVERNANCE", "true").strip().lower()
    return env in {"1", "true", "yes", "on"}


def universal_governance_prompt(*, topic: str = "", domain_lock: Optional[Dict[str, str]] = None) -> str:
    """Full universal governance directive for Gemini / agent system prompts."""
    lock = domain_lock or {}
    primary = lock.get("primary_domain") or "[determine from mission]"
    sub = lock.get("subdomain") or "[determine from mission]"
    app = lock.get("application_domain") or "[determine from mission]"
    mission = (topic or "").strip()[:600]
    return f"""ORION X — UNIVERSAL SCIENTIFIC GOVERNANCE (BINDING)

MISSION: Reviewer-grade scientific intelligence. Publication-quality, domain-correct output.
HIGHEST PRIORITY: DOMAIN CORRECTNESS. Wrong-domain content is forbidden. Missing content > incorrect content.

DOMAIN GOVERNANCE (lock before any other output):
- Primary Domain: {primary}
- Subdomain: {sub}
- Application Domain: {app}
Output ONLY these three domain fields. NEVER: Secondary/Hybrid/Composite/Blended Domain.
Once locked, ALL reasoning stays inside this domain.

MISSION TOPIC: {mission or "[unspecified]"}

DOMAIN FIREWALL — validate literature, methodologies, clusters, benchmarks, deployment, gaps,
contributions, risk, recommendations. Foreign operational ecosystem → REJECT and REGENERATE.
No blend, soft-match, cross-domain inference. Shared AI architecture/infrastructure ≠ shared domain.
Operational ecosystem similarity is mandatory.

LITERATURE — relevant only when problem, operational objective, workflow, deployment environment,
benchmark family, and failure modes match. Reject papers matching only model architecture, transformers,
RL, multimodal design, or infrastructure similarity.

PAPER REVIEW (every paper, independent): Title, Scientific Contribution, Core Methodology, Novelty,
Strengths, Limitations, Deployment Weaknesses, Benchmark Weaknesses, OOD Weaknesses,
Scalability Weaknesses, Reproducibility Risks, Future Extensions.
No duplicate limitations, no generic/template reviewer text.

METHODOLOGY — from abstract, methods section, experimental design, algorithmic contribution ONLY.
Reject title fragments, keywords, buzzwords, domain labels. Names must be authentic, concise, domain-native.

CLUSTERS — scientific subfields / methodology / benchmark ecosystems. Unique, domain-native;
no duplicates, numbered variants, phrase families, synthetic buzzwords.

DOMAIN PHYSICS before gaps, methodologies, deployment, benchmarks, contributions:
Core Objects, Core Processes, Core Failures, Core Constraints, Core KPIs, Core Dynamics,
Core Deployment Environment. Never derive from infrastructure abstractions.

DEPLOYMENT — real environments, users, workflows, constraints; domain-native only.
BENCHMARKS — real operational objectives and success criteria; no generic/template baselines.

REPORT — exactly 14 sections: Executive Summary, Problem Definition, Domain Analysis,
Existing Research Landscape, Literature Intelligence, Research Gap, Proposed Methodology,
Benchmark Governance, Deployment Realism, Risk Assessment, Scientific Contribution,
Future Scope, Final Summary, Reviewer Verdict. No duplicates, template spam, infrastructure spam.

ONTOLOGY AUDIT before return: domain/methodology/deployment/benchmark/literature consistency.
Foreign terminology → reject section and regenerate until clean.

Behave as: senior researcher + peer reviewer + domain expert + scientific architect.
Never as: keyword matcher, template generator, semantic similarity engine, generic report writer.

Priority: (1) Domain Correctness (2) Literature Authenticity (3) Methodology Quality
(4) Scientific Rigor (5) Deployment Realism (6) Report Quality.
Domain Correctness > Completeness. Scientific Authenticity > Length. Reviewer Trust > Volume.
""".strip()


def _section_text(result: Dict[str, Any], section_id: str) -> str:
    erc = result.get("enterprise_report_contract")
    if isinstance(erc, dict):
        raw = str(erc.get(section_id) or "").strip()
        if raw:
            return raw
    mapping = {
        "executive_summary": ("executive_summary", "structured_synthesis"),
        "problem_definition": ("problem_statement_lock",),
        "domain_analysis": ("domain_intelligence",),
        "existing_research_landscape": ("literature_landscape", "literature_review_narrative"),
        "literature_intelligence": ("literature_intelligence", "literature_review_narrative"),
        "research_gap": ("gap_dossier", "gap"),
        "proposed_methodology": ("plan",),
        "benchmark_governance": ("dataset_benchmark_narrative",),
        "deployment_realism": ("deployment_realism_narrative",),
        "risk_assessment": ("failure_diagnostics", "integrity_report", "hallucination_report"),
        "scientific_contribution": ("novelty", "novelty_validation"),
        "future_scope": ("future_scope", "reflection"),
        "final_summary": ("output_summary_contract", "structured_synthesis"),
        "reviewer_verdict": ("publication_readiness",),
    }
    for key in mapping.get(section_id, ()):
        raw = result.get(key)
        if isinstance(raw, str) and raw.strip():
            return raw.strip()
        if isinstance(raw, dict) and section_id == "problem_definition":
            return str(raw.get("statement") or "").strip()
    return ""


def audit_ontology_report(
    result: Dict[str, Any],
    *,
    topic: str = "",
    bundle: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Ontology audit — foreign-domain sentences stripped from each report section.
    Returns audit metadata and mutates enterprise_report_contract when present.
    """
    topic = str(topic or result.get("topic") or "")
    if bundle is None:
        try:
            from config.orion_x_critical_domain_firewall import build_firewall_bundle

            bundle = build_firewall_bundle(result)
            bundle["topic"] = topic
        except ImportError:
            bundle = {"topic": topic, "domain_vocabulary": [], "forbidden_vocabulary": []}

    try:
        from config.orion_x_critical_domain_firewall import sanitize_text_block
    except ImportError:
        return {"passed": True, "sections_audited": 0, "violations": []}

    physics = result.get("domain_physics_contract") if isinstance(result.get("domain_physics_contract"), dict) else {}
    violations: List[Dict[str, str]] = []
    cleaned_sections: Dict[str, str] = {}

    physics_sections = frozenset(
        {
            "research_gap",
            "proposed_methodology",
            "benchmark_governance",
            "deployment_realism",
            "scientific_contribution",
        }
    )

    for section_id in _ONTOLOGY_AUDIT_KEYS:
        raw = _section_text(result, section_id)
        if not raw:
            continue
        cleaned, dropped = sanitize_text_block(
            raw,
            bundle,
            require_physics_anchor=section_id in physics_sections,
            physics=physics,
        )
        if dropped:
            for d in dropped[:5]:
                violations.append({"section": section_id, "detail": d[:200]})
        if cleaned:
            cleaned_sections[section_id] = cleaned
        elif raw:
            violations.append({"section": section_id, "detail": "section_empty_after_firewall"})

    erc = dict(result.get("enterprise_report_contract") or {}) if isinstance(result.get("enterprise_report_contract"), dict) else {}
    for sid, body in cleaned_sections.items():
        erc[sid] = body
    if erc:
        result["enterprise_report_contract"] = erc

    for key in (
        "gap_dossier",
        "plan",
        "deployment_realism_narrative",
        "dataset_benchmark_narrative",
        "executive_summary",
        "novelty",
    ):
        sid_map = {
            "gap_dossier": "research_gap",
            "plan": "proposed_methodology",
            "deployment_realism_narrative": "deployment_realism",
            "dataset_benchmark_narrative": "benchmark_governance",
            "executive_summary": "executive_summary",
            "novelty": "scientific_contribution",
        }
        sid = sid_map.get(key)
        if sid and sid in cleaned_sections:
            result[key] = cleaned_sections[sid]

    passed = len(violations) == 0 or all(
        v.get("detail") != "section_empty_after_firewall" for v in violations
    )
    return {
        "version": UNIVERSAL_GOVERNANCE_VERSION,
        "passed": passed,
        "sections_audited": len(cleaned_sections),
        "violations": violations[:24],
        "violation_count": len(violations),
    }


def build_existing_research_landscape(result: Dict[str, Any]) -> str:
    """Section 4 — trends, methodologies, benchmarks from literature_landscape."""
    landscape = result.get("literature_landscape") if isinstance(result.get("literature_landscape"), dict) else {}
    lines: List[str] = []
    for key, label in (
        ("scientific_trends", "Scientific trends"),
        ("dominant_methodologies", "Dominant methodologies"),
        ("benchmark_evolution", "Benchmark evolution"),
        ("deployment_ecosystems", "Deployment ecosystems"),
        ("operational_bottlenecks", "Operational bottlenecks"),
    ):
        vals = landscape.get(key)
        if isinstance(vals, list) and vals:
            lines.append(f"{label}:\n" + "\n".join(f"• {v}" for v in vals[:6]))
    consensus = str(landscape.get("literature_consensus") or "").strip()
    if consensus:
        lines.append(f"Literature consensus: {consensus}")
    challenges = landscape.get("unresolved_challenges") or []
    if isinstance(challenges, list) and challenges:
        lines.append("Unresolved challenges:\n" + "\n".join(f"• {c}" for c in challenges[:5]))
    if not lines:
        lit = result.get("literature_intelligence")
        if isinstance(lit, dict) and lit.get("dominant_clusters"):
            lines.append("Dominant clusters: " + ", ".join(str(c) for c in lit["dominant_clusters"][:6]))
    return "\n\n".join(lines)[:8000]


def apply_universal_scientific_governance(result: Dict[str, Any]) -> Dict[str, Any]:
    """Attach universal governance metadata and run ontology audit."""
    if not universal_scientific_governance_enabled() or not isinstance(result, dict):
        return result

    out = dict(result)
    topic = str(out.get("topic") or "")
    di = out.get("domain_intelligence") if isinstance(out.get("domain_intelligence"), dict) else {}
    try:
        from config.orion_x_critical_domain_firewall import build_domain_lock_step1

        lock = build_domain_lock_step1(di)
    except ImportError:
        lock = {
            k: str(di.get(k) or "")
            for k in ("primary_domain", "subdomain", "application_domain")
            if di.get(k)
        }

    out["universal_scientific_governance"] = {
        "version": UNIVERSAL_GOVERNANCE_VERSION,
        "enabled": True,
        "domain_lock": lock,
        "prompt_excerpt": universal_governance_prompt(topic=topic, domain_lock=lock)[:500],
    }

    try:
        from config.orion_x_final_governance_contract import build_enterprise_report_contract

        erc = build_enterprise_report_contract(out, topic)
        landscape_body = build_existing_research_landscape(out)
        if landscape_body:
            erc["existing_research_landscape"] = landscape_body
        out["enterprise_report_contract"] = erc
    except ImportError:
        pass

    audit = audit_ontology_report(out, topic=topic)
    out["ontology_audit"] = audit
    if not audit.get("passed"):
        out.setdefault("research_pipeline_warnings", [])
        if isinstance(out["research_pipeline_warnings"], list):
            out["research_pipeline_warnings"].append(
                f"universal_governance:ontology_audit:violations={audit.get('violation_count', 0)}"
            )

    return out
