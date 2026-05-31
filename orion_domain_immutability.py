"""
ORION X — domain immutability: seal lock, audit foreign terms, silent heal (optional layer).
Works with quantum domain NLP routing.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Sequence, Tuple

from orion_domain_specialized_agents import (
    agent_for_profile,
    benchmark_prose,
    deployment_prose,
    foreign_contamination_terms,
    methodology_steps,
    profile_for_registry_family,
    stress_prose,
)
from orion_quantum_domain_nlp import enrich_domain_intelligence, resolve_quantum_domain

_NARRATIVE_KEYS: Tuple[str, ...] = (
    "plan",
    "deployment_realism_narrative",
    "dataset_benchmark_narrative",
    "literature_review_narrative",
    "stress_testing_narrative",
    "reproducibility_narrative",
    "novelty",
    "novelty_validation",
    "gap_dossier",
    "executive_summary",
    "final_report",
    "research_proposal_markdown",
    "operational_risk_narrative",
)


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", str(text or "").strip().lower())


def _profile_from_payload(result: Dict[str, Any]) -> str:
    try:
        from orion_domain_runtime import profile_for_payload

        return profile_for_payload(result)
    except ImportError:
        pass
    domain = result.get("domain_intelligence") or {}
    lock = result.get("domain_immutability_lock") or {}
    prof = str(lock.get("immutability_profile") or domain.get("immutability_profile") or "").strip()
    if prof and prof not in {"general", "unresolved_domain"}:
        return prof
    fam = str(lock.get("canonical_family") or domain.get("canonical_family") or "")
    return profile_for_registry_family(fam) if fam else "general"


def seal_domain_immutability_lock(result: Dict[str, Any]) -> Dict[str, Any]:
    out = dict(result)
    topic = str(out.get("topic") or "")
    ontology_lock = out.get("ontology_lock") if isinstance(out.get("ontology_lock"), dict) else {}
    domain = dict(out.get("domain_intelligence") or {})

    quantum = resolve_quantum_domain(topic, ontology_lock=ontology_lock)
    domain = enrich_domain_intelligence(domain, topic, ontology_lock=ontology_lock)

    profile = str(quantum["immutability_profile"] or "general")
    lock = {
        "topic_title": topic,
        "canonical_family": quantum["canonical_family"],
        "immutability_profile": profile,
        "specialized_agent": quantum["specialized_agent"],
        "blocked_terms": quantum.get("blocked_terms") or [],
        "blocked_agents": quantum.get("blocked_agents") or [],
        "infrastructure_native": quantum.get("infrastructure_native") or [],
        "benchmark_native": quantum.get("benchmark_native") or [],
        "stress_native": quantum.get("stress_native") or [],
        "routing_rationale": quantum.get("routing_rationale") or "",
        "quantum_override": bool(quantum.get("quantum_override")),
        "operational_ecosystem_lock": bool(quantum.get("operational_ecosystem_lock")),
        "operational_semantics_score": quantum.get("operational_semantics_score"),
        "ai_architecture_only_score": quantum.get("ai_architecture_only_score"),
        "sealed": True,
    }
    try:
        spec = agent_for_profile(profile)
        if spec.get("benchmarks"):
            lock["benchmark_native"] = list(spec["benchmarks"])
        if spec.get("stress"):
            lock["stress_native"] = list(spec["stress"])
        if spec.get("infrastructure"):
            lock["infrastructure_native"] = list(spec["infrastructure"])
    except Exception:
        pass
    out["domain_immutability_lock"] = lock
    out["domain_intelligence"] = domain

    if isinstance(ontology_lock, dict):
        ontology_lock = dict(ontology_lock)
        ontology_lock["registry_key"] = lock["canonical_family"]
        ontology_lock["immutability_profile"] = lock["immutability_profile"]
        ontology_lock["domain_immutability_lock"] = lock
        out["ontology_lock"] = ontology_lock
    return out


def build_immutable_context(result: Dict[str, Any]) -> Dict[str, Any]:
    lock = dict(result.get("domain_immutability_lock") or {})
    canonical = str(lock.get("canonical_family") or (result.get("domain_intelligence") or {}).get("canonical_family") or "")
    profile = str(lock.get("immutability_profile") or _profile_from_payload(result))
    agent_key = canonical or profile
    agent = agent_for_profile(agent_key)
    return {
        "profile": profile,
        "agent_key": agent_key,
        "canonical_family": canonical,
        "blocked_terms": list(lock.get("blocked_terms") or []) + list(agent.get("blocked") or []),
        "foreign_terms": foreign_contamination_terms(profile, canonical_family=canonical),
        "agent": agent,
    }


def _foreign_term_in_text(text: str, term: str) -> bool:
    t = _norm(term)
    if not t:
        return False
    if " " in t or len(t) > 4:
        return t in _norm(text)
    return re.search(rf"(?<![a-z0-9]){re.escape(t)}(?![a-z0-9])", _norm(text)) is not None


def audit_domain_immutability(result: Dict[str, Any]) -> Dict[str, Any]:
    ctx = build_immutable_context(result)
    profile = ctx["profile"]
    blob = _norm(" ".join([str(result.get("topic") or "")] + [str(result.get(k) or "") for k in _NARRATIVE_KEYS]))
    foreign = ctx["foreign_terms"]
    hits: List[Dict[str, str]] = []
    for term in foreign:
        t = _norm(term)
        if len(t) >= 3 and _foreign_term_in_text(blob, t):
            hits.append({"term": term, "profile_violation": profile})
    contaminated_keys: List[str] = []
    for key in _NARRATIVE_KEYS:
        text = _norm(str(result.get(key) or ""))
        if not text:
            continue
        for term in foreign[:40]:
            if _foreign_term_in_text(text, term):
                contaminated_keys.append(key)
                break
    return {
        "passed": len(hits) == 0 and len(contaminated_keys) == 0,
        "profile": profile,
        "foreign_hits": hits[:20],
        "contaminated_keys": list(dict.fromkeys(contaminated_keys)),
        "hit_count": len(hits),
    }


def purge_latent_template_residue(result: Dict[str, Any]) -> Dict[str, Any]:
    out = dict(result)
    out.pop("_prior_methodology_template", None)
    out.pop("_prior_deployment_template", None)
    meta = dict(out.get("_report_runtime") or {})
    meta["latent_purge"] = True
    out["_report_runtime"] = meta
    return out


def _scrub_foreign_terms(text: str, foreign: Sequence[str]) -> str:
    out = str(text or "")
    for term in foreign:
        t = str(term or "").strip()
        if len(t) < 3:
            continue
        if " " in t or len(t) > 4:
            out = re.sub(re.escape(t), "", out, flags=re.I)
        else:
            out = re.sub(rf"(?<![a-z0-9]){re.escape(t)}(?![a-z0-9])", "", out, flags=re.I)
        if "/" in t:
            for part in t.split("/"):
                part = part.strip()
                if len(part) >= 3:
                    out = re.sub(rf"(?<![a-z0-9]){re.escape(part)}(?![a-z0-9])", "", out, flags=re.I)
    return re.sub(r"[ \t]+", " ", out).strip()


def _scrub_foreign_terms_preserve_lines(text: str, foreign: Sequence[str]) -> str:
    return "\n".join(
        line for line in (_scrub_foreign_terms(line, foreign) for line in str(text or "").splitlines()) if line
    )


def _regenerate_section(result: Dict[str, Any], key: str, profile: str, topic: str) -> str:
    try:
        from orion_domain_systems_cognition import (
            SystemsDocumentMemory,
            build_benchmark_governance,
            build_failure_stress,
            build_hardware_deployment,
            build_operational_risk,
            build_physics_methodology,
            build_reproducibility_systems,
        )
        from orion_scientific_cognition import build_cognition_context

        ctx = build_cognition_context(result)
        memory = SystemsDocumentMemory(topic=topic, profile=profile)
        gap = dict(result.get("research_gap_contract") or {})
        constraints = str(result.get("constraints") or "")

        if key == "plan":
            return build_physics_methodology(topic, ctx, constraints, memory, gap_contract=gap)
        if key == "deployment_realism_narrative":
            return build_hardware_deployment(topic, ctx, memory)
        if key == "dataset_benchmark_narrative":
            return build_benchmark_governance(topic, ctx, memory)
        if key == "stress_testing_narrative":
            return build_failure_stress(topic, ctx, memory)
        if key == "operational_risk_narrative":
            return build_operational_risk(topic, ctx, memory)
        if key == "reproducibility_narrative":
            return build_reproducibility_systems(topic, ctx, memory)
    except ImportError:
        pass

    from orion_downstream_refinement import (
        build_dataset_benchmark_narrative,
        build_methodology_plan_prose,
        build_reproducibility_prose,
        build_stress_testing_prose,
        build_verdict_prose,
    )

    gap = dict(result.get("research_gap_contract") or {})
    constraints = str(result.get("constraints") or "")

    if key == "plan":
        return build_methodology_plan_prose(topic, profile, constraints, gap_contract=gap)
    if key == "deployment_realism_narrative":
        return deployment_prose(profile, topic)
    if key == "dataset_benchmark_narrative":
        return benchmark_prose(profile, topic)
    if key == "stress_testing_narrative":
        return f"{stress_prose(profile, topic)} {build_stress_testing_prose(profile, topic)}"
    if key == "reproducibility_narrative":
        return build_reproducibility_prose(result)
    if key in ("executive_summary", "novelty", "novelty_validation"):
        return build_verdict_prose(result, gap)
    return ""


def apply_domain_immutability(result: Dict[str, Any]) -> Dict[str, Any]:
    try:
        from orion_domain_immutability_core import apply_absolute_domain_immutability

        return apply_absolute_domain_immutability(result)
    except ImportError:
        pass
    out = seal_domain_immutability_lock(result)
    out = purge_latent_template_residue(out)
    audit = audit_domain_immutability(out)
    if audit.get("passed"):
        out["_domain_immutability_audit"] = {**audit, "healed": False}
        return out

    ctx = build_immutable_context(out)
    profile = str(ctx["profile"])
    topic = str(out.get("topic") or "")
    foreign = list(ctx["foreign_terms"])

    for key in audit.get("contaminated_keys") or []:
        rebuilt = _regenerate_section(out, key, profile, topic)
        if rebuilt:
            out[key] = rebuilt

    _MULTILINE_NARRATIVE_KEYS = frozenset({"plan"})

    for key in _NARRATIVE_KEYS:
        val = out.get(key)
        if isinstance(val, str) and val:
            if key in _MULTILINE_NARRATIVE_KEYS:
                out[key] = _scrub_foreign_terms_preserve_lines(val, foreign)
            else:
                out[key] = _scrub_foreign_terms(val, foreign)

    gap = dict(out.get("research_gap_contract") or {})
    if gap.get("summary"):
        gap["summary"] = _scrub_foreign_terms(str(gap["summary"]), foreign)
        out["research_gap_contract"] = gap
        out["gap_dossier"] = gap["summary"]

    final_audit = audit_domain_immutability(out)
    out["_domain_immutability_audit"] = {**final_audit, "healed": True, "prior_hits": audit.get("hit_count", 0)}
    return out


def validate_domain_consistency(result: Dict[str, Any]) -> Dict[str, Any]:
    audit = audit_domain_immutability(result)
    lock = result.get("domain_immutability_lock") or {}
    checks = {
        "domain_lock_sealed": bool(lock.get("sealed")),
        "profile_set": bool(lock.get("immutability_profile")),
        "no_foreign_terms": audit.get("passed", False),
    }
    return {"passed": all(checks.values()), "checks": checks, "audit": audit}
