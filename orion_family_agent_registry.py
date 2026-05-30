"""
ORION X — auto-generated specialized agent spec for every canonical registry family (384+).
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

from config.orion_x_domain_registry import (
    DOMAIN_ALIAS_GROUPS,
    DOMAIN_LOCK_DEFAULTS,
    _BASE_DOMAIN_ALIAS_GROUPS,
    rank_domain_candidates,
)

# Cross-domain signature terms that must never leak (coarse profiles)
_GLOBAL_BLOCKED_SIGNATURES: Tuple[str, ...] = (
    "pacs",
    "ris",
    "dicom",
    "radiologist",
    "lesion",
    "mammograph",
    "ads-b",
    "atc",
    "runway occupancy",
    "siem",
    "xdr",
    "soc analyst",
    "ppe compliance",
    "factory-floor hazard",
    "baggage routing",
    "conveyor telemetry",
    "rfid gateway",
    "aftershock propagation",
    "seismic rescue gis",
)

_COARSE_POSITIVE_SIGNATURES: Dict[str, Tuple[str, ...]] = {
    "aviation": ("ads-b", "atc", "airspace", "runway", "aircraft", "trajectory"),
    "medical_imaging": ("pacs", "ris", "dicom", "radiologist", "lesion", "mammograph"),
    "cyber": ("siem", "xdr", "edr", "soc", "lateral movement", "mitre"),
    "industrial": ("factory-floor", "ppe", "hazard zone", "plc", "scada", "osha"),
    "disaster": ("earthquake", "seismic", "aftershock", "rescue", "gis", "rubble"),
    "weather": ("weather radar", "blizzard", "precipitation", "nowcast", "black ice"),
    "airport_logistics": ("baggage", "conveyor", "rfid", "bhs", "ground handling"),
    "maritime": ("ais", "vessel", "maritime", "shipping lane", "harbor"),
    "forecasting": ("forecast", "horizon", "seasonality", "time series"),
}


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", str(text or "").strip().lower())


def _humanize(family: str) -> str:
    return " ".join(p.capitalize() for p in family.split("_") if p)


def _tokens_from_aliases(aliases: Sequence[str], *, limit: int = 14) -> Tuple[str, ...]:
    out: List[str] = []
    for alias in aliases:
        a = _norm(alias)
        if not a or len(a) < 3:
            continue
        if a not in out:
            out.append(a)
        if len(out) >= limit:
            break
    return tuple(out)


def _infra_from_locks(family: str, title: str) -> Tuple[str, ...]:
    row = DOMAIN_LOCK_DEFAULTS.get(family) or {}
    parts: List[str] = []
    for key in (
        "systems_engineering_assumptions",
        "communication_assumptions",
        "compute_constraints",
        "deployment_constraints",
    ):
        for item in list(row.get(key) or [])[:2]:
            clean = _norm(str(item).replace("_", " "))
            if clean and clean not in parts:
                parts.append(clean.title())
    if not parts:
        try:
            from config.orion_x_domain_registrations import immutability_profile_for_family

            profile = immutability_profile_for_family(family)
            from orion_domain_specialized_agents import _DOMAIN_AGENTS

            spec = _DOMAIN_AGENTS.get(profile) or {}
            parts = [str(x) for x in list(spec.get("infrastructure") or ())[:3]]
        except ImportError:
            parts = []
    if not parts:
        parts = [
            f"{title} field telemetry ingress",
            f"{title} inference coordination tier",
            f"{title} deployment synchronization fabric",
        ]
    return tuple(parts[:5])


def _benchmarks_for_family(family: str, title: str) -> Tuple[str, ...]:
    low = family.lower()
    if any(k in low for k in ("medical", "radiology", "oncology", "cardio", "clinical")):
        return ("calibrated diagnostic error", "sensitivity at fixed specificity", "workflow latency")
    if any(k in low for k in ("cyber", "security", "threat")):
        return ("time-to-triage", "containment delay", "alert precision under load")
    if any(k in low for k in ("aviation", "aircraft", "airspace")):
        return ("trajectory stability", "rerouting latency", "throughput under congestion")
    if any(k in low for k in ("forecast", "climate", "weather", "hydrol")):
        return ("CRPS", "lead-time stability", "calibrated horizon error")
    if any(k in low for k in ("computer_vision", "vision", "opencv", "detection", "segmentation")):
        return ("mean average precision", "intersection-over-union stability", "inference latency percentiles")
    if any(k in low for k in ("industrial", "manufacturing", "robot")):
        return ("rare-event recall", "false-alarm rate", "edge latency percentiles")
    return (
        f"{title} field KPI adherence",
        "calibrated error under operational shift",
        "rare-regime stability under load",
    )


def _stress_for_family(family: str, title: str) -> Tuple[str, ...]:
    low = family.lower()
    if any(k in low for k in ("medical", "radiology", "pathology")):
        return ("scanner drift", "prevalence shift", "worklist saturation")
    if any(k in low for k in ("computer_vision", "vision", "opencv", "detection", "segmentation")):
        return ("lighting shifts", "camera dropout", "motion blur bursts", "occlusion cascades")
    if any(k in low for k in ("cyber", "security")):
        return ("schema drift", "alert-volume spikes", "campaign-scale load")
    if any(k in low for k in ("disaster", "seismic", "earthquake", "construction")):
        return ("aftershock propagation", "communication blackout", "infrastructure collapse")
    if any(k in low for k in ("airport", "baggage", "logistics", "supply")):
        return ("RFID dropout", "transfer congestion", "routing failure under peak load")
    if any(k in low for k in ("weather", "climate", "atmospheric")):
        return ("radar degradation", "sensor-grid dropout", "visibility collapse")
    if any(k in low for k in ("mining",)):
        return (
            "vibration spike propagation",
            "haul-truck downtime spillback",
            "remote telemetry dropout on haul routes",
        )
    if any(k in low for k in ("autonomous", "vehicle", "driving", "trucking", "adas")):
        return (
            "adverse weather occlusion",
            "lidar-camera fusion dropout",
            "localization drift under precipitation",
        )
    if any(k in low for k in ("industrial", "phm", "manufacturing", "pharma", "retail", "construction", "crop", "agriculture")):
        return (
            "edge compute throttling",
            "cross-line density surges",
            "camera and sensor dropout",
        )
    if any(k in low for k in ("vision", "opencv", "detection", "segmentation", "camera")):
        return (
            "lighting shifts",
            "camera dropout",
            "motion blur bursts",
            "occlusion cascades",
        )
    return (
        "operational load spikes",
        f"{title} synchronization stress",
        "field telemetry dropout",
    )


def build_family_agent_spec(family: str, *, immutability_profile: str = "general") -> Dict[str, Any]:
    canon = str(family or "").strip()
    title = _humanize(canon)
    base = list(_BASE_DOMAIN_ALIAS_GROUPS.get(canon) or ())
    expanded = list(DOMAIN_ALIAS_GROUPS.get(canon) or ())
    positives = _tokens_from_aliases(base or expanded[:20])
    if canon.replace("_", " ") not in positives:
        positives = (canon.replace("_", " "),) + positives

    blocked: List[str] = list(_GLOBAL_BLOCKED_SIGNATURES)
    coarse_sigs = _COARSE_POSITIVE_SIGNATURES.get(immutability_profile) or ()
    for term in coarse_sigs:
        t = _norm(term)
        if t and t not in positives and t not in blocked:
            blocked.append(t)
    for prof, terms in _COARSE_POSITIVE_SIGNATURES.items():
        if prof == immutability_profile:
            continue
        for term in terms[:8]:
            t = _norm(term)
            if len(t) >= 5 and t not in blocked:
                blocked.append(t)

    return {
        "agent_id": canon,
        "registry_families": (canon,),
        "publication_lock": canon,
        "immutability_profile": immutability_profile,
        "positive": positives,
        "blocked": tuple(dict.fromkeys(blocked))[:28],
        "infrastructure": _infra_from_locks(canon, title),
        "benchmarks": _benchmarks_for_family(canon, title),
        "stress": _stress_for_family(canon, title),
        "methodology_anchor": (
            f"Rebuild methodology from {title} operational workflows, infrastructure topology, "
            "deployment constraints, and human coordination patterns—not prior templates."
        ),
    }


def build_all_family_agents() -> Dict[str, Dict[str, Any]]:
    from config.orion_x_domain_registrations import immutability_profile_for_family

    registry: Dict[str, Dict[str, Any]] = {}
    for family in sorted(DOMAIN_ALIAS_GROUPS.keys()):
        profile = immutability_profile_for_family(family)
        registry[family] = build_family_agent_spec(family, immutability_profile=profile)
    return registry


FAMILY_AGENT_REGISTRY: Dict[str, Dict[str, Any]] = build_all_family_agents()


def family_agent_for(family: str) -> Dict[str, Any]:
    canon = str(family or "").strip()
    return dict(FAMILY_AGENT_REGISTRY.get(canon) or build_family_agent_spec(canon))


def score_family_operational_fit(topic_blob: str, family: str) -> float:
    spec = family_agent_for(family)
    score = 0.0
    shallow = frozenset(
        {"tracking", "monitoring", "detection", "prediction", "hazard", "fusion", "analytics"}
    )
    for term in spec.get("positive") or ():
        t = _norm(term)
        if not t:
            continue
        if t in topic_blob:
            w = 3.0 if " " in t or len(t) > 9 else 1.6
            if t in shallow:
                w *= 0.4
            score += w
    for term in spec.get("blocked") or ():
        if _norm(term) in topic_blob:
            score -= 2.0
    return score


def rank_family_agents_for_topic(topic: str, *, limit: int = 12) -> List[Dict[str, Any]]:
    blob = _norm(topic)
    shallow = rank_domain_candidates(blob, limit=max(limit, 16))
    candidates: Set[str] = {str(item.get("family") or "") for item in shallow if item.get("family")}
    for family in candidates.copy():
        if family in FAMILY_AGENT_REGISTRY:
            continue
        candidates.add(family)
    scored = [
        (score_family_operational_fit(blob, fam), fam)
        for fam in candidates
        if fam in FAMILY_AGENT_REGISTRY
    ]
    scored.sort(key=lambda x: (-x[0], x[1]))
    out: List[Dict[str, Any]] = []
    for score, fam in scored[:limit]:
        spec = family_agent_for(fam)
        out.append(
            {
                "family": fam,
                "score": round(score, 3),
                "immutability_profile": spec.get("immutability_profile"),
                "agent_id": fam,
            }
        )
    return out


def blocked_terms_for_family(family: str) -> Tuple[str, ...]:
    return tuple(family_agent_for(family).get("blocked") or ())


def foreign_terms_for_family(family: str) -> Tuple[str, ...]:
    active = family_agent_for(family)
    active_profile = str(active.get("immutability_profile") or "general")
    foreign: Set[str] = set(active.get("blocked") or ())
    for fam, spec in FAMILY_AGENT_REGISTRY.items():
        if fam == family:
            continue
        if str(spec.get("immutability_profile")) == active_profile:
            continue
        for term in spec.get("positive") or ():
            t = _norm(term)
            if len(t) >= 3:
                foreign.add(t)
    return tuple(sorted(foreign))[:80]
