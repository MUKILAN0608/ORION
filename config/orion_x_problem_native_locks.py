"""
ORION X — Problem-native lock bundle.
Builds typed immutable locks for problem statement, gap, deployment, infrastructure,
failure memory, and methodology signature so downstream stages can validate against
the exact mission context instead of generic templates.
"""

from __future__ import annotations

import hashlib
import re
from typing import Any, Dict, List, Optional


def _compact_text(text: str, max_chars: int = 600) -> str:
    value = re.sub(r"\s+", " ", str(text or "")).strip()
    if len(value) <= max_chars:
        return value
    return value[: max_chars - 3] + "..."


def _tokenize(text: str, limit: int = 12) -> List[str]:
    tokens = re.findall(r"[a-z0-9][a-z0-9_-]{2,}", str(text or "").lower())
    seen: List[str] = []
    for token in tokens:
        if token not in seen:
            seen.append(token)
        if len(seen) >= limit:
            break
    return seen


def _first_meaningful_sentence(text: str, max_chars: int = 320) -> str:
    blob = re.sub(r"\s+", " ", str(text or "")).strip()
    if not blob:
        return ""
    parts = re.split(r"(?<=[.!?])\s+", blob)
    for part in parts:
        clean = part.strip(" -")
        if len(clean) >= 24:
            return _compact_text(clean, max_chars)
    return _compact_text(blob, max_chars)


def _extract_failure_matches(failure_memory: Optional[Dict[str, Any]]) -> List[Dict[str, Any]]:
    matches = []
    for row in list((failure_memory or {}).get("matches") or []):
        if isinstance(row, dict):
            matches.append(dict(row))
    return matches


def _flatten_blocked_terms(failure_memory: Optional[Dict[str, Any]]) -> List[str]:
    blocked: List[str] = []
    for term in list((failure_memory or {}).get("blocked_terms") or []):
        s = str(term or "").strip()
        if s and s not in blocked:
            blocked.append(s)
    for row in _extract_failure_matches(failure_memory):
        meta = row.get("metadata") or {}
        raw_terms = meta.get("blocked_terms") or meta.get("forbidden_terms") or []
        if isinstance(raw_terms, str):
            raw_terms = [t.strip() for t in raw_terms.split("|") if t.strip()]
        for term in raw_terms:
            s = str(term or "").strip()
            if s and s not in blocked:
                blocked.append(s)
    return blocked[:24]


def _repeated_methodology_signatures(
    failure_memory: Optional[Dict[str, Any]],
    methodology_signature: str,
    domain_family: str,
) -> List[Dict[str, Any]]:
    repeats: List[Dict[str, Any]] = []
    for row in _extract_failure_matches(failure_memory):
        meta = row.get("metadata") or {}
        other_sig = str(meta.get("methodology_signature") or "").strip()
        other_domain = str(meta.get("registry_key") or meta.get("scientific_domain") or "").strip()
        if not other_sig or other_sig != methodology_signature:
            continue
        if not other_domain or other_domain == domain_family:
            continue
        repeats.append(
            {
                "registry_key": other_domain,
                "topic": str(meta.get("topic") or "")[:240],
                "score": row.get("score"),
            }
        )
    return repeats[:8]


def build_problem_statement_lock(
    topic: str,
    *,
    constraints: str = "",
    goals: str = "",
) -> Dict[str, Any]:
    topic_text = _compact_text(topic, 360)
    constraint_text = _first_meaningful_sentence(constraints, 220)
    goal_text = _first_meaningful_sentence(goals, 220)
    statement = f"{topic_text}."
    if goal_text:
        statement += f" Primary scientific objective: {goal_text.rstrip('.')}."
    if constraint_text:
        statement += f" Operational constraints: {constraint_text.rstrip('.')}."
    return {
        "statement": statement.strip(),
        "topic_anchor": topic_text,
        "goal_anchor": goal_text,
        "constraint_anchor": constraint_text,
        "problem_tokens": _tokenize(f"{topic_text} {goal_text} {constraint_text}", 16),
        "source": "topic_goals_constraints",
        "resolved": bool(topic_text),
    }


def build_scientific_gap_lock(topic: str, gap_dossier: str = "") -> Dict[str, Any]:
    gap_text = str(gap_dossier or "").strip()
    blocked = gap_text.startswith("[GAP SYNTHESIS BLOCKED")
    if gap_text and not blocked:
        summary = _first_meaningful_sentence(gap_text, 420)
        source = "gap_dossier"
    else:
        summary = (
            f"Gap extraction pending for topic: {_compact_text(topic, 220)}. "
            "Downstream methodology must remain aligned to mission ontology and problem constraints."
        )
        source = "topic_fallback"
    return {
        "summary": summary,
        "gap_tokens": _tokenize(summary, 16),
        "source": source,
        "resolved": bool(summary) and not blocked,
        "blocked": blocked,
    }


