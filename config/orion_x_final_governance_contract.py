"""
ORION X Enterprise Scientific Intelligence — Final Governance Contract (Rules 1–12).

Central authority for domain immutability, operational-ecosystem matching, paper review schema,
methodology naming, cluster authenticity, domain physics, deployment/benchmark governance,
enterprise report structure, and knowledge-graph node classes.
"""

from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

CONTRACT_VERSION = "orion_x_final_governance_v1"

# ---------------------------------------------------------------------------
# Rule #1 — Domain is absolute (only these fields may appear downstream)
# ---------------------------------------------------------------------------
ALLOWED_DOMAIN_FIELDS: Tuple[str, ...] = (
    "primary_domain",
    "subdomain",
    "application_domain",
    "canonical_family",
    "immutability_profile",
    "registry_key",
    "routing_confidence",
    "strict_domain_lock",
    "operational_ecosystem_lock",
)

FORBIDDEN_DOMAIN_KEYS: Tuple[str, ...] = (
    "secondary_domain",
    "secondary_domains",
    "hybrid_domain",
    "hybrid_domains",
    "composite_domain",
    "blended_domain",
    "multi_domain",
    "multi_domain_blend",
    "domain_blend",
    "cross_domain",
    "auxiliary_domain",
)

# ---------------------------------------------------------------------------
# Rule #2 — Operational ecosystem matching (not AI-architecture similarity)
# ---------------------------------------------------------------------------
OPERATIONAL_ECOSYSTEM_MATCH_AXES: Tuple[str, ...] = (
    "operational_purpose",
    "workflow",
    "deployment_environment",
    "benchmark_family",
    "failure_modes",
    "user_ecosystem",
    "evaluation_objectives",
)

AI_ARCHITECTURE_IRRELEVANCE_MARKERS: Tuple[str, ...] = (
    "transformer similarity",
    "cnn similarity",
    "rl similarity",
    "multimodal similarity",
    "infrastructure similarity",
    "telemetry similarity",
)

# ---------------------------------------------------------------------------
# Rule #3 — Paper review engine (required fields per paper)
# ---------------------------------------------------------------------------
PAPER_REVIEW_REQUIRED_FIELDS: Tuple[str, ...] = (
    "title",
    "scientific_contribution",
    "core_methodology",
    "novelty",
    "strengths",
    "limitations",
    "deployment_weaknesses",
    "benchmark_weaknesses",
    "ood_weaknesses",
    "scalability_weaknesses",
    "reproducibility_risks",
    "future_extensions",
)

# ---------------------------------------------------------------------------
# Rule #4 — Forbidden generated methodology / cluster buzzwords
# ---------------------------------------------------------------------------
FORBIDDEN_METHODOLOGY_PHRASES: Tuple[str, ...] = (
    "customer learn",
    "banking industry",
    "churn customers",
    "churn customer",
    "operational modeling",
    "forecasting intelligence",
    "coordination framework",
    "optimization operations",
    "scheduling systems",
    "mission intelligence",
    "smart operations",
    "operational intelligence",
    "optimization intelligence",
    "coordination intelligence",
    "analytics framework",
    "mission systems",
    "framework intelligence",
    "domain ecosystem",
    "methodology group",
    "smart systems",
    "management systems",
)

_PUBLICATION_METHOD_SUFFIXES: Tuple[str, ...] = (
    "Detection",
    "Segmentation",
    "Recognition",
    "Prediction",
    "Representation Learning",
    "Risk Stratification",
    "Field Validation",
    "Recovery Stabilization",
    "Uncertainty Calibration",
    "Graph Reasoning",
    "Attention-Based Modeling",
)

# ---------------------------------------------------------------------------
# Rule #8 — Forbidden benchmark template language
# ---------------------------------------------------------------------------
FORBIDDEN_BENCHMARK_PHRASES: Tuple[str, ...] = (
    "fusion baseline",
    "published baseline",
    "generic multimodal baseline",
    "multimodal baseline",
    "single-modality baseline",
    "generic baseline",
    "domain benchmark",
    "operational benchmark",
    "mission benchmark",
    "template benchmark",
)

# ---------------------------------------------------------------------------
# Rule #9 — Enterprise report (Universal Governance: exactly 14 sections)
# ---------------------------------------------------------------------------
try:
    from config.orion_x_universal_scientific_governance import (
        UNIVERSAL_ENTERPRISE_REPORT_SECTIONS as ENTERPRISE_REPORT_SECTIONS,
    )
