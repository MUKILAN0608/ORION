"""
ORION X — absolute domain immutability core.

Operational ecosystem identity overrides AI-architecture similarity.
Seals cluster/benchmark/stress/human locks; audits literature and narratives.
"""

from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional, Sequence, Tuple

# Routing must NOT prioritize bare AI-architecture overlap.
_FORBIDDEN_AI_ROUTING_MARKERS: Tuple[str, ...] = (
    "reinforcement learning",
    "federated learning",
    "transformer",
    "multimodal fusion",
    "multimodal pipeline",
    "graph neural",
    "attention mechanism",
    "deep learning framework",
    "latent vector",
    "embedding cluster",
    "retrieval augmented",
    "large language model",
    "distributed training",
    "edge inference stack",
    "telemetry pipeline",
    "telemetry coordination",
    "packet synchronization",
    "middleware orchestration",
    "distributed orchestration",
    "orchestration stack",
    "model serving",
    "inference serving",
    "kubernetes",
    "smart city platform",
    "ai-based system",
    "ai based system",
)

# Axes that reflect real operational ecosystems (NOT bare infrastructure similarity).
_OPERATIONAL_ECOSYSTEM_AXES: Tuple[str, ...] = (
    "operational",
    "workflow",
    "failure_propagation",
    "human_coordination",
    "environmental",
    "deployment",
    "stress_condition",
    "scientific_ecosystem",
    "benchmark",
)

_FORBIDDEN_GENERIC_CLUSTERS: Tuple[str, ...] = (
    "operational intelligence",
    "forecasting intelligence",
    "coordination systems",
    "optimization intelligence",
    "analytics framework",
    "mission systems",
    "scheduling framework",
    "intelligence systems",
    "framework intelligence",
    "domain ecosystem",
    "methodology group",
    "diagnostic learning systems",
    "scientific modeling systems",
    "operational modeling",
    "smart systems",
    "optimization framework",
    "coordination operations",
    "forecasting intelligence",
    "management systems",
)

_NUMBERED_VARIANT = re.compile(r"\b\d+\s*$|\bvariant\s*\d+\b|\bintelligence\s+\d+\b", re.I)
_SYNTHETIC_INTELLIGENCE_CLUSTER = re.compile(
    r"\b(forecasting|optimization|coordination|analytics|operational|mission|scheduling|framework)\s+"
    r"(intelligence|systems)\b|\bintelligence\s+systems\b",
    re.I,
)

_FORBIDDEN_ORCHESTRATION_PROSE: Tuple[str, ...] = (
    "adaptive synchronization",
    "runtime coordination",
    "operational dependencies",
    "deployment intelligence",
    "orchestration dynamics",
    "generalized scalability",
    "generic optimization framework",
    "collect-preprocess-train",
    "collect preprocess train",
    "ai orchestration",
    "middleware orchestration",
    "optimization intelligence",
    "coordination intelligence",
    "forecasting intelligence",
    "coordination framework",
    "generalized orchestration",
    "distributed middleware",
)

_GENERIC_BENCHMARK_PHRASES: Tuple[str, ...] = (
    "single-modality baseline",
    "multimodal baseline",
    "published fusion baseline",
    "generic baseline",
    "domain benchmark",
    "operational benchmark",
    "multimodal benchmark",
)

_NARRATIVE_IMMUTABILITY_KEYS: Tuple[str, ...] = (
    "plan",
    "deployment_realism_narrative",
    "dataset_benchmark_narrative",
    "literature_review_narrative",
    "stress_testing_narrative",
    "reproducibility_narrative",
    "operational_risk_narrative",
    "novelty",
    "novelty_validation",
    "gap_dossier",
    "executive_summary",
    "final_report",
    "research_proposal_markdown",
)


def domain_immutability_enabled() -> bool:
    return os.getenv("ORION_DOMAIN_IMMUTABILITY", "true").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def literature_ecosystem_firewall_enabled() -> bool:
    if not domain_immutability_enabled():
        return False
    return os.getenv("ORION_DOMAIN_LITERATURE_FIREWALL", "true").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", str(text or "").strip().lower())


