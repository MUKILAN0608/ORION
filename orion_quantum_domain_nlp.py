"""
ORION X — Quantum Domain NLP: operational-ecosystem routing (not shallow keyword overlap).
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from config.orion_x_domain_registry import UNRESOLVED_DOMAIN, rank_domain_candidates, resolve_domain_family
from orion_domain_specialized_agents import select_specialized_agent

import json
import os
import re

_UNRESOLVED_FAMILIES = frozenset(
    {
        UNRESOLVED_DOMAIN,
        "unresolved_domain",
        "general_intelligence",
        "multimodal_ai",
        "general_ml",
        "general_ml_research",
        "mission-defined",
    }
)

SEMANTIC_AXES: tuple[str, ...] = (
    "operational",
    "infrastructure",
    "deployment",
    "workflow",
    "benchmark",
    "systems_engineering",
    "runtime_behavior",
    "human_workflow",
    "environmental",
    "scientific_ecosystem",
    "stress_condition",
    "failure_propagation",
    "synchronization",
    "human_coordination",
)

_AXIS_KEYWORDS: Dict[str, tuple[str, ...]] = {
    "operational": (
        "workflow", "operations", "dispatch", "triage", "screening", "routing",
        "congestion", "queue depth", "turnaround", "throughput",
    ),
    "infrastructure": (
        "broker", "gateway", "bus", "mesh", "fabric", "telemetry", "dicom",
        "siem", "ads-b", "ais", "radar", "pacs", "rfid",
    ),
    "deployment": (
        "edge", "latency", "failover", "rollout", "production", "on-prem",
        "slo", "degraded mode", "hot-standby", "regional shard",
    ),
    "workflow": (
        "escalation", "handoff", "review loop", "supervisor", "controller",
        "worklist", "triage queue", "pathology confirmation", "reroute",
    ),
    "benchmark": (
        "auc", "recall", "mae", "rmse", "calibration", "throughput",
        "skill score", "crps", "dice", "ber", "f1", "holdout",
    ),
    "systems_engineering": (
        "scalability", "reliability", "redundancy", "versioning", "consensus",
        "partition", "replay", "backpressure", "arbitration",
    ),
    "runtime_behavior": (
        "stream", "queue", "shard", "scheduler", "backpressure", "batching",
        "drift", "recalibration", "rollback", "adaptive threshold",
    ),
    "human_workflow": (
        "analyst", "clinician", "controller", "operator", "radiologist",
        "supervisor", "atc", "dispatcher", "harbor master", "soc",
    ),
    "environmental": (
        "weather", "terrain", "climate", "visibility", "sensor grid", "radar",
        "sea state", "aftershock", "blackout", "terrain occlusion",
    ),
    "scientific_ecosystem": (
        "benchmark corpus", "dataset", "baseline", "holdout", "multi-site",
        "longitudinal", "registry", "prospective", "external validation",
    ),
    "stress_condition": (
        "overload", "blackout", "dropout", "cascade", "degradation", "saturation",
        "burst", "regime shift", "partial failure", "contamination",
    ),
    "failure_propagation": (
        "cascade", "collapse", "spillback", "containment", "equilibrium",
        "nonlinear", "coupled", "recovery transient", "instability wave",
    ),
    "synchronization": (
        "consensus", "clock skew", "alignment", "phase coupling", "arbitration",
        "packet loss", "late event", "replay", "timestamp",
    ),
    "human_coordination": (
        "escalation", "handoff", "override", "trust recalibration", "workload",
        "conflicting priority", "operator overload", "recovery arbitration",
    ),
}


def _operational_semantics_score(blob: str, profile: str) -> float:
    """Domain-first operational semantics density — not algorithm-family overlap."""
    hits = _axis_hits(blob)
    if not hits:
        return 0.0
    weights = {
        "operational": 1.35,
        "infrastructure": 0.12,
        "deployment": 1.05,
        "workflow": 1.25,
        "failure_propagation": 1.4,
        "synchronization": 0.15,
        "human_coordination": 1.15,
        "environmental": 1.0,
        "benchmark": 0.75,
    }
    profile_boost = {
        "medical_imaging": ("workflow", "benchmark", "human_workflow"),
        "aviation": ("operational", "synchronization", "environmental"),
        "cyber": ("failure_propagation", "infrastructure", "human_coordination"),
        "disaster": ("failure_propagation", "environmental", "operational"),
        "computer_vision": ("infrastructure", "deployment", "runtime_behavior"),
    }.get(profile, ("operational", "infrastructure", "deployment"))
    score = sum(hits.get(ax, 0) * weights.get(ax, 1.0) for ax in hits)
    score += sum(hits.get(ax, 0) * 0.5 for ax in profile_boost if ax in hits)
    return min(1.0, score / 12.0)


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", str(text or "").strip().lower())


def _axis_hits(blob: str) -> Dict[str, int]:
    hits: Dict[str, int] = {}
    for axis, keys in _AXIS_KEYWORDS.items():
        count = sum(1 for k in keys if k in blob)
        if count:
            hits[axis] = count
    return hits


def _gemini_domain_enabled() -> bool:
    return os.getenv("ORION_QNLP_GEMINI_DOMAIN", "true").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def _parse_gemini_json(raw: str) -> Dict[str, Any]:
    text = str(raw or "").strip()
    if not text:
        return {}
    fence = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.S)
    if fence:
        text = fence.group(1)
    start = text.find("{")
    end = text.rfind("}")
    if start >= 0 and end > start:
        text = text[start : end + 1]
    try:
        payload = json.loads(text)
        return payload if isinstance(payload, dict) else {}
    except json.JSONDecodeError:
        return {}


def _transformer_rerank_enabled() -> bool:
    return os.getenv("ORION_QNLP_TRANSFORMER_RERANK", "true").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def _candidate_passage_text(candidate: Dict[str, Any]) -> str:
    fam = str(candidate.get("family") or "").replace("_", " ")
    aliases = " ".join(list(candidate.get("matched_aliases") or [])[:4])
    return f"{fam} scientific domain: {aliases}".strip()


def transformer_rerank_domain_candidates(
    topic: str,
    candidates: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """
    Two-stage rerank: E5-large bi-encoder retrieval + BGE cross-encoder reranker.
    """
    if not _transformer_rerank_enabled() or not candidates:
        return candidates
    try:
        from semantic_engine.embedding_backend import two_stage_rerank_scores

        passages = [_candidate_passage_text(c) for c in candidates]
        bi_sims, ce_scores = two_stage_rerank_scores(topic, passages)
        reranked: List[Dict[str, Any]] = []
        use_ce = ce_scores.size == len(candidates) and ce_scores.size > 0
        for i, row in enumerate(candidates):
            bi_sim = float(bi_sims[i]) if i < len(bi_sims) else 0.0
            if use_ce:
                ce = float(ce_scores[i])
                # Cross-encoder is primary; bi-encoder provides tie-break
                combined = ce * 60.0 + bi_sim * 15.0
                reranked.append(
                    {
                        **row,
                        "score": float(row.get("score") or 0.0) + combined,
                        "transformer_sim": bi_sim,
                        "cross_encoder_score": ce,
                    }
                )
            else:
                boost = bi_sim * 55.0
                reranked.append(
                    {
                        **row,
                        "score": float(row.get("score") or 0.0) + boost,
                        "transformer_sim": bi_sim,
                    }
                )
        reranked.sort(key=lambda x: -float(x.get("score") or 0.0))
        try:
            from config.orion_x_domain_registrations import immutability_profile_for_family
            from orion_domain_immutability_core import ai_architecture_only_score

            for row in reranked:
                fam = str(row.get("family") or "")
                prof = immutability_profile_for_family(fam) if fam else ""
                passage = _candidate_passage_text(row)
                passage_ai = ai_architecture_only_score(passage)
                op = _operational_semantics_score(f"{topic} {passage}", prof)
                if passage_ai >= 0.30 and op < 0.42:
                    row["score"] = float(row.get("score") or 0.0) - passage_ai * 55.0
                    row["ai_architecture_penalty"] = True
            reranked.sort(key=lambda x: -float(x.get("score") or 0.0))
        except ImportError:
            pass
        return reranked
    except Exception:
        try:
            from semantic_engine.embeddings import query_passage_similarity

            passages = [_candidate_passage_text(c) for c in candidates]
            sims = query_passage_similarity(topic, passages)
            reranked = []
            for i, row in enumerate(candidates):
                sim = float(sims[i]) if i < len(sims) else 0.0
                reranked.append(
                    {**row, "score": float(row.get("score") or 0.0) + sim * 55.0, "transformer_sim": sim}
                )
            reranked.sort(key=lambda x: -float(x.get("score") or 0.0))
            try:
                from config.orion_x_domain_registrations import immutability_profile_for_family
                from orion_domain_immutability_core import ai_architecture_only_score

                for row in reranked:
                    fam = str(row.get("family") or "")
                    prof = immutability_profile_for_family(fam) if fam else ""
                    passage = _candidate_passage_text(row)
                    passage_ai = ai_architecture_only_score(passage)
                    op = _operational_semantics_score(f"{topic} {passage}", prof)
                    if passage_ai >= 0.35 and op < 0.38:
                        row["score"] = float(row.get("score") or 0.0) - passage_ai * 45.0
                        row["ai_architecture_penalty"] = True
                reranked.sort(key=lambda x: -float(x.get("score") or 0.0))
            except ImportError:
                pass
            return reranked
        except Exception:
            return candidates


def gemini_quantum_domain_resolve(
    topic: str,
    *,
    candidates: List[Dict[str, Any]],
    axis_hits: Dict[str, int],
    registry_family: str = "",
    agent_route: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Gemini disambiguation over registry candidates, QIPSR signals, and quantum semantic axes.
    Used when shallow routing is unresolved or low-confidence.
    """
    if not _gemini_domain_enabled() or not candidates:
        return {}

    lines: List[str] = []
    for row in candidates[:10]:
        fam = str(row.get("family") or "")
        if not fam:
            continue
        aliases = ", ".join(list(row.get("matched_aliases") or [])[:3])
        lines.append(f"- {fam} (score={row.get('score')}): {aliases}")

    qipsr_note = ""
    try:
        from agents.quantum_nlp_service import get_session_analysis

        analysis = get_session_analysis(topic, "")
        qipsr_note = (
            f"semantic_alignment={analysis.get('semantic_alignment')}, "
            f"coherence={analysis.get('coherence')}, uncertainty={analysis.get('uncertainty')}"
        )
    except Exception:
        qipsr_note = "qipsr_unavailable"

    agent_scores = dict((agent_route or {}).get("agent_scores") or {})
    score_line = ", ".join(f"{k}:{v}" for k, v in list(agent_scores.items())[:5])

    prompt = f"""You are ORION Quantum Domain NLP. Select the single best registry_family slug for this research mission.

TOPIC: {topic[:400]}

QUANTUM SEMANTIC AXES (keyword hits): {axis_hits}
QIPSR SIGNAL: {qipsr_note}
SHALLOW REGISTRY FAMILY: {registry_family or "unresolved_domain"}
AGENT SCORES: {score_line or "n/a"}

REGISTRY CANDIDATES (choose exactly one slug from this list):
{chr(10).join(lines)}

Rules:
- Ask "What REAL operational ecosystem does this belong to?" NOT "What AI stack resembles this?"
- Prefer the operationally correct scientific domain (e.g. oncology for lung cancer survival, not generic ML).
- FORBIDDEN: routing via AI architecture similarity, RL overlap, transformer overlap, multimodal overlap alone.
- immutability_profile must be one of: aviation, industrial, cyber, medical_imaging, computer_vision, maritime, disaster, forecasting, weather, airport_logistics
- Respond with ONLY one JSON object, no markdown:
{{"registry_family":"<slug>","immutability_profile":"<profile>","confidence":0.85,"rationale":"brief reason"}}
"""
    try:
        from gemini_client import ask_gemini

        raw = ask_gemini(
            prompt=prompt,
            generation_config={"temperature": 0.08, "max_output_tokens": 280},
        )
        parsed = _parse_gemini_json(raw)
        family = str(parsed.get("registry_family") or "").strip()
        if not family:
            return {}
        profile = str(parsed.get("immutability_profile") or "").strip()
        try:
            from config.orion_x_domain_registrations import immutability_profile_for_family

            if not profile or profile == "general":
                profile = immutability_profile_for_family(family)
        except ImportError:
            profile = profile or "industrial"
        return {
            "canonical_family": family,
            "immutability_profile": profile,
            "specialized_agent": profile,
            "routing_confidence": float(parsed.get("confidence") or 0.72),
            "routing_rationale": str(parsed.get("rationale") or "Gemini quantum-domain disambiguation"),
            "gemini_domain_lock": True,
            "quantum_override": True,
        }
    except Exception as exc:
        return {"gemini_domain_error": str(exc)[:180]}


