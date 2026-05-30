"""
ORION X — domain-locked keyword intelligence.

Derives a canonical domain contract from the existing shared domain registry and
execution profiles so the system scales across the broader taxonomy rather than a
small set of topic-specific hardcoded rules.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Sequence, Tuple

from config.orion_x_domain_registry import (
    _BASE_DOMAIN_ALIAS_GROUPS,
    DOMAIN_ALIAS_GROUPS,
    UNRESOLVED_DOMAIN,
    domain_lock_defaults,
    rank_domain_candidates,
    resolve_domain_family,
)
from config.orion_x_scientific_execution_core import resolve_domain_execution_profile

_NOISE = {
    "system",
    "systems",
    "framework",
    "platform",
    "model",
    "models",
    "intelligence",
    "analytics",
    "analysis",
    "artificial",
    "driven",
    "based",
    "using",
    "with",
    "real",
    "time",
    "adaptive",
    "autonomous",
    "study",
    "research",
}


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", str(text or "").strip().lower())


def _humanize(text: str) -> str:
    cleaned = str(text or "").replace("_", " ").strip()
    if not cleaned:
        return ""
    return re.sub(r"\s+", " ", cleaned).strip().title()


def _tokens(text: str, *, min_len: int = 3) -> List[str]:
    out: List[str] = []
    for tok in re.findall(r"[a-z0-9][a-z0-9+-]*", _norm(text)):
        if len(tok) < min_len or tok in _NOISE or tok in out:
            continue
        out.append(tok)
    return out


def _alias_score(topic_blob: str, alias: str) -> Tuple[int, int]:
    alias_norm = _norm(alias)
    if not alias_norm:
        return (0, 0)
    token_overlap = sum(1 for tok in _tokens(alias_norm) if tok in topic_blob)
    exact_bonus = 6 if alias_norm in topic_blob else 0
    return (exact_bonus + token_overlap, len(alias_norm))


def _candidate_aliases(family: str, topic_blob: str, *, limit: int = 18) -> List[str]:
    aliases = list(DOMAIN_ALIAS_GROUPS.get(family) or ())
    ranked = sorted(
        ((*_alias_score(topic_blob, alias), alias) for alias in aliases),
        key=lambda row: (-row[0], -row[1], row[2]),
    )
    matched = [alias for score, _, alias in ranked if score > 0][:limit]
    return matched or aliases[: min(limit, 12)]


def _display_aliases(family: str, topic_blob: str, *, limit: int = 12) -> List[str]:
    base_aliases = list(_BASE_DOMAIN_ALIAS_GROUPS.get(family) or ())
    if not base_aliases:
        return _candidate_aliases(family, topic_blob, limit=limit)
    ranked = sorted(
        ((*_alias_score(topic_blob, alias), alias) for alias in base_aliases),
        key=lambda row: (-row[0], -row[1], row[2]),
    )
    matched = [alias for score, _, alias in ranked if score > 0][:limit]
    return matched or base_aliases[: min(limit, 8)]


def _keyword_hits(topic_blob: str, aliases: Sequence[str], *, limit: int = 20) -> List[str]:
    hits: List[str] = []
    for alias in aliases:
        alias_norm = _norm(alias)
        if alias_norm and alias_norm in topic_blob and alias not in hits:
            hits.append(alias)
        if len(hits) >= limit:
            break
    if hits:
        return hits
    return list(aliases[: min(limit, 8)])


def _top_competing_families(topic_blob: str, canonical: str, *, limit: int = 4) -> List[str]:
    ranked = rank_domain_candidates(topic_blob, limit=limit + 1)
    return [str(item.get("family") or "") for item in ranked if str(item.get("family") or "") and str(item.get("family") or "") != canonical][:limit]


def _top_family_candidates(topic_blob: str, *, limit: int = 5) -> List[Dict[str, Any]]:
    ranked = rank_domain_candidates(topic_blob, limit=limit)
    out: List[Dict[str, Any]] = []
    for item in ranked:
        family = str(item.get("family") or "")
        if not family:
            continue
        scientific_domain = _humanize(
            str((resolve_domain_execution_profile(family.replace("_", " "), None) or {}).get("scientific_domain") or family)
        )
        out.append(
            {
                "family": family,
                "scientific_domain": scientific_domain,
                "matched_aliases": list(item.get("matched_aliases") or [])[:4],
                "score": item.get("score"),
            }
        )
    return out


def _routing_confidence(candidates: Sequence[Dict[str, Any]], resolved_family: str, exact_hits: Sequence[str]) -> float:
    ambiguous, _ = _routing_ambiguity(candidates)
    if not candidates:
        return 0.0
    top_score = float(candidates[0].get("score") or 0.0)
    runner_up = float(candidates[1].get("score") or 0.0) if len(candidates) > 1 else 0.0
    margin = max(0.0, top_score - runner_up)
    resolved_bonus = 0.15 if candidates[0].get("family") == resolved_family else 0.0
    hit_bonus = min(0.35, len(list(exact_hits or [])) * 0.08)
    ambiguity_penalty = 0.18 if ambiguous else 0.0
    return round(max(0.0, min(1.0, 0.2 + resolved_bonus + hit_bonus + min(0.3, margin / 10.0) + min(0.2, top_score / 12.0) - ambiguity_penalty)), 3)


def _routing_ambiguity(candidates: Sequence[Dict[str, Any]]) -> Tuple[bool, str]:
    if len(candidates) < 2:
        return False, ""
    top = candidates[0] or {}
    second = candidates[1] or {}
    top_score = float(top.get("score") or 0.0)
    second_score = float(second.get("score") or 0.0)
    if top_score <= 0.0 or second_score <= 0.0:
        return False, ""
    top_aliases = {_norm(str(alias)) for alias in list(top.get("matched_aliases") or []) if str(alias).strip()}
    second_aliases = {_norm(str(alias)) for alias in list(second.get("matched_aliases") or []) if str(alias).strip()}
    if top_aliases & second_aliases:
        shared = sorted(top_aliases & second_aliases)[0]
        return True, f"Top routing candidates share the hybrid phrase '{shared}'."
    if second_score / max(top_score, 1.0) >= 0.78:
        return True, "Top routing candidates have closely competing evidence scores."
    return False, ""


def _routing_rationale(
    resolved_family: str,
    scientific_domain: str,
    keyword_hits: Sequence[str],
    candidates: Sequence[Dict[str, Any]],
) -> str:
    top_hits = ", ".join(list(keyword_hits or [])[:4]) or "the strongest ontology-aligned terms"
    runner_up = str((candidates[1] or {}).get("family") or "") if len(candidates) > 1 else ""
    if runner_up:
        return (
            f"The text resolves to {resolved_family} ({scientific_domain}) because it matches high-value aliases such as "
            f"{top_hits}, and it outranks competing families like {runner_up} on direct topic overlap."
        )
    return (
        f"The text resolves to {resolved_family} ({scientific_domain}) because it matches high-value aliases such as "
        f"{top_hits} with no stronger competing family signal."
    )


def _application_domain(topic: str) -> str:
    return re.sub(r"\s+", " ", str(topic or "").strip())[:160] or "Mission-Aligned Research Application"


def _domain_hierarchy(
    *,
    family: str,
    topic: str,
    profile: Dict[str, Any],
    defaults: Dict[str, Any],
    best_alias: str,
) -> Dict[str, str]:
    scientific_domain_raw = str(profile.get("scientific_domain") or family)
    if "unresolved" in scientific_domain_raw.lower():
        scientific_domain_raw = family
    scientific_domain = _humanize(scientific_domain_raw)
    compatibility = _humanize(str(defaults.get("scientific_compatibility_family") or ""))
    methodology = _humanize(str(profile.get("methodology_family") or ""))
    operational = _humanize(str(profile.get("operational_environment") or ""))
    best_alias_label = _humanize(best_alias)

    primary_domain = scientific_domain or _humanize(family)
    secondary_domain = compatibility or methodology or primary_domain
    subdomain = best_alias_label or methodology or secondary_domain or primary_domain
    if subdomain == secondary_domain and operational:
        subdomain = operational
    if secondary_domain == primary_domain and methodology:
        secondary_domain = methodology

    return {
        "primary_domain": primary_domain,
        "secondary_domain": secondary_domain,
        "subdomain": subdomain or primary_domain,
        "application_domain": _application_domain(topic),
    }


def _modality_labels(
    profile: Dict[str, Any],
    keyword_hits: Sequence[str],
    aliases: Sequence[str],
) -> List[str]:
    labels: List[str] = []
    for item in [
        str(profile.get("modality_family") or ""),
        str(profile.get("operational_environment") or ""),
        *list(keyword_hits[:4]),
        *list(aliases[:4]),
    ]:
        label = _humanize(item)
        if label and label not in labels:
            labels.append(label)
    return labels[:8]


def _query_variants(
    topic: str,
    keyword_hits: Sequence[str],
    aliases: Sequence[str],
    profile: Dict[str, Any],
    defaults: Dict[str, Any],
) -> List[str]:
    query_parts = [
        topic,
        " ".join(keyword_hits[:6]),
        " ".join(aliases[:6]),
        " ".join(
            [
                str(profile.get("scientific_domain") or ""),
                str(profile.get("methodology_family") or ""),
                str(profile.get("deployment_family") or ""),
                str(profile.get("evaluation_family") or ""),
                str(defaults.get("scientific_compatibility_family") or ""),
            ]
        ),
    ]
    queries: List[str] = []
    for part in query_parts:
        cleaned = re.sub(r"\s+", " ", str(part or "")).strip()
        if cleaned and cleaned not in queries:
            queries.append(cleaned[:220])
    return queries[:6]


def _routing_lock_dimensions(
    topic: str,
    *,
    profile: Dict[str, Any],
    defaults: Dict[str, Any],
    keyword_hits: Sequence[str],
) -> Dict[str, Any]:
    low = _norm(topic)
    modality_terms = [str(profile.get("modality_family") or ""), str(profile.get("scientific_domain") or "")]
    deployment_terms = [str(profile.get("deployment_family") or ""), *list(defaults.get("deployment_constraints") or [])[:4]]
    infra_terms = [*list(defaults.get("systems_engineering_assumptions") or [])[:4], *list(defaults.get("compute_constraints") or [])[:3]]
    benchmark_terms = [str(profile.get("evaluation_family") or ""), str(profile.get("benchmark_family") or "")]
    workflow_terms = [str(profile.get("operational_environment") or ""), *list(defaults.get("communication_assumptions") or [])[:3]]
    hardware_terms = [*list(defaults.get("compute_constraints") or [])[:4], "edge", "gpu", "latency", "memory"]
    regulatory_terms = list(defaults.get("regulatory_constraints") or [])[:4]

    def _hits(terms: Sequence[str]) -> List[str]:
        out: List[str] = []
        for item in terms:
            term = _norm(str(item or "")).replace("_", " ")
            if not term:
                continue
            if term in low and term not in out:
                out.append(term)
        return out[:6]

    return {
        "domain_keywords": list(keyword_hits[:8]),
        "modality_keywords": _hits(modality_terms),
        "deployment_ecosystem": _hits(deployment_terms),
        "infrastructure_ecosystem": _hits(infra_terms),
        "benchmark_ecosystem": _hits(benchmark_terms),
        "operational_workflow": _hits(workflow_terms),
        "hardware_environment": _hits(hardware_terms),
        "regulatory_environment": _hits(regulatory_terms),
    }


def resolve_domain_intelligence(
    topic: str,
    *,
    ontology_lock: Optional[Dict[str, Any]] = None,
    seed_family: str = "",
) -> Dict[str, Any]:
    from orion_quantum_domain_nlp import enrich_domain_intelligence, resolve_quantum_domain

    topic_blob = _norm(topic)
    quantum = resolve_quantum_domain(topic, ontology_lock=ontology_lock, seed_family=seed_family)
    canonical = str(quantum.get("canonical_family") or resolve_domain_family(topic, ontology_lock))
    if canonical == UNRESOLVED_DOMAIN and seed_family in DOMAIN_ALIAS_GROUPS:
        canonical = str(seed_family)

    profile = resolve_domain_execution_profile(topic, ontology_lock)
    if not profile.get("resolved") and canonical != UNRESOLVED_DOMAIN:
        profile = resolve_domain_execution_profile(canonical.replace("_", " "), ontology_lock)
    defaults = domain_lock_defaults(canonical)
    aliases = _candidate_aliases(canonical, topic_blob)
    display_aliases = _display_aliases(canonical, topic_blob)
    best_alias = display_aliases[0] if display_aliases else (aliases[0] if aliases else "")
    keyword_hits = _keyword_hits(topic_blob, display_aliases or aliases)
    competing = _top_competing_families(topic_blob, canonical)
    candidates = _top_family_candidates(topic_blob)
    if canonical and candidates:
        candidates = sorted(
            candidates,
            key=lambda row: (0 if str(row.get("family") or "") == canonical else 1, -float(row.get("score") or 0.0)),
        )
    ambiguity_flag, ambiguity_reason = _routing_ambiguity(candidates)
    hierarchy = _domain_hierarchy(
        family=canonical,
        topic=topic,
        profile=profile,
        defaults=defaults,
        best_alias=best_alias,
    )

    scientific_domain_raw = str(profile.get("scientific_domain") or canonical)
    if "unresolved" in scientific_domain_raw.lower():
        scientific_domain_raw = canonical
    scientific_domain = _humanize(scientific_domain_raw)
    scientific_stack = [
        hierarchy["primary_domain"],
        hierarchy["secondary_domain"],
        hierarchy["subdomain"],
        hierarchy["application_domain"],
    ]
    scientific_stack = [item for i, item in enumerate(scientific_stack) if item and item not in scientific_stack[:i]]
    lock_dimensions = _routing_lock_dimensions(
        topic,
        profile=profile,
        defaults=defaults,
        keyword_hits=keyword_hits,
    )

    blocked_terms: List[str] = []
    for family in competing:
        visible_aliases = list(_BASE_DOMAIN_ALIAS_GROUPS.get(family) or ()) or list(DOMAIN_ALIAS_GROUPS.get(family) or [])
        for alias in visible_aliases[:2]:
            label = str(alias).strip()
            if label and label not in blocked_terms:
                blocked_terms.append(label)

    payload = {
        "canonical_family": canonical,
        "scientific_domain": scientific_domain or _humanize(canonical),
        "immutability_profile": quantum.get("immutability_profile"),
        "specialized_agent": quantum.get("specialized_agent"),
        "quantum_domain": quantum,
        "primary_domain": hierarchy["primary_domain"],
        "secondary_domain": hierarchy["secondary_domain"],
        "subdomain": hierarchy["subdomain"],
        "application_domain": hierarchy["application_domain"],
        "scientific_stack": scientific_stack,
        "subdomain_profile": best_alias or canonical or UNRESOLVED_DOMAIN,
        "cluster_prefix": hierarchy["subdomain"] or scientific_domain or _humanize(canonical),
        "exact_match_score": len(keyword_hits),
        "exact_keyword_hits": keyword_hits[:20],
        "modality_labels": _modality_labels(profile, keyword_hits, display_aliases or aliases),
        "allowed_aliases": aliases[:18],
        "blocked_families": competing,
        "blocked_terms": blocked_terms[:10],
        "query_variants": _query_variants(topic, keyword_hits, aliases, profile, defaults),
        "query_focus_terms": keyword_hits[:8],
        "domain_defaults": defaults,
        "top_family_candidates": candidates,
        "routing_confidence": _routing_confidence(candidates, canonical, keyword_hits),
        "routing_rationale": _routing_rationale(canonical, scientific_domain or _humanize(canonical), keyword_hits, candidates),
        "routing_lock_chain": [
            "keyword_expansion",
            "domain_lock",
            "modality_lock",
            "benchmark_lock",
            "deployment_lock",
            "literature_lock",
            "methodology_lock",
        ],
        "routing_lock_dimensions": lock_dimensions,
        "ambiguity_flag": ambiguity_flag,
        "ambiguity_reason": ambiguity_reason,
        "resolved": canonical != UNRESOLVED_DOMAIN,
    }
    return enrich_domain_intelligence(payload, topic, ontology_lock=ontology_lock)


def domain_classification_card(
    topic: str,
    *,
    ontology_lock: Optional[Dict[str, Any]] = None,
    seed_family: str = "",
) -> Dict[str, Any]:
    intelligence = resolve_domain_intelligence(topic, ontology_lock=ontology_lock, seed_family=seed_family)
    return {
        "topic": topic,
        "canonical_family": intelligence.get("canonical_family"),
        "scientific_domain": intelligence.get("scientific_domain"),
        "primary_domain": intelligence.get("primary_domain"),
        "secondary_domain": intelligence.get("secondary_domain"),
        "subdomain": intelligence.get("subdomain"),
        "application_domain": intelligence.get("application_domain"),
        "subdomain_profile": intelligence.get("subdomain_profile"),
        "modality_labels": intelligence.get("modality_labels"),
        "exact_keyword_hits": intelligence.get("exact_keyword_hits"),
        "blocked_families": intelligence.get("blocked_families"),
        "resolved": intelligence.get("resolved"),
    }