def is_forbidden_generic_cluster(label: str) -> bool:
    low = _norm(label)
    if not low or len(low) < 12:
        return True
    if _NUMBERED_VARIANT.search(low):
        return True
    if _SYNTHETIC_INTELLIGENCE_CLUSTER.search(low):
        return True
    if any(g in low for g in _FORBIDDEN_GENERIC_CLUSTERS):
        return True
    try:
        from config.orion_x_master_orchestration import is_forbidden_cluster_label

        return is_forbidden_cluster_label(label)
    except ImportError:
        return False


def operational_ecosystem_axis_score(text: str) -> float:
    """Operational-ecosystem density excluding infrastructure/synchronization-only overlap."""
    blob = _norm(text)
    if not blob:
        return 0.0
    try:
        from orion_quantum_domain_nlp import _axis_hits

        axes = _axis_hits(blob)
        weighted = 0.0
        for key in _OPERATIONAL_ECOSYSTEM_AXES:
            weighted += float(axes.get(key, 0)) * 1.15
        return min(1.0, weighted / 12.0)
    except ImportError:
        return 0.0


def ai_architecture_only_score(text: str) -> float:
    """High when text looks like generic ML/infra, low on true operational ecosystem markers."""
    blob = _norm(text)
    if not blob:
        return 0.0
    ai_hits = sum(1 for m in _FORBIDDEN_AI_ROUTING_MARKERS if m in blob)
    op_score = operational_ecosystem_axis_score(blob)
    if ai_hits == 0:
        return 0.0
    if op_score >= 0.42 and ai_hits <= 2:
        return max(0.0, (ai_hits - op_score * 4.0) / 10.0)
    if op_score >= 0.55:
        return max(0.0, (ai_hits - op_score * 6.0) / 12.0)
    return min(1.0, ai_hits / max(1, ai_hits + int(op_score * 8)))


def build_stress_family_lock(
    *,
    profile: str,
    stress_native: Sequence[str],
    topic: str,
) -> Dict[str, Any]:
    native = [str(s).strip() for s in stress_native if str(s).strip()]
    if not native:
        try:
            from orion_domain_specialized_agents import agent_for_profile

            native = list(agent_for_profile(profile).get("stress") or [])[:8]
        except ImportError:
            native = []
    return {
        "profile": profile,
        "stress_modes": native[:10],
        "topic_anchor": _norm(topic)[:200],
        "forbidden_cross_domain": True,
        "resolved": bool(native),
        "sealed": True,
    }