def resolve_quantum_domain(
    topic: str,
    *,
    ontology_lock: Optional[Dict[str, Any]] = None,
    seed_family: str = "",
) -> Dict[str, Any]:
    """
    Determine TRUE operational ecosystem via multi-axis semantics + specialized agents.
  Replaces shallow registry-only routing when confidence warrants override.
    """
    blob = _norm(topic)
    registry_family = resolve_domain_family(topic, ontology_lock)
    if registry_family == UNRESOLVED_DOMAIN and seed_family:
        registry_family = seed_family
    try:
        from orion_domain_specialized_agents import _topic_native_family_override
        from orion_family_agent_registry import rank_family_agents_for_topic

        registry_family = _topic_native_family_override(
            topic,
            registry_family,
            rank_family_agents_for_topic(topic, limit=8),
        )
    except ImportError:
        pass

    try:
        from config.orion_x_domain_registry import _topic_semantic_family_lock

        semantic_lock = _topic_semantic_family_lock(blob)
    except ImportError:
        semantic_lock = ""
    registry_authority = bool(semantic_lock and semantic_lock == registry_family)

    agent_route = select_specialized_agent(
        topic,
        registry_family=registry_family,
        ontology_lock=ontology_lock,
    )
    shallow_candidates = rank_domain_candidates(blob, limit=10)
    shallow_candidates = transformer_rerank_domain_candidates(topic, shallow_candidates)
    axis_hits = _axis_hits(blob)
    op_semantics = _operational_semantics_score(blob, str(agent_route.get("immutability_profile") or ""))
    confidence = float(agent_route.get("confidence") or 0.0)
    if op_semantics >= 0.35:
        confidence = min(1.0, confidence + op_semantics * 0.15)
    ai_arch_score = 0.0
    try:
        from orion_domain_immutability_core import ai_architecture_only_score

        ai_arch_score = ai_architecture_only_score(blob)
        if ai_arch_score >= 0.30 and op_semantics < 0.42:
            confidence = max(0.0, confidence - ai_arch_score * 0.45)
        elif ai_arch_score >= 0.40 and op_semantics < 0.35:
            confidence = max(0.0, confidence - ai_arch_score * 0.30)
    except ImportError:
        pass

    try:
        from config.orion_x_strict_domain_enforcement import operational_ecosystem_lock_threshold

        op_lock_threshold = operational_ecosystem_lock_threshold()
    except ImportError:
        op_lock_threshold = float(os.getenv("ORION_OPERATIONAL_ECO_LOCK_THRESHOLD", "0.42"))
    operational_ecosystem_lock = op_semantics >= op_lock_threshold and confidence >= 0.35

    if registry_family in _UNRESOLVED_FAMILIES and shallow_candidates:
        top = shallow_candidates[0]
        top_family = str(top.get("family") or "")
        try:
            from config.orion_x_domain_registrations import immutability_profile_for_family

            top_profile = immutability_profile_for_family(top_family) if top_family else ""
        except Exception:
            top_profile = ""
        top_op = _operational_semantics_score(blob, top_profile) if top_profile else 0.0
        if (
            float(top.get("transformer_sim") or 0.0) >= 0.42
            and top_family
            and operational_ecosystem_lock
            and ai_arch_score < 0.40
            and top_op >= op_lock_threshold * 0.85
            and not top.get("ai_architecture_penalty")
        ):
            registry_family = top_family

    quantum_family = str(agent_route.get("canonical_family") or registry_family)
    quantum_profile = str(
        agent_route.get("immutability_profile") or agent_route.get("agent_id") or ""
    )

    override = False
    if quantum_profile != "general" and confidence >= 0.35:
        if registry_family in (UNRESOLVED_DOMAIN, "general_intelligence", "multimodal_ai"):
            override = True
        elif profile_for_registry_mismatch(registry_family, quantum_profile):
            override = True
        elif confidence >= 0.45 and quantum_profile in (
            "airport_logistics",
            "disaster",
            "weather",
            "medical_imaging",
            "maritime",
            "aviation",
            "cyber",
            "industrial",
            "computer_vision",
            "forecasting",
            "transportation",
            "energy",
            "agriculture",
            "environmental",
            "space",
        ):
            override = True

    try:
        from orion_domain_specialized_agents import profile_for_registry_family
    except ImportError:
        def profile_for_registry_family(_: str) -> str:  # type: ignore
            return "general"

    agent_id = str(agent_route.get("agent_id") or "")
    if operational_ecosystem_lock and registry_authority:
        try:
            reg_profile = profile_for_registry_family(registry_family)
            reg_op = _operational_semantics_score(blob, reg_profile)
            if reg_op < op_semantics * 0.65:
                registry_authority = False
        except Exception:
            pass
    if operational_ecosystem_lock and not registry_authority:
        final_family = quantum_family
        quantum_profile = str(
            agent_route.get("immutability_profile")
            or profile_for_registry_family(quantum_family)
            or quantum_profile
        )
        override = True
    elif registry_authority and registry_family:
        route_family = str(agent_route.get("canonical_family") or "")
        if route_family and route_family != registry_family:
            final_family = route_family
            quantum_profile = str(
                profile_for_registry_family(route_family)
                or agent_route.get("immutability_profile")
                or quantum_profile
            )
            override = True
        else:
            final_family = registry_family
            quantum_profile = str(
                profile_for_registry_family(registry_family)
                or agent_route.get("immutability_profile")
                or quantum_profile
            )
            override = False
    elif (
        registry_family
        and registry_family not in (UNRESOLVED_DOMAIN, "general_intelligence", "multimodal_ai")
        and agent_id.endswith("_mapping")
        and registry_family != quantum_family
        and not (ai_arch_score >= 0.42 and op_semantics < op_lock_threshold)
    ):
        final_family = registry_family
        quantum_profile = str(
            agent_route.get("immutability_profile")
            or profile_for_registry_family(registry_family)
            or quantum_profile
        )
        override = False
    else:
        final_family = quantum_family if override else registry_family
        if (
            registry_family
            and registry_family not in _UNRESOLVED_FAMILIES
            and final_family != registry_family
            and not override
            and float(agent_route.get("confidence") or 0.0) < 0.82
            and not (ai_arch_score >= 0.40 and op_semantics < op_lock_threshold)
        ):
            final_family = registry_family
            quantum_profile = str(
                profile_for_registry_family(registry_family) or quantum_profile
            )
    if final_family == UNRESOLVED_DOMAIN:
        final_family = quantum_family

    needs_gemini = (
        final_family in _UNRESOLVED_FAMILIES
        or registry_family in _UNRESOLVED_FAMILIES
        or confidence < 0.38
    ) and not (ai_arch_score >= 0.50 and op_semantics < 0.35)
    gemini_route: Dict[str, Any] = {}
    if needs_gemini:
        gemini_route = gemini_quantum_domain_resolve(
            topic,
            candidates=shallow_candidates,
            axis_hits=axis_hits,
            registry_family=registry_family,
            agent_route=agent_route,
        )
        if gemini_route.get("canonical_family"):
            final_family = str(gemini_route["canonical_family"])
            quantum_profile = str(gemini_route.get("immutability_profile") or quantum_profile)
            confidence = max(confidence, float(gemini_route.get("routing_confidence") or 0.0))
            override = True

    try:
        from orion_domain_runtime import _coerce_profile
        from config.orion_x_domain_registrations import immutability_profile_for_family

        family_profile = immutability_profile_for_family(final_family)
        route_profile = str(agent_route.get("immutability_profile") or "")
        if family_profile and family_profile not in {"", "general"}:
            if route_profile and route_profile not in {"", "general", "industrial"}:
                op_route = _operational_semantics_score(blob, route_profile)
                op_family = _operational_semantics_score(blob, family_profile)
                quantum_profile = route_profile if op_route > op_family + 0.05 else family_profile
            else:
                quantum_profile = family_profile
        quantum_profile = _coerce_profile(quantum_profile, final_family)
    except ImportError:
        if not quantum_profile or quantum_profile == "general":
            from config.orion_x_domain_registrations import immutability_profile_for_family

            quantum_profile = immutability_profile_for_family(final_family)

    # Absolute lock: AI-architecture similarity cannot override weak operational fit.
    if ai_arch_score >= 0.48 and op_semantics < 0.38:
        op_family = _operational_semantics_score(blob, quantum_profile)
        op_agent = _operational_semantics_score(blob, str(agent_route.get("immutability_profile") or ""))
        if op_agent > op_family + 0.06 and str(agent_route.get("canonical_family") or ""):
            final_family = str(agent_route.get("canonical_family"))
            quantum_profile = str(
                agent_route.get("immutability_profile")
                or profile_for_registry_family(final_family)
                or quantum_profile
            )
            override = True
        elif final_family in _UNRESOLVED_FAMILIES or final_family in (
            "general_intelligence",
            "multimodal_ai",
            "stream_processing",
        ):
            final_family = quantum_family or final_family
            quantum_profile = str(
                agent_route.get("immutability_profile")
                or profile_for_registry_family(final_family)
                or quantum_profile
            )

    return {
        "canonical_family": final_family,
        "registry_family_shallow": registry_family,
        "immutability_profile": quantum_profile,
        "specialized_agent": quantum_profile,
        "quantum_override": override,
        "routing_confidence": confidence,
        "semantic_axes": axis_hits,
        "operational_semantics_score": round(op_semantics, 3),
        "operational_ecosystem_lock": operational_ecosystem_lock,
        "ai_architecture_only_score": round(ai_arch_score, 3),
        "registry_authority": registry_authority,
        "semantic_lock": semantic_lock or None,
        "agent_route": agent_route,
        "shallow_candidates": shallow_candidates,
        "routing_rationale": _routing_rationale(
            topic,
            final_family=final_family,
            profile=quantum_profile,
            override=override,
            agent_route=agent_route,
        ),
        "blocked_terms": list(agent_route.get("blocked_terms") or []),
        "blocked_agents": list(agent_route.get("blocked_agents") or []),
        "infrastructure_native": list(agent_route.get("infrastructure_native") or []),
        "benchmark_native": list(agent_route.get("benchmark_native") or []),
        "stress_native": list(agent_route.get("stress_native") or []),
        "gemini_domain_route": gemini_route or None,
    }