def build_methodology_signature_lock(
    *,
    topic: str,
    domain_profile: Dict[str, Any],
    benchmark_family: str,
    deployment_family: str,
    problem_statement_lock: Dict[str, Any],
    scientific_gap_lock: Dict[str, Any],
) -> Dict[str, Any]:
    components = {
        "topic_anchor": _compact_text(topic, 220),
        "scientific_domain": str(domain_profile.get("scientific_domain") or "unresolved_domain"),
        "methodology_family": str(domain_profile.get("methodology_family") or "unresolved_domain"),
        "deployment_family": deployment_family,
        "benchmark_family": benchmark_family,
        "operational_environment": str(domain_profile.get("operational_environment") or "unresolved_domain"),
        "modality_family": str(domain_profile.get("modality_family") or "unresolved_domain"),
        "optimization_family": str(domain_profile.get("optimization_family") or "unresolved_domain"),
        "problem_tokens": list(problem_statement_lock.get("problem_tokens") or []),
        "gap_tokens": list(scientific_gap_lock.get("gap_tokens") or []),
        "robustness_constraints": list(domain_profile.get("robustness_constraints") or [])[:8],
    }
    signature_blob = " | ".join(
        [
            components["scientific_domain"],
            components["methodology_family"],
            components["deployment_family"],
            components["benchmark_family"],
            components["operational_environment"],
            ",".join(components["problem_tokens"][:8]),
            ",".join(components["gap_tokens"][:8]),
            ",".join(components["robustness_constraints"][:6]),
        ]
    )
    signature = hashlib.sha1(signature_blob.encode("utf-8")).hexdigest()[:20]
    return {
        "methodology_signature": signature,
        "signature_components": components,
        "signature_preview": signature_blob[:600],
        "resolved": "unresolved_domain" not in signature_blob,
    }