def build_human_workflow_lock(
    *,
    profile: str,
    topic: str,
    ontology_lock: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    roles: List[str] = []
    try:
        from orion_domain_specialized_agents import agent_for_profile

        spec = agent_for_profile(profile)
        roles = list(spec.get("human_roles") or spec.get("operators") or [])[:8]
        if not roles:
            roles = list(spec.get("positive") or [])[:4]
    except ImportError:
        pass
    graph = (ontology_lock or {}).get("immutable_ontology_graph") or {}
    deploy = graph.get("deployment_family_lock") or {}
    constraints = list(deploy.get("constraints") or [])[:6]
    return {
        "profile": profile,
        "operator_roles": roles[:8],
        "deployment_constraints": constraints,
        "topic_anchor": _norm(topic)[:200],
        "forbidden_cross_domain": True,
        "resolved": bool(roles or constraints),
        "sealed": True,
    }


def build_cluster_immutability_lock(
    *,
    topic: str,
    methodology_bundle: Optional[Dict[str, Any]] = None,
    literature_clusters: Optional[Sequence[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    bundle = methodology_bundle or {}
    clusters = list(literature_clusters or bundle.get("clusters") or [])
    labels: List[str] = []
    manifest: List[Dict[str, Any]] = []
    for row in clusters:
        if not isinstance(row, dict):
            continue
        label = str(row.get("label") or "").strip()
        if not label or is_forbidden_generic_cluster(label):
            continue
        if label.lower() in {x.lower() for x in labels}:
            continue
        labels.append(label[:110])
        manifest.append(
            {
                "label": label[:110],
                "count": int(row.get("count") or 0),
                "cluster_id": row.get("cluster_id", row.get("methodology_cluster_id")),
                "papers": list(row.get("papers") or [])[:24],
            }
        )
    return {
        "topic_anchor": _norm(topic)[:200],
        "cluster_labels": labels[: int(os.getenv("ORION_LITERATURE_MAX_CLUSTERS", "6"))],
        "clusters": manifest,
        "sealed": bool(labels),
        "immutable": True,
        "source": str(bundle.get("backend") or "methodology_bundle"),
    }


def seal_cluster_immutability_lock(
    ontology_lock: Optional[Dict[str, Any]],
    methodology_bundle: Optional[Dict[str, Any]],
    topic: str,
    *,
    literature_clusters: Optional[Sequence[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    lock = dict(ontology_lock or {})
    cluster_lock = build_cluster_immutability_lock(
        topic=topic,
        methodology_bundle=methodology_bundle,
        literature_clusters=literature_clusters,
    )
    lock["cluster_immutability_lock"] = cluster_lock
    graph = dict(lock.get("immutable_ontology_graph") or {})
    graph["cluster_immutability_lock"] = cluster_lock
    lock["immutable_ontology_graph"] = graph
    if cluster_lock.get("cluster_labels"):
        lock["frozen_cluster_labels"] = list(cluster_lock["cluster_labels"])
    return lock


def frozen_cluster_labels_from_payload(payload: Dict[str, Any]) -> List[str]:
    for key in ("cluster_immutability_lock",):
        block = payload.get(key) or (payload.get("ontology_lock") or {}).get(key)
        if isinstance(block, dict) and block.get("sealed"):
            labels = list(block.get("cluster_labels") or [])
            if labels:
                return [str(x) for x in labels if str(x).strip()]
    ol = payload.get("ontology_lock") if isinstance(payload.get("ontology_lock"), dict) else {}
    frozen = list(ol.get("frozen_cluster_labels") or [])
    return [str(x) for x in frozen if str(x).strip()]


def score_literature_ecosystem_alignment(
    ref: Dict[str, Any],
    topic: str,
    *,
    profile: str = "",
    ontology_lock: Optional[Dict[str, Any]] = None,
    blocked_terms: Optional[Sequence[str]] = None,
) -> Tuple[float, List[str]]:
    """Score whether paper belongs to same real-world system (not just same ML)."""
    title = str(ref.get("title") or "")
    summary = str(ref.get("abstract") or ref.get("summary") or ref.get("snippet") or "")
    text = _norm(f"{title} {summary}")
    violations: List[str] = []

    mission_score = 0.45
    try:
        from integrations.literature.ontology_native_filter import score_ontology_native_entry

        mission_score = float(
            score_ontology_native_entry(ref, topic, ontology_lock=ontology_lock)
        )
    except ImportError:
        topic_tokens = set(re.findall(r"[a-z]{4,}", _norm(topic)))
        text_tokens = set(re.findall(r"[a-z]{4,}", text))
        if topic_tokens:
            mission_score = len(topic_tokens & text_tokens) / max(len(topic_tokens), 1)

    ai_only = ai_architecture_only_score(text)
    if ai_only >= 0.50:
        violations.append("ai_architecture_only_overlap")
        return 0.12, violations
    if ai_only >= 0.42 and mission_score < 0.45:
        violations.append("ai_methodology_dominance")
        mission_score = min(mission_score, 0.25)

    try:
        from orion_domain_physics_engine import score_operational_physics_alignment

        physics = float(
            score_operational_physics_alignment(
                text,
                topic,
                profile=profile,
                ontology_lock=ontology_lock,
            )
        )
        if physics >= 0.40:
            mission_score = min(1.0, mission_score + 0.10)
        elif physics < 0.15 and ai_only >= 0.28:
            violations.append("infrastructure_without_operational_physics")
            mission_score = min(mission_score, 0.22)
    except ImportError:
        pass

    for term in list(blocked_terms or [])[:24]:
        t = _norm(term)
        if len(t) >= 4 and t in text:
            violations.append(f"blocked_term:{term[:40]}")
            mission_score -= 0.35

    if profile:
        try:
            from orion_domain_specialized_agents import foreign_contamination_terms

            fam = str((ontology_lock or {}).get("registry_key") or profile)
            for foreign in foreign_contamination_terms(profile, canonical_family=fam)[:30]:
                ft = _norm(foreign)
                if len(ft) >= 5 and ft in text and mission_score < 0.55:
                    violations.append(f"foreign_ecosystem:{foreign[:40]}")
                    mission_score -= 0.25
        except ImportError:
            pass

    return max(0.0, min(1.0, mission_score)), violations


def audit_literature_ecosystem_firewall(
    refs: Sequence[Dict[str, Any]],
    topic: str,
    *,
    profile: str = "",
    ontology_lock: Optional[Dict[str, Any]] = None,
    blocked_terms: Optional[Sequence[str]] = None,
    min_alignment: Optional[float] = None,
) -> Dict[str, Any]:
    try:
        from config.orion_x_strict_domain_enforcement import literature_ecosystem_min_alignment

        default_align = literature_ecosystem_min_alignment()
    except ImportError:
        default_align = float(os.getenv("ORION_LIT_ECOSYSTEM_MIN_ALIGNMENT", "0.22"))
    min_align = float(min_alignment if min_alignment is not None else default_align)
    contaminated: List[Dict[str, Any]] = []
    for ref in refs:
        if not isinstance(ref, dict):
            continue
        score, violations = score_literature_ecosystem_alignment(
            ref,
            topic,
            profile=profile,
            ontology_lock=ontology_lock,
            blocked_terms=blocked_terms,
        )
        if score < min_align or violations:
            contaminated.append(
                {
                    "title": str(ref.get("title") or "")[:120],
                    "score": round(score, 3),
                    "violations": violations[:6],
                }
            )
    drop_env = os.getenv("ORION_LIT_DROP_ECOSYSTEM_MISMATCH")
    if drop_env is None:
        drop = literature_ecosystem_firewall_enabled()
    else:
        drop = drop_env.strip().lower() in {"1", "true", "yes", "on"}
    return {
        "passed": len(contaminated) == 0,
        "contaminated_count": len(contaminated),
        "contaminated": contaminated[:12],
        "drop_recommended": drop and len(contaminated) > 0,
        "min_alignment": min_align,
    }


def filter_refs_ecosystem_firewall(
    refs: Sequence[Dict[str, Any]],
    topic: str,
    *,
    profile: str = "",
    ontology_lock: Optional[Dict[str, Any]] = None,
    blocked_terms: Optional[Sequence[str]] = None,
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    if not literature_ecosystem_firewall_enabled():
        return list(refs), []
    try:
        from config.orion_x_strict_domain_enforcement import (
            literature_allow_ecosystem_backfill,
            literature_ecosystem_min_alignment,
        )

        min_align = literature_ecosystem_min_alignment()
        allow_backfill = literature_allow_ecosystem_backfill()
    except ImportError:
        min_align = float(os.getenv("ORION_LIT_ECOSYSTEM_MIN_ALIGNMENT", "0.22"))
        allow_backfill = True
    min_keep = int(os.getenv("ORION_LIT_MIN_KEPT_REFS", "18"))
    scored: List[Tuple[float, Dict[str, Any], List[str]]] = []
    for ref in refs:
        if not isinstance(ref, dict):
            continue
        score, violations = score_literature_ecosystem_alignment(
            ref,
            topic,
            profile=profile,
            ontology_lock=ontology_lock,
            blocked_terms=blocked_terms,
        )
        hard = [
            v
            for v in violations
            if v == "ai_architecture_only_overlap" or v.startswith("blocked_term:")
        ]
        scored.append((score, dict(ref), hard))

    kept: List[Dict[str, Any]] = []
    for score, ref, hard in scored:
        if score >= min_align and not hard:
            kept.append(ref)

    kept_ids = {id(r) for r in kept}
    if allow_backfill and len(kept) < min_keep and scored:
        backfill = sorted(
            [(s, r, h) for s, r, h in scored if id(r) not in kept_ids and not h],
            key=lambda row: -row[0],
        )
        for _score, ref, _hard in backfill:
            if len(kept) >= min(min_keep, len(refs)):
                break
            kept.append(ref)
            kept_ids.add(id(ref))

    dropped: List[Dict[str, Any]] = []
    for score, ref, hard in scored:
        if id(ref) not in kept_ids:
            ref["_ecosystem_firewall"] = {"score": score, "violations": hard or ["below_alignment"]}
            dropped.append(ref)

    return kept, dropped


def _heal_cluster_labels(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Regenerate forbidden/synthetic cluster labels from operational semantics."""
    out = dict(payload)
    try:
        from orion_scientific_cognition import dynamic_cluster_names_for_payload

        new_names = dynamic_cluster_names_for_payload(out, limit=6)
    except ImportError:
        return out
    if not new_names:
        return out
    out["cluster_names"] = new_names
    mb = dict(out.get("methodology_bundle") or {})
    clusters = list(mb.get("clusters") or [])
    healed_clusters: List[Dict[str, Any]] = []
    for i, label in enumerate(new_names):
        row = dict(clusters[i]) if i < len(clusters) and isinstance(clusters[i], dict) else {}
        healed_clusters.append(
            {
                **row,
                "label": label,
                "cluster_id": row.get("cluster_id") or row.get("methodology_cluster_id") or f"cluster_{i}",
            }
        )
    mb["clusters"] = healed_clusters
    out["methodology_bundle"] = mb
    topic = str(out.get("topic") or "")
    out["ontology_lock"] = seal_cluster_immutability_lock(
        out.get("ontology_lock") if isinstance(out.get("ontology_lock"), dict) else {},
        mb,
        topic,
        literature_clusters=healed_clusters,
    )
    return out


def _native_terms_present(text: str, native_terms: Sequence[str]) -> bool:
    blob = _norm(text)
    if not blob:
        return False
    for term in native_terms:
        nt = _norm(term)
        if len(nt) >= 4 and nt in blob:
            return True
        for word in nt.split():
            if len(word) >= 5 and word in blob:
                return True
    return False


def _inject_native_anchors(result: Dict[str, Any]) -> Dict[str, Any]:
    """Ensure benchmark/stress/human native vocabulary appears in domain-locked narratives."""
    out = dict(result)
    lock = dict(out.get("domain_immutability_lock") or {})
    benchmark_native = [str(x) for x in list(lock.get("benchmark_native") or []) if str(x).strip()]
    stress_native = [str(x) for x in list(lock.get("stress_native") or []) if str(x).strip()]
    ol = out.get("ontology_lock") if isinstance(out.get("ontology_lock"), dict) else {}
    graph = ol.get("immutable_ontology_graph") or {}
    human_lock = graph.get("human_workflow_lock") or ol.get("human_workflow_lock") or {}
    human_roles = [str(x) for x in list(human_lock.get("operator_roles") or []) if str(x).strip()]

    bench_val = str(out.get("dataset_benchmark_narrative") or "")
    if benchmark_native and bench_val and not _native_terms_present(bench_val, benchmark_native):
        out["dataset_benchmark_narrative"] = (
            bench_val.rstrip() + f" Operational KPIs: {', '.join(benchmark_native[:4])}."
        )

    stress_val = str(out.get("stress_testing_narrative") or "")
    if stress_native and stress_val and not _native_terms_present(stress_val, stress_native):
        out["stress_testing_narrative"] = (
            stress_val.rstrip() + f" Domain stress envelope: {', '.join(stress_native[:4])}."
        )

    deploy_val = str(out.get("deployment_realism_narrative") or "")
    if human_roles and deploy_val and not _native_terms_present(deploy_val, human_roles):
        out["deployment_realism_narrative"] = (
            deploy_val.rstrip() + f" Operator roles: {', '.join(human_roles[:3])}."
        )
    return out


def _force_narrative_immutability(result: Dict[str, Any]) -> Dict[str, Any]:
    """Scrub foreign-domain terms and forbidden orchestration phrases from all narratives."""
    from orion_domain_immutability import (
        _NARRATIVE_KEYS,
        _regenerate_section,
        _scrub_foreign_terms,
        _scrub_foreign_terms_preserve_lines,
        audit_domain_immutability,
        build_immutable_context,
    )

    out = dict(result)
    topic = str(out.get("topic") or "")
    healed = False
    for _ in range(3):
        ctx = build_immutable_context(out)
        profile = str(ctx["profile"])
        foreign = list(ctx["foreign_terms"])
        audit = audit_domain_immutability(out)
        if audit.get("passed"):
            break
        healed = True
        keys = set(audit.get("contaminated_keys") or [])
        if audit.get("foreign_hits"):
            keys.update(_NARRATIVE_KEYS)
        for key in keys:
            rebuilt = _regenerate_section(out, key, profile, topic)
            if rebuilt:
                out[key] = rebuilt
        for key in _NARRATIVE_KEYS:
            val = out.get(key)
            if isinstance(val, str) and val:
                if key == "plan":
                    out[key] = _scrub_foreign_terms_preserve_lines(val, foreign)
                else:
                    out[key] = _scrub_foreign_terms(val, foreign)
        try:
            from orion_downstream_refinement import _contains_forbidden, _scrub_text, _scrub_text_preserve_lines

            for key in _NARRATIVE_KEYS:
                val = out.get(key)
                if isinstance(val, str) and val and _contains_forbidden(val):
                    out[key] = (
                        _scrub_text_preserve_lines(val) if key == "plan" else _scrub_text(val)
                    )
        except ImportError:
            pass
        gap = dict(out.get("research_gap_contract") or {})
        if gap.get("summary"):
            gap["summary"] = _scrub_foreign_terms(str(gap["summary"]), foreign)
            out["research_gap_contract"] = gap
            out["gap_dossier"] = gap["summary"]
    out["_domain_immutability_healed"] = healed
    return out


def audit_native_section_immutability(
    result: Dict[str, Any],
    *,
    section_key: str,
    native_terms: Sequence[str],
    forbidden_phrases: Sequence[str],
) -> Dict[str, Any]:
    text = _norm(str(result.get(section_key) or ""))
    if not text:
        return {"passed": True, "section": section_key, "violations": []}
    violations: List[str] = []
    for phrase in forbidden_phrases:
        if phrase and _norm(phrase) in text:
            violations.append(f"forbidden_phrase:{phrase}")
    for phrase in _FORBIDDEN_ORCHESTRATION_PROSE:
        if _norm(phrase) in text:
            violations.append(f"orchestration_leak:{phrase}")
    natives = [_norm(t) for t in native_terms if str(t).strip()]
    if natives and not _native_terms_present(text, natives):
        violations.append("missing_native_anchor")
    return {"passed": len(violations) == 0, "section": section_key, "violations": violations}


def audit_benchmark_stress_human_immutability(result: Dict[str, Any]) -> Dict[str, Any]:
    lock = dict(result.get("domain_immutability_lock") or {})
    profile = str(lock.get("immutability_profile") or "")
    benchmark_native = list(lock.get("benchmark_native") or [])
    stress_native = list(lock.get("stress_native") or [])
    ol = result.get("ontology_lock") if isinstance(result.get("ontology_lock"), dict) else {}
    graph = ol.get("immutable_ontology_graph") or {}
    human_lock = graph.get("human_workflow_lock") or ol.get("human_workflow_lock") or {}
    human_roles = list(human_lock.get("operator_roles") or [])

    audits = [
        audit_native_section_immutability(
            result,
            section_key="dataset_benchmark_narrative",
            native_terms=benchmark_native,
            forbidden_phrases=_GENERIC_BENCHMARK_PHRASES,
        ),
        audit_native_section_immutability(
            result,
            section_key="stress_testing_narrative",
            native_terms=stress_native,
            forbidden_phrases=("middleware", "orchestration engine", "validator trace"),
        ),
    ]
    if human_roles:
        audits.append(
            audit_native_section_immutability(
                result,
                section_key="deployment_realism_narrative",
                native_terms=human_roles,
                forbidden_phrases=(),
            )
        )
    violations: List[str] = []
    for audit in audits:
        violations.extend(
            f"{audit['section']}:{v}" for v in audit.get("violations") or []
        )
    return {
        "passed": len(violations) == 0,
        "audits": audits,
        "violations": violations[:20],
    }


def audit_cluster_immutability(result: Dict[str, Any]) -> Dict[str, Any]:
    frozen = frozen_cluster_labels_from_payload(result)
    current = list(result.get("cluster_names") or [])
    violations: List[str] = []
    for label in current:
        if is_forbidden_generic_cluster(label):
            violations.append(f"forbidden_cluster:{label[:60]}")
    lit_clusters = list(result.get("literature_clusters") or [])
    for row in lit_clusters:
        if isinstance(row, dict):
            lbl = str(row.get("label") or "")
            if lbl and is_forbidden_generic_cluster(lbl):
                violations.append(f"literature_cluster_forbidden:{lbl[:60]}")
    return {
        "passed": len(violations) == 0,
        "frozen_labels": frozen,
        "current_labels": current,
        "violations": violations,
    }


def extend_problem_native_lock_bundle(
    bundle: Dict[str, Any],
    *,
    topic: str,
    profile: str,
    quantum_route: Optional[Dict[str, Any]] = None,
    methodology_bundle: Optional[Dict[str, Any]] = None,
    ontology_lock: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    out = dict(bundle)
    route = quantum_route or {}
    out["stress_family_lock"] = build_stress_family_lock(
        profile=profile,
        stress_native=list(route.get("stress_native") or []),
        topic=topic,
    )
    out["human_workflow_lock"] = build_human_workflow_lock(
        profile=profile,
        topic=topic,
        ontology_lock=ontology_lock,
    )
    out["cluster_immutability_lock"] = build_cluster_immutability_lock(
        topic=topic,
        methodology_bundle=methodology_bundle,
    )
    out["operational_ecosystem_lock"] = {
        "operational_semantics_score": route.get("operational_semantics_score"),
        "operational_ecosystem_priority": bool(route.get("operational_ecosystem_lock")),
        "ai_architecture_penalty": route.get("ai_architecture_only_score"),
        "sealed": True,
    }
    return out


def apply_absolute_domain_immutability(result: Dict[str, Any]) -> Dict[str, Any]:
    """Full immutability pass: seal locks, audit all sections, heal violations."""
    if not domain_immutability_enabled():
        return result

    from orion_domain_immutability import (
        audit_domain_immutability,
        build_immutable_context,
        seal_domain_immutability_lock,
    )

    out = seal_domain_immutability_lock(result)
    topic = str(out.get("topic") or "")
    profile = str((out.get("domain_immutability_lock") or {}).get("immutability_profile") or "general")
    ol = out.get("ontology_lock") if isinstance(out.get("ontology_lock"), dict) else {}

    quantum = out.get("domain_intelligence") or {}
    try:
        from config.orion_x_problem_native_locks import build_problem_native_lock_bundle

        bundle = build_problem_native_lock_bundle(
            topic,
            ontology_lock=ol,
            constraints=str(out.get("constraints") or ""),
            goals=str(out.get("goals") or ""),
            gap_dossier=str(out.get("gap_dossier") or ""),
        )
        bundle = extend_problem_native_lock_bundle(
            bundle,
            topic=topic,
            profile=profile,
            quantum_route=dict(out.get("domain_immutability_lock") or {}),
            methodology_bundle=out.get("methodology_bundle"),
            ontology_lock=ol,
        )
        graph = dict(ol.get("immutable_ontology_graph") or {})
        graph.update({k: v for k, v in bundle.items() if k.endswith("_lock")})
        ol = {**ol, "immutable_ontology_graph": graph, **{k: v for k, v in bundle.items() if k.endswith("_lock")}}
        out["ontology_lock"] = ol
    except ImportError:
        pass

    refs = list(out.get("ranked_references") or [])
    blocked = list((out.get("domain_immutability_lock") or {}).get("blocked_terms") or [])
    lit_audit = audit_literature_ecosystem_firewall(
        refs,
        topic,
        profile=profile,
        ontology_lock=ol,
        blocked_terms=blocked,
    )
    if lit_audit.get("drop_recommended") and refs:
        filtered, dropped = filter_refs_ecosystem_firewall(
            refs,
            topic,
            profile=profile,
            ontology_lock=ol,
            blocked_terms=blocked,
        )
        if filtered:
            out["ranked_references"] = filtered
            if dropped:
                out.setdefault("research_pipeline_warnings", [])
                if isinstance(out["research_pipeline_warnings"], list):
                    out["research_pipeline_warnings"].append(
                        f"ecosystem_firewall:dropped_{len(dropped)}_refs"
                    )
        elif refs:
            try:
                from config.orion_x_strict_domain_enforcement import strict_domain_enforcement_enabled

                strict = strict_domain_enforcement_enabled()
            except ImportError:
                strict = False
            if strict:
                out["ranked_references"] = []
                out.setdefault("research_pipeline_warnings", [])
                if isinstance(out["research_pipeline_warnings"], list):
                    out["research_pipeline_warnings"].append(
                        "strict_domain_enforcement:all_refs_failed_ecosystem_firewall"
                    )
            else:
                min_keep = int(os.getenv("ORION_LIT_MIN_KEPT_REFS", "18"))
                out["ranked_references"] = list(refs)[: max(min_keep, min(len(refs), 24))]
                out.setdefault("research_pipeline_warnings", [])
                if isinstance(out["research_pipeline_warnings"], list):
                    out["research_pipeline_warnings"].append("ecosystem_firewall:kept_original_corpus")

    cluster_audit = audit_cluster_immutability(out)
    native_audit = audit_benchmark_stress_human_immutability(out)
    domain_audit = audit_domain_immutability(out)
    healed_any = False

    for _round in range(4):
        if not cluster_audit.get("passed"):
            out = _heal_cluster_labels(out)
            cluster_audit = audit_cluster_immutability(out)
            healed_any = True

        if not domain_audit.get("passed") or not native_audit.get("passed"):
            try:
                from orion_scientific_cognition import build_cognition_context
                from orion_domain_systems_cognition import apply_domain_systems_synthesis

                ctx = build_cognition_context(out)
                out = apply_domain_systems_synthesis(out, ctx)
                healed_any = True
            except ImportError:
                pass

        out = _force_narrative_immutability(out)
        healed_any = healed_any or bool(out.pop("_domain_immutability_healed", False))
        out = _inject_native_anchors(out)

        cluster_audit = audit_cluster_immutability(out)
        native_audit = audit_benchmark_stress_human_immutability(out)
        domain_audit = audit_domain_immutability(out)

        if all(a.get("passed") for a in (domain_audit, cluster_audit, native_audit)):
            break

    passed = all(a.get("passed") for a in (domain_audit, cluster_audit, native_audit))
    out["_domain_immutability_audit"] = {
        "domain": domain_audit,
        "literature_ecosystem": lit_audit,
        "clusters": cluster_audit,
        "benchmark_stress_human": native_audit,
        "absolute_directive": True,
        "healed": healed_any,
        "passed": passed,
    }
    try:
        from config.orion_x_strict_domain_enforcement import apply_strict_domain_halt_if_needed

        out = apply_strict_domain_halt_if_needed(out)
    except ImportError:
        pass
    try:
        from config.orion_x_final_governance_contract import apply_final_governance_contract

        out = apply_final_governance_contract(out)
    except ImportError:
        pass
    return out
