"""
ORION X — canonical domain runtime wiring.

Single entry point to bind registry family, immutability profile, publication labels,
and domain-testing contracts before cognition / refinement layers run.
"""

from __future__ import annotations

from typing import Any, Dict, Optional


def _coerce_profile(profile: str, family: str) -> str:
    prof = str(profile or "").strip()
    if prof and prof not in {"general", "unresolved_domain", "multimodal_ai"}:
        return prof
    if not family:
        return prof or "general"
    try:
        from config.orion_x_domain_registrations import immutability_profile_for_family

        inferred = immutability_profile_for_family(family)
        if inferred and inferred != "general":
            return inferred
    except ImportError:
        pass
    try:
        from orion_family_agent_registry import family_agent_for

        spec_prof = str(family_agent_for(family).get("immutability_profile") or "")
        if spec_prof and spec_prof != "general":
            return spec_prof
    except ImportError:
        pass
    return prof or "general"


def wire_domain_runtime_context(
    result: Dict[str, Any],
    *,
    ontology_lock: Optional[Dict[str, Any]] = None,
    seed_family: str = "",
) -> Dict[str, Any]:
    """
    Resolve and seal domain intelligence for a report-scoped payload.

    Ensures canonical_family, immutability_profile, publication labels, and
    domain_testing_contract are aligned with the shared registry — no generic fallbacks.
    """
    out = dict(result)
    topic = str(out.get("topic") or "").strip()
    if not topic:
        return out

    sealed_lock = dict(out.get("domain_immutability_lock") or {})
    if sealed_lock.get("sealed") and sealed_lock.get("canonical_family"):
        family = str(sealed_lock.get("canonical_family") or "").strip()
        profile = str(sealed_lock.get("immutability_profile") or "").strip()
        if family and profile:
            from config.orion_x_domain_registrations import publication_labels_for_family

            labels = publication_labels_for_family(family)
            intelligence = dict(out.get("domain_intelligence") or {})
            intelligence.update(
                {
                    "canonical_family": family,
                    "immutability_profile": profile,
                    "specialized_agent": profile,
                    "primary_domain": intelligence.get("primary_domain") or labels.get("primary_domain"),
                    "secondary_domain": intelligence.get("secondary_domain") or labels.get("secondary_domain"),
                    "subdomain": intelligence.get("subdomain") or labels.get("subdomain"),
                    "application_domain": intelligence.get("application_domain") or labels.get("application_domain"),
                    "resolved": True,
                }
            )
            out["domain_intelligence"] = intelligence
            out["domain_testing_contract"] = {
                **dict(out.get("domain_testing_contract") or {}),
                "resolved_family": family,
                "immutability_profile": profile,
            }
            runtime = dict(out.get("report_runtime") or {})
            runtime.update({"domain_wired": True, "canonical_family": family, "immutability_profile": profile})
            out["report_runtime"] = runtime
            return out

    lock = ontology_lock if ontology_lock is not None else out.get("ontology_lock")
    prior = dict(out.get("domain_intelligence") or {})
    seed = seed_family or str(prior.get("canonical_family") or "")

    from config.orion_x_domain_intelligence import resolve_domain_intelligence
    from config.orion_x_domain_registrations import immutability_profile_for_family, publication_labels_for_family
    from orion_domain_physics_engine import resolve_registry_family

    intelligence = resolve_domain_intelligence(
        topic,
        ontology_lock=lock if isinstance(lock, dict) else None,
        seed_family=seed if seed not in {"", "unresolved_domain"} else "",
    )

    resolved_family = str(intelligence.get("canonical_family") or "").strip()
    resolved_profile = _coerce_profile(
        str(intelligence.get("immutability_profile") or intelligence.get("specialized_agent") or ""),
        resolved_family,
    )

    family = resolved_family
    profile = resolved_profile
    prior_family = str(prior.get("canonical_family") or "").strip()
    if prior_family and prior_family not in {"", "unresolved_domain", "multimodal_ai"}:
        seeded_profile = _coerce_profile(
            str(prior.get("immutability_profile") or prior.get("specialized_agent") or ""),
            prior_family,
        )
        contract_sealed = bool(prior.get("exact_keyword_hits") or prior.get("routing_confidence"))
        if contract_sealed and seeded_profile == resolved_profile:
            family = prior_family
            profile = seeded_profile
        elif not contract_sealed:
            corrected_family = resolve_registry_family(
                topic,
                {**prior, **intelligence, "canonical_family": family, "immutability_profile": profile},
                profile=profile,
            )
            if corrected_family and corrected_family not in {"", "unresolved_domain"}:
                family = corrected_family
                profile = _coerce_profile(profile, family)
    else:
        corrected_family = resolve_registry_family(
            topic,
            {**prior, **intelligence, "canonical_family": family, "immutability_profile": profile},
            profile=profile,
        )
        if corrected_family and corrected_family not in {"", "unresolved_domain"}:
            family = corrected_family
            profile = _coerce_profile(profile, family)

    labels = publication_labels_for_family(family)
    intelligence = {
        **prior,
        **intelligence,
        "canonical_family": family,
        "immutability_profile": profile,
        "specialized_agent": profile,
        "primary_domain": intelligence.get("primary_domain") or labels.get("primary_domain"),
        "secondary_domain": intelligence.get("secondary_domain") or labels.get("secondary_domain"),
        "subdomain": intelligence.get("subdomain") or labels.get("subdomain"),
        "application_domain": intelligence.get("application_domain") or labels.get("application_domain"),
        "resolved": bool(family and family not in {"unresolved_domain", "multimodal_ai"}),
    }
    out["domain_intelligence"] = intelligence

    domain_testing = dict(out.get("domain_testing_contract") or {})
    domain_testing.update(
        {
            "resolved_family": family,
            "immutability_profile": profile,
            "routing_confidence": intelligence.get("routing_confidence"),
            "routing_rationale": intelligence.get("routing_rationale"),
            "ambiguity_flag": intelligence.get("ambiguity_flag"),
        }
    )
    out["domain_testing_contract"] = domain_testing

    if isinstance(lock, dict):
        merged_lock = dict(lock)
        merged_lock["registry_key"] = family
        merged_lock["immutability_profile"] = profile
        merged_lock["domain_intelligence"] = intelligence
        out["ontology_lock"] = merged_lock

    runtime = dict(out.get("report_runtime") or {})
    runtime["domain_wired"] = True
    runtime["canonical_family"] = family
    runtime["immutability_profile"] = profile
    out["report_runtime"] = runtime
    return out


def profile_for_payload(result: Dict[str, Any]) -> str:
    """Coarse immutability profile for narrative / physics layers."""
    domain = result.get("domain_intelligence") or {}
    family = str(domain.get("canonical_family") or "").strip()
    return _coerce_profile(
        str(domain.get("immutability_profile") or domain.get("specialized_agent") or ""),
        family,
    )