def build_problem_native_lock_bundle(
    topic: str,
    *,
    ontology_lock: Optional[Dict[str, Any]] = None,
    mission_ontology: Optional[Dict[str, Any]] = None,
    constraints: str = "",
    goals: str = "",
    gap_dossier: str = "",
    failure_memory: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    lock = ontology_lock or {}
    graph = (lock.get("immutable_ontology_graph") or {}) if isinstance(lock, dict) else {}
    mission = mission_ontology or lock.get("mission_ontology") or {}
    try:
        from config.orion_x_domain_intelligence import resolve_domain_intelligence

        domain_intelligence = resolve_domain_intelligence(
            topic,
            ontology_lock=lock,
            seed_family=str(lock.get("registry_key") or ""),
        )
    except Exception:
        domain_intelligence = {
            "canonical_family": str(lock.get("registry_key") or "unresolved_domain"),
            "scientific_domain": str(lock.get("registry_key") or "unresolved_domain").replace("_", " ").title(),
            "modality_labels": [],
            "exact_keyword_hits": [],
            "blocked_families": [],
            "query_variants": [topic[:220]],
            "resolved": False,
        }
    try:
        from config.orion_x_scientific_execution_core import resolve_domain_execution_profile

        profile = resolve_domain_execution_profile(topic, lock)
    except Exception:
        profile = {
            "scientific_domain": str((mission or {}).get("mission_native_ontology") or "unresolved_domain"),
            "methodology_family": "unresolved_domain",
            "deployment_family": "unresolved_domain",
            "modality_family": "unresolved_domain",
            "operational_environment": "unresolved_domain",
            "infrastructure_assumptions": [],
            "robustness_constraints": [],
            "hardware_assumptions": [],
            "compute_constraints": [],
            "evaluation_family": "unresolved_domain",
            "resolved": False,
        }

    problem_statement_lock = build_problem_statement_lock(topic, constraints=constraints, goals=goals)
    scientific_gap_lock = build_scientific_gap_lock(topic, gap_dossier)
    benchmark_family = str(
        ((graph.get("benchmark_lineage") or {}).get("family"))
        or profile.get("evaluation_family")
        or "unresolved_domain"
    )
    deployment_family = str(
        ((graph.get("deployment_lineage") or {}).get("environment"))
        or profile.get("deployment_family")
        or "unresolved_domain"
    )
    methodology_signature_lock = build_methodology_signature_lock(
        topic=topic,
        domain_profile=profile,
        benchmark_family=benchmark_family,
        deployment_family=deployment_family,
        problem_statement_lock=problem_statement_lock,
        scientific_gap_lock=scientific_gap_lock,
    )
    repeats = _repeated_methodology_signatures(
        failure_memory,
        methodology_signature_lock.get("methodology_signature", ""),
        str(lock.get("registry_key") or profile.get("scientific_domain") or ""),
    )
    failure_memory_lock = {
        "match_count": int((failure_memory or {}).get("match_count") or len(_extract_failure_matches(failure_memory))),
        "matched_signatures": list((failure_memory or {}).get("signature_codes") or [])[:16],
        "blocked_terms": _flatten_blocked_terms(failure_memory),
        "repeated_methodology_signatures": repeats,
        "registry_namespace": str((failure_memory or {}).get("namespace") or "global-contamination-registry"),
        "resolved": True,
    }
    return {
        "problem_statement_lock": problem_statement_lock,
        "scientific_gap_lock": scientific_gap_lock,
        "domain_intelligence_lock": {
            "canonical_family": str(domain_intelligence.get("canonical_family") or profile.get("scientific_domain") or "unresolved_domain"),
            "scientific_domain": str(domain_intelligence.get("scientific_domain") or ""),
            "subdomain_profile": str(domain_intelligence.get("subdomain_profile") or ""),
            "modality_labels": list(domain_intelligence.get("modality_labels") or [])[:8],
            "exact_keyword_hits": list(domain_intelligence.get("exact_keyword_hits") or [])[:12],
            "blocked_families": list(domain_intelligence.get("blocked_families") or [])[:8],
            "query_variants": list(domain_intelligence.get("query_variants") or [])[:6],
            "resolved": bool(domain_intelligence.get("resolved")),
        },
        "operational_environment_lock": {
            "environment": str(profile.get("operational_environment") or graph.get("operational_environment") or "unresolved_domain"),
            "modality_family": str(profile.get("modality_family") or graph.get("modality_family") or "unresolved_domain"),
            "robustness_constraints": list(profile.get("robustness_constraints") or graph.get("robustness_constraints") or [])[:10],
            "resolved": str(profile.get("operational_environment") or graph.get("operational_environment") or "") not in {"", "unresolved_domain"},
        },
        "infrastructure_assumptions_lock": {
            "assumptions": list(profile.get("infrastructure_assumptions") or graph.get("infrastructure_assumptions") or [])[:12],
            "hardware_assumptions": list(profile.get("hardware_assumptions") or graph.get("hardware_assumptions") or [])[:12],
            "compute_constraints": list(profile.get("compute_constraints") or graph.get("compute_constraints") or [])[:12],
            "resolved": bool(profile.get("infrastructure_assumptions") or graph.get("infrastructure_assumptions")),
        },
        "benchmark_family_lock": {
            "family": benchmark_family,
            "allowed_metrics": list((graph.get("benchmark_lineage") or {}).get("allowed_metrics") or lock.get("allowed_metrics") or [])[:12],
            "forbidden_cross_domain": list((graph.get("benchmark_lineage") or {}).get("forbidden_cross_domain") or lock.get("forbidden_cross_domain") or [])[:12],
            "resolved": benchmark_family not in {"", "unresolved_domain"},
        },
        "deployment_family_lock": {
            "family": deployment_family,
            "constraints": list((graph.get("deployment_lineage") or {}).get("constraints") or profile.get("deployment_constraints") or [])[:12],
            "latency_sensitive": bool((graph.get("deployment_lineage") or {}).get("latency_sensitive")),
            "resolved": deployment_family not in {"", "unresolved_domain"},
        },
        "failure_memory_lock": failure_memory_lock,
        "methodology_signature_lock": methodology_signature_lock,
        "stress_family_lock": {
            "profile": str(profile.get("scientific_domain") or lock.get("registry_key") or ""),
            "stress_modes": list(profile.get("robustness_constraints") or [])[:8],
            "resolved": bool(profile.get("robustness_constraints")),
            "sealed": True,
        },
        "human_workflow_lock": {
            "profile": str(profile.get("scientific_domain") or lock.get("registry_key") or ""),
            "operator_roles": list(profile.get("infrastructure_assumptions") or [])[:6],
            "resolved": bool(profile.get("operational_environment")),
            "sealed": True,
        },
    }


def validate_problem_native_lock_bundle(lock_bundle: Optional[Dict[str, Any]]) -> List[str]:
    bundle = lock_bundle or {}
    violations: List[str] = []
    problem = bundle.get("problem_statement_lock") or {}
    gap = bundle.get("scientific_gap_lock") or {}
    op_env = bundle.get("operational_environment_lock") or {}
    infra = bundle.get("infrastructure_assumptions_lock") or {}
    bench = bundle.get("benchmark_family_lock") or {}
    deploy = bundle.get("deployment_family_lock") or {}
    sig = bundle.get("methodology_signature_lock") or {}
    failure = bundle.get("failure_memory_lock") or {}
    if not str(problem.get("statement") or "").strip():
        violations.append("problem_native_lock:missing_problem_statement")
    if not str(gap.get("summary") or "").strip():
        violations.append("problem_native_lock:missing_scientific_gap")
    if str(op_env.get("environment") or "").strip() in {"", "unresolved_domain"}:
        violations.append("problem_native_lock:missing_operational_environment")
    if not list(infra.get("assumptions") or []):
        violations.append("problem_native_lock:missing_infrastructure_assumptions")
    if str(bench.get("family") or "").strip() in {"", "unresolved_domain"}:
        violations.append("problem_native_lock:missing_benchmark_family")
    if str(deploy.get("family") or "").strip() in {"", "unresolved_domain"}:
        violations.append("problem_native_lock:missing_deployment_family")
    if not str(sig.get("methodology_signature") or "").strip():
        violations.append("problem_native_lock:missing_methodology_signature")
    if list(failure.get("repeated_methodology_signatures") or []):
        violations.append("problem_native_lock:repeated_methodology_signature_detected")
    return violations