def profile_for_registry_mismatch(registry_family: str, quantum_profile: str) -> bool:
    from orion_domain_specialized_agents import profile_for_registry_family

    expected = profile_for_registry_family(registry_family)
    if expected == "general" or quantum_profile == "general":
        return False
    return expected != quantum_profile


def _routing_rationale(
    topic: str,
    *,
    final_family: str,
    profile: str,
    override: bool,
    agent_route: Dict[str, Any],
) -> str:
    mode = "quantum operational lock" if override else "registry-aligned lock"
    scores = agent_route.get("agent_scores") or {}
    top = ", ".join(f"{k}:{v}" for k, v in list(scores.items())[:3])
    return (
        f"{mode} for '{topic[:80]}' → family={final_family}, agent={profile}"
        + (f" (scores {top})" if top else "")
    )


def enrich_domain_intelligence(
    intelligence: Dict[str, Any],
    topic: str,
    *,
    ontology_lock: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Merge quantum routing into an existing domain_intelligence dict."""
    quantum = resolve_quantum_domain(topic, ontology_lock=ontology_lock)
    out = dict(intelligence)
    out["canonical_family"] = quantum["canonical_family"]
    out["quantum_domain"] = quantum
    out["immutability_profile"] = quantum["immutability_profile"]
    out["specialized_agent"] = quantum["specialized_agent"]
    out["routing_rationale"] = quantum["routing_rationale"]
    out["routing_confidence"] = max(
        float(out.get("routing_confidence") or 0.0),
        float(quantum.get("routing_confidence") or 0.0),
    )
    blocked = list(out.get("blocked_terms") or [])
    for term in quantum.get("blocked_terms") or []:
        if term not in blocked:
            blocked.append(term)
    out["blocked_terms"] = blocked[:24]
    out["blocked_families"] = list(
        dict.fromkeys(list(out.get("blocked_families") or []) + list(quantum.get("blocked_agents") or []))
    )[:12]
    lock_dims = dict(out.get("routing_lock_dimensions") or {})
    lock_dims["quantum_operational"] = list(quantum.get("infrastructure_native") or [])[:4]
    lock_dims["quantum_benchmark"] = list(quantum.get("benchmark_native") or [])[:4]
    out["routing_lock_dimensions"] = lock_dims
    return out