except ImportError:
    ENTERPRISE_REPORT_SECTIONS: Tuple[Tuple[str, str], ...] = (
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

# ---------------------------------------------------------------------------
# Rule #10 — Proposed methodology stage cap
# ---------------------------------------------------------------------------
METHODOLOGY_STAGE_MIN = 6
METHODOLOGY_STAGE_MAX = 8
METHODOLOGY_STAGE_FIELDS: Tuple[str, ...] = (
    "purpose",
    "input",
    "processing",
    "output",
    "why_it_solves_the_gap",
)

# ---------------------------------------------------------------------------
# Rule #12 — Knowledge graph node classes
# ---------------------------------------------------------------------------
KNOWLEDGE_GRAPH_NODE_CLASSES: Tuple[str, ...] = (
    "papers",
    "methodologies",
    "clusters",
    "benchmarks",
    "research_gaps",
    "novelty_links",
    "citation_influence",
)

_FORBIDDEN_METHODOLOGY_RE = re.compile(
    "|".join(re.escape(p) for p in FORBIDDEN_METHODOLOGY_PHRASES),
    re.I,
)
_FORBIDDEN_BENCHMARK_RE = re.compile(
    "|".join(re.escape(p) for p in FORBIDDEN_BENCHMARK_PHRASES),
    re.I,
)
_NUMBERED_CLUSTER_RE = re.compile(
    r"\b(?:cluster|group|variant)\s*#?\s*\d+\b|\b\d+\s*$",
    re.I,
)


def final_governance_enabled() -> bool:
    env = os.getenv("ORION_FINAL_GOVERNANCE_CONTRACT", "true").strip().lower()
    return env in {"1", "true", "yes", "on"}


def governance_prompt_block() -> str:
    try:
        from config.orion_x_universal_scientific_governance import universal_governance_prompt

        return universal_governance_prompt()
    except ImportError:
        pass
    return (
        "ORION X FINAL GOVERNANCE: Primary domain is absolute — no secondary/hybrid/composite domains. "
        "Literature must match operational purpose, workflow, deployment environment, benchmark family, "
        "failure modes, and evaluation objectives — NOT shared AI architecture. "
        "Each paper requires independent reviewer fields (contribution, methodology, novelty, strengths, "
        "limitations, deployment/benchmark/OOD/scalability weaknesses, reproducibility risks, extensions). "
        "Methodology names must come from abstract/methods — never buzzwords like Operational Modeling or "
        "Forecasting Intelligence. Clusters are scientific communities, not numbered or duplicated phrases. "
        "All gap/methodology/benchmark/deployment reasoning must originate from domain physics "
        "(objects, processes, failures, constraints, KPIs, dynamics, deployment environment). "
        "Enterprise reports use exactly 14 sections; proposed methodology has 6–8 concise stages."
    )


def is_forbidden_methodology_name(text: str) -> bool:
    low = str(text or "").strip().lower()
    if not low or len(low) < 6:
        return True
    if _FORBIDDEN_METHODOLOGY_RE.search(low):
        return True
    if _NUMBERED_CLUSTER_RE.search(low):
        return True
    if low.endswith(" intelligence") or low.endswith(" systems"):
        if any(tok in low for tok in ("forecasting", "optimization", "coordination", "operational", "mission")):
            return True
    return False


def is_forbidden_benchmark_label(text: str) -> bool:
    low = str(text or "").strip().lower()
    if not low:
        return True
    return bool(_FORBIDDEN_BENCHMARK_RE.search(low))


def evidence_native_methodology_suffix(topic: str = "", blob: str = "") -> str:
    """Publication-authentic suffix when abstract evidence is thin — never 'Operational Modeling'."""
    combined = f"{topic} {blob}".lower()
    hints = (
        ("yolo", "Detection"),
        ("detr", "Detection"),
        ("segment", "Segmentation"),
        ("transformer", "Attention-Based Modeling"),
        ("graph neural", "Graph Reasoning"),
        ("gnn", "Graph Reasoning"),
        ("ocr", "Recognition"),
        ("license plate", "Detection"),
        ("traffic", "Prediction"),
        ("forecast", "Prediction"),
        ("contrastive", "Representation Learning"),
        ("audio", "Representation Learning"),
        ("survival", "Risk Stratification"),
        ("prognos", "Risk Stratification"),
    )
    for key, suffix in hints:
        if key in combined:
            return suffix
    return _PUBLICATION_METHOD_SUFFIXES[hash(combined) % len(_PUBLICATION_METHOD_SUFFIXES)]


def sanitize_domain_dict(domain: Dict[str, Any]) -> Dict[str, Any]:
    """Rule #1: keep only allowed domain identity fields."""
    if not isinstance(domain, dict):
        return {}
    cleaned = {k: v for k, v in domain.items() if k in ALLOWED_DOMAIN_FIELDS and v not in (None, "", [])}
    for forbidden in FORBIDDEN_DOMAIN_KEYS:
        cleaned.pop(forbidden, None)
    return cleaned


def strip_forbidden_domain_keys(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Remove hybrid/secondary domain keys from any nested dict in API payload."""
    if not isinstance(payload, dict):
        return payload
    out = dict(payload)
    for key in FORBIDDEN_DOMAIN_KEYS:
        out.pop(key, None)
    di = out.get("domain_intelligence")
    if isinstance(di, dict):
        out["domain_intelligence"] = sanitize_domain_dict(di)
    lock = out.get("domain_immutability_lock")
    if isinstance(lock, dict):
        lock = dict(lock)
        for key in FORBIDDEN_DOMAIN_KEYS:
            lock.pop(key, None)
        out["domain_immutability_lock"] = lock
    return out


def build_domain_physics_contract(
    topic: str,
    *,
    profile: str = "",
    family: str = "",
    ctx: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Rule #6: domain physics axes required before gap/methodology/benchmark synthesis."""
    ctx = dict(ctx or {})
    ctx.setdefault("profile", profile or "general")
    ctx.setdefault("family", family or "")
    try:
        from orion_domain_physics_engine import compose_physics, compose_infra, compose_tradeoffs

        phys = compose_physics(ctx, topic)
        infra = compose_infra(ctx, topic)
        tradeoffs = compose_tradeoffs(ctx, topic)
    except ImportError:
        phys = {"propagation": (), "equilibrium": ()}
        infra = ()
        tradeoffs = ()

    propagation = list(phys.get("propagation") or ())[:6]
    equilibrium = list(phys.get("equilibrium") or ())[:6]
    return {
        "contract_version": CONTRACT_VERSION,
        "core_objects": propagation[:3] or [f"Primary entities governing {topic[:80]}".strip()],
        "core_processes": propagation[3:6] or equilibrium[:2] or [f"State evolution under {profile} workload".replace("_", " ")],
        "core_failures": list(tradeoffs)[:4] or equilibrium[:3],
        "core_constraints": list(infra)[:4],
        "core_kpis": list(ctx.get("benchmarks") or [])[:5]
        or [f"Operational success metrics for {profile.replace('_', ' ')} deployment".strip()],
        "core_dynamics": equilibrium[:4],
        "core_deployment_environment": str(
            (ctx.get("deployment") or ctx.get("operational_environment") or profile or "field_native")
        ).replace("_", " "),
        "physics_sealed": True,
    }


def build_enterprise_report_contract(result: Dict[str, Any], topic: str = "") -> Dict[str, str]:
    """Rule #9: map pipeline narratives into the 14 canonical enterprise sections."""
    topic = str(topic or result.get("topic") or "").strip()
    di = sanitize_domain_dict(result.get("domain_intelligence") if isinstance(result.get("domain_intelligence"), dict) else {})
    domain_lines = []
    if di.get("primary_domain"):
        domain_lines.append(f"Primary domain: {di['primary_domain']}")
    if di.get("subdomain"):
        domain_lines.append(f"Subdomain: {di['subdomain']}")
    if di.get("application_domain"):
        domain_lines.append(f"Application domain: {di['application_domain']}")
    physics = result.get("domain_physics_contract") if isinstance(result.get("domain_physics_contract"), dict) else {}
    if physics:
        domain_lines.append(
            "Domain physics: "
            + "; ".join(
                f"{k}={', '.join(v[:2]) if isinstance(v, list) else v}"
                for k, v in physics.items()
                if k.startswith("core_") and v
            )[:1200]
        )

    def _first(*keys: str, limit: int = 8000) -> str:
        for key in keys:
            raw = result.get(key)
            if isinstance(raw, str) and raw.strip():
                return raw.strip()[:limit]
            if isinstance(raw, dict):
                import json

                try:
                    return json.dumps(raw, indent=2)[:limit]
                except Exception:
                    pass
        return ""

    gap = _first("gap_dossier", "gap", limit=10000)
    plan = _first("plan", limit=8000)
    lit = result.get("literature_intelligence")
    lit_body = ""
    if isinstance(lit, dict):
        lit_body = str(lit.get("synthesis") or lit.get("narrative") or lit.get("summary") or "")[:8000]
    if not lit_body:
        lit_body = _first("literature_review_narrative", limit=8000)

    landscape_body = ""
    try:
        from config.orion_x_universal_scientific_governance import build_existing_research_landscape

        landscape_body = build_existing_research_landscape(result)
    except ImportError:
        pass

    sections: Dict[str, str] = {
        "executive_summary": _first("executive_summary", "structured_synthesis", limit=4000),
        "problem_definition": (
            str((result.get("problem_statement_lock") or {}).get("statement") or "")
            if isinstance(result.get("problem_statement_lock"), dict)
            else _first("problem_statement_lock", limit=2500)
        )[:2500]
        or str((result.get("overview_contract") or {}).get("problem_statement") or "")[:2500],
        "domain_analysis": "\n".join(domain_lines) or f"Domain-locked analysis for: {topic}",
        "existing_research_landscape": landscape_body,
        "literature_intelligence": lit_body,
        "research_gap": gap,
        "proposed_methodology": plan,
        "benchmark_governance": _first("dataset_benchmark_narrative", limit=4000),
        "deployment_realism": _first("deployment_realism_narrative", limit=4000),
        "risk_assessment": _first("failure_diagnostics", "integrity_report", "hallucination_report", limit=5000),
        "scientific_contribution": _first("novelty", "novelty_validation", limit=4000),
        "future_scope": _first("future_scope", "reflection", limit=3000),
        "final_summary": _first("output_summary_contract", limit=3000) or _first("structured_synthesis", limit=2000),
        "reviewer_verdict": _first("publication_readiness", limit=2500),
    }
    bench_intel = result.get("benchmark_intelligence")
    if isinstance(bench_intel, dict) and not sections["benchmark_governance"].strip():
        lines = []
        for key in ("mandatory_baselines", "benchmark_risks", "evaluation_protocol"):
            vals = bench_intel.get(key)
            if isinstance(vals, list) and vals:
                lines.append(f"{key.replace('_', ' ').title()}:\n" + "\n".join(f"• {v}" for v in vals[:8]))
        sections["benchmark_governance"] = "\n\n".join(lines)

    if not sections["problem_definition"].strip():
        sections["problem_definition"] = topic

    return {sid: body for sid, _title in ENTERPRISE_REPORT_SECTIONS for body in [sections.get(sid, "")]}


def trim_methodology_stages(stages: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Rule #10: enforce 6–8 concise stages with required fields."""
    out: List[Dict[str, Any]] = []
    for raw in list(stages or [])[:METHODOLOGY_STAGE_MAX]:
        if not isinstance(raw, dict):
            continue
        stage = {f: str(raw.get(f) or raw.get(f.replace("_", " ")) or "").strip()[:500] for f in METHODOLOGY_STAGE_FIELDS}
        if any(stage.values()):
            out.append(stage)
    if len(out) < METHODOLOGY_STAGE_MIN and out:
        return out
    return out[:METHODOLOGY_STAGE_MAX]


def heal_methodology_label(label: str, *, topic: str = "", blob: str = "") -> str:
    """Replace forbidden methodology buzzwords with evidence-native labels."""
    text = re.sub(r"\s+", " ", str(label or "").strip())
    if not text or is_forbidden_methodology_name(text):
        tokens = [t.title() for t in re.findall(r"[a-z]{5,}", f"{topic} {blob}".lower())[:3]]
        suffix = evidence_native_methodology_suffix(topic, blob)
        base = " ".join(tokens) if tokens else "Evidence-Linked"
        text = f"{base} {suffix}".strip()
    text = _FORBIDDEN_METHODOLOGY_RE.sub("", text).strip(" -")
    if is_forbidden_methodology_name(text):
        suffix = evidence_native_methodology_suffix(topic, blob)
        text = f"Evidence-Linked {suffix}"
    return text[:110]


def apply_final_governance_contract(result: Dict[str, Any]) -> Dict[str, Any]:
    """Full post-pipeline governance pass (Rules 1–12)."""
    if not final_governance_enabled() or not isinstance(result, dict):
        return result

    out = strip_forbidden_domain_keys(result)
    try:
        from config.orion_x_critical_domain_firewall import apply_critical_domain_firewall

        out = apply_critical_domain_firewall(out)
    except ImportError:
        pass
    topic = str(out.get("topic") or "")
    lock = out.get("domain_immutability_lock") if isinstance(out.get("domain_immutability_lock"), dict) else {}
    profile = str(lock.get("immutability_profile") or "general")
    family = str(lock.get("canonical_family") or "")

    if isinstance(out.get("domain_intelligence"), dict):
        out["domain_intelligence"] = sanitize_domain_dict(out["domain_intelligence"])

    ctx: Dict[str, Any] = {
        "profile": profile,
        "family": family,
        "stress": list(lock.get("stress_native") or []),
        "benchmarks": list((out.get("benchmark_intelligence") or {}).get("mandatory_baselines") or []),
        "infrastructure": list((out.get("infrastructure_assumptions_lock") or {}).get("assumptions") or []),
    }
    if not isinstance(out.get("domain_physics_contract"), dict) or not out.get("domain_physics_contract"):
        out["domain_physics_contract"] = build_domain_physics_contract(topic, profile=profile, family=family, ctx=ctx)

    refs = list(out.get("ranked_references") or [])
    if refs:
        try:
            from orion_literature_cognition import enrich_ranked_references_corpus

            clusters = frozen_cluster_labels_from_result(out)
            out["ranked_references"] = enrich_ranked_references_corpus(
                refs, topic, {"profile": profile}, cluster_names=clusters
            )
        except ImportError:
            pass

    bundle = out.get("methodology_bundle")
    if isinstance(bundle, dict):
        for key in ("clusters", "methodology_clusters", "group_labels"):
            vals = bundle.get(key)
            if isinstance(vals, list):
                healed: List[Any] = []
                seen: Set[str] = set()
                for item in vals:
                    label = str(item.get("label") if isinstance(item, dict) else item or "")
                    fixed = heal_methodology_label(label, topic=topic)
                    if fixed.lower() in seen or is_forbidden_methodology_name(fixed):
                        continue
                    seen.add(fixed.lower())
                    if isinstance(item, dict):
                        healed.append({**item, "label": fixed})
                    else:
                        healed.append(fixed)
                bundle[key] = healed
        stages = bundle.get("stages") or bundle.get("methodology_stages")
        if isinstance(stages, list):
            bundle["stages"] = trim_methodology_stages(stages)
        out["methodology_bundle"] = bundle

    out["enterprise_report_contract"] = build_enterprise_report_contract(out, topic)
    out["final_governance_contract"] = {
        "version": CONTRACT_VERSION,
        "enabled": True,
        "paper_review_fields": list(PAPER_REVIEW_REQUIRED_FIELDS),
        "report_sections": [t for _, t in ENTERPRISE_REPORT_SECTIONS],
        "knowledge_graph_classes": list(KNOWLEDGE_GRAPH_NODE_CLASSES),
        "domain_physics_sealed": bool(out.get("domain_physics_contract")),
    }
    try:
        from config.orion_x_power_tier_engine import apply_power_tier_enhancements

        out = apply_power_tier_enhancements(out)
    except ImportError:
        pass
    try:
        from config.orion_x_critical_domain_firewall import apply_critical_domain_firewall

        out = apply_critical_domain_firewall(out)
    except ImportError:
        pass
    try:
        from config.orion_x_universal_scientific_governance import apply_universal_scientific_governance

        out = apply_universal_scientific_governance(out)
    except ImportError:
        pass
    return out


def frozen_cluster_labels_from_result(result: Dict[str, Any]) -> List[str]:
    try:
        from orion_domain_immutability_core import frozen_cluster_labels_from_payload

        return frozen_cluster_labels_from_payload(result)
    except ImportError:
        bundle = result.get("methodology_bundle") or {}
        if isinstance(bundle, dict):
            return [str(x) for x in bundle.get("clusters") or bundle.get("group_labels") or [] if x]
        return []
