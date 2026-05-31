"""
ORION X — domain-native scientific cognition & reviewer-grade synthesis.

Replaces generalized operational AI cadence with domain-specialized systems-engineering prose,
reviewer-grade literature critique, publication-authentic clusters, and varied scientific writing.
"""

from __future__ import annotations

import hashlib
import os
import re
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

from orion_downstream_refinement import (
    _clean,
    _clean_preserving_lines,
    _coarse_profile,
    _contains_forbidden,
    _profile_from_result,
    _scrub_text,
    _scrub_text_preserve_lines,
)
from orion_family_agent_registry import family_agent_for

_FORBIDDEN_CLUSTER = re.compile(
    r"(?i)(intelligence systems|forecasting intelligence|diagnostic evidence analytics|"
    r"analytics framework|optimization intelligence|smart optimization|variant\s*\d*|"
    r"multimodal ai|generic graph|feature extraction scaffolding|"
    r"delineation intelligence|scientific intelligence|signal analysis|mission-aligned cluster|"
    r"mission-driven scientific|framework intelligence|diagnostic learning)"
)

_GENERIC_STRESS = frozenset(
    {
        "distribution shift",
        "synchronization failure",
        "infrastructure overload",
        "clinical control infrastructure overload",
        "industrial phm infrastructure overload",
        "airport operations infrastructure overload",
        "forecasting infrastructure overload",
        "retail business infrastructure overload",
    }
)

_ACRONYMS = frozenset(
    {
        "ais",
        "gis",
        "rfid",
        "pacs",
        "siem",
        "xdr",
        "edr",
        "atm",
        "bhs",
        "vts",
        "nwp",
        "ppe",
        "soc",
        "osha",
        "insar",
        "crps",
        "mape",
        "rmse",
        "mae",
        "auc",
    }
)

_FORBIDDEN_CADENCE = re.compile(
    r"(?i)(current systems|deployment constrained by|this report is framed|"
    r"operational dependencies|domain signals|runtime instability|"
    r"synchronization structure|generalized operational|orchestration|validator trace|"
    r"execution gate|governance agent|hallucination agent|middleware diagnostic|"
    r"runtime coordination|operational dependencies|ai coordination|"
    r"synthesis halted|pipeline warning|trust gate|pre_generation_gate)"
)

_AGENT_BOILERPLATE_RE = re.compile(
    r"(?i)(telemetry synchronization bus|operational inference tier|multi-site coordination fabric|"
    r"infrastructure overload|synchronization failure|operational kpi adherence|"
    r"calibrated error under shift|rare-regime stability|domain compliance)"
)

_TOPIC_PROFILE_HINTS: Tuple[Tuple[Tuple[str, ...], str], ...] = (
    (("ais", "harbor", "berth", "vessel", "maritime", "shipping lane", "nautical", "colreg", "port crane"), "maritime"),
    (("ads-b", "atc", "runway", "airspace", "en-route", "atm coordination", "flight path"), "aviation"),
    (("mammography", "mri", "radiology", "pacs", "dicom", "screening triage", "lesion", "histopathology"), "medical_imaging"),
    (("soc", "siem", "xdr", "edr", "ransomware", "lateral movement", "mitre", "intrusion"), "cyber"),
    (("earthquake", "seismic", "aftershock", "rescue corridor", "gis rescue", "rubble"), "disaster"),
    (("blizzard", "nowcast", "precipitation", "black ice", "road condition", "weather radar"), "weather"),
    (("baggage", "conveyor", "rfid", "bhs", "sortation", "ground handling"), "airport_logistics"),
    (("ppe", "factory floor", "osha", "shop floor", "hazard zone"), "industrial"),
    (("pharmaceutical", "gmp", "batch deviation", "batch record", "pharma manufacturing", "manufacturing line"), "industrial"),
    (("demand forecasting", "promotional lift", "seasonality", "multi-echelon", "time series"), "forecasting"),
    (("liver", "hepatology", "cirrhosis", "fibrosis", "hepatic"), "medical_imaging"),
    (("semiconductor", "wafer", "lithography", "etch", "fab yield"), "industrial"),
    (("wildfire", "fire perimeter", "fuels", "smoke plume", "fire spread"), "disaster"),
    (("pathology", "histology", "biopsy", "whole slide", "h&e"), "medical_imaging"),
    (("warehouse", "pick path", "fulfillment center", "inventory robot", "order picking"), "industrial"),
    (("mining", "haul-truck", "haul truck", "vibration telemetry", "ore grade"), "industrial"),
    (("autonomous vehicle", "self-driving", "adas", "v2x", "motion planning", "sensor fusion driving", "hd map"), "industrial"),
    (("lending", "credit risk", "underwriting", "loan default", "mortgage"), "forecasting"),
    (("port crane", "vts", "colreg", "nautical chart"), "maritime"),
    (("computer vision", "object detection", "segmentation", "multi-camera", "visual inspection", "bounding box", "opencv", "yolo", "camera feed", "video analytics"), "computer_vision"),
    (("retail shelf", "planogram", "overhead camera", "store analytics", "sku"), "forecasting"),
)

_WEAK_PHRASE_WORDS = frozenset(
    {
        "aware",
        "based",
        "multi",
        "real",
        "intelligent",
        "route",
        "demand",
        "scheduling",
        "prediction",
        "assessment",
        "coordination",
        "forecasting",
        "business",
        "retail",
        "digital",
        "control",
        "systems",
    }
)

_TOPIC_STOP = frozenset(
    {
        "intelligent",
        "based",
        "real",
        "time",
        "multi",
        "site",
        "using",
        "with",
        "for",
        "from",
        "through",
        "detection",
        "prediction",
        "tracking",
        "monitoring",
        "analysis",
        "analytics",
        "system",
        "systems",
        "platform",
        "framework",
    }
)

_CLUSTER_MODIFIERS = (
    "Adaptive",
    "Uncertainty-Calibrated",
    "Runtime-Stable",
    "Infrastructure-Aware",
    "Workflow-Integrated",
    "Distributed",
    "Federated",
    "Failure-Aware",
)

_CLUSTER_SUFFIXES = (
    "Synchronization",
    "Coordination",
    "Recovery",
    "Calibration",
    "Propagation",
    "Modeling",
    "Dynamics",
)

_INTRO_VARIANTS: Tuple[str, ...] = (
    "Field evidence on {topic} shows recurring gaps between benchmark gains and operational coupling.",
    "A systems reading of {topic} reveals that leaderboard progress often outpaces deployment validation.",
    "Across recent work on {topic}, methodological advances rarely travel with infrastructure-realistic stress evidence.",
    "Reviewers of {topic} consistently note strong offline metrics paired with thin synchronization and failover reporting.",
    "The {topic} literature advances modeling depth faster than it documents coordination under real load.",
)


def _topic_seed(topic: str) -> int:
    return int(hashlib.sha256(topic.encode()).hexdigest()[:8], 16)


def _humanize_family(family: str) -> str:
    return " ".join(p.capitalize() for p in family.split("_") if p)


def _topic_profile_from_hints(topic: str) -> str:
    """Strong topic-semantics override when registry routing is shallow."""
    from orion_domain_specialized_agents import topic_term_match

    t = str(topic or "").lower()
    best_profile = ""
    best_score = 0
    for keys, profile in _TOPIC_PROFILE_HINTS:
        score = sum(1 for k in keys if topic_term_match(t, k) or (len(k) > 4 and k in t))
        if score > best_score:
            best_score = score
            best_profile = profile
    return best_profile if best_score >= 1 else ""


def _infer_profile_from_family(family: str) -> str:
    """Derive coarse profile from registry family name — no per-topic hardcoding."""
    low = str(family or "").replace("_", " ").lower()
    rules = (
        (("computer_vision", "vision", "opencv", "detection", "segmentation", "recognition"), "computer_vision"),
        (("medical", "radiology", "pathology", "clinical", "neurology", "veterinary", "oncology", "screening"), "medical_imaging"),
        (("cyber", "security", "malware", "threat", "soc"), "cyber"),
        (("aviation", "airspace", "aircraft", "aerospace", "uav", "atm"), "aviation"),
        (("maritime", "ocean", "marine", "vessel", "port", "harbor", "shipping"), "maritime"),
        (("airport", "baggage", "ground_handling"), "airport_logistics"),
        (("earthquake", "seismic", "disaster", "wildfire", "flood", "rescue"), "disaster"),
        (("weather", "climate", "atmospheric", "hydrology", "precipitation"), "weather"),
        (("forecast", "demand", "retail", "supply_chain", "shelf", "store"), "forecasting"),
        (("mining", "industrial", "manufacturing", "factory", "semiconductor", "robotics", "warehouse", "pharma"), "industrial"),
        (("carbon", "capture", "energy", "grid", "power", "solar", "wind"), "industrial"),
        (("quantum", "qubit", "superconduct"), "industrial"),
        (("archaeolog", "heritage", "lidar"), "industrial"),
        (("agriculture", "viticulture", "vineyard", "canopy stress", "hyperspectral", "crop"), "industrial"),
        (("construction", "helmet", "safety compliance"), "industrial"),
    )
    for keys, profile in rules:
        if any(k in low for k in keys):
            return profile
    return ""


def _resolve_cognition_profile(result: Dict[str, Any]) -> str:
    """Prefer quantum-routed coarse profile over mis-assigned per-family registry labels."""
    domain = result.get("domain_intelligence") or {}
    topic = str(result.get("topic") or "").lower()
    family = str(domain.get("canonical_family") or "").strip()

    hinted = _topic_profile_from_hints(topic)
    if hinted:
        return hinted
    for key in ("immutability_profile", "specialized_agent"):
        prof = str(domain.get(key) or "").strip()
        if prof and prof not in {"general", "unresolved_domain", "multimodal_ai"}:
            return prof
    if family:
        try:
            from config.orion_x_domain_registrations import immutability_profile_for_family

            fam_prof = immutability_profile_for_family(family)
            if fam_prof and fam_prof not in {"general", "unresolved_domain"}:
                return fam_prof
        except ImportError:
            pass
        inferred = _infer_profile_from_family(family)
        if inferred:
            return inferred
    coarse = _coarse_profile(_profile_from_result(result))
    if coarse in {"maritime", "general", "forecasting", "aerial_scheduling"}:
        if any(k in topic for k in ("mammography", "mri", "radiology", "pacs", "dicom", "screening triage", "lesion")):
            return "medical_imaging"
        if any(k in topic for k in ("baggage", "conveyor", "rfid", "bhs", "sortation", "ground handling")):
            return "airport_logistics"
        if "airport" in topic and any(k in topic for k in ("tracking", "luggage", "terminal", "transfer")):
            return "airport_logistics"
        if any(k in topic for k in ("ais", "harbor", "berth", "vessel", "maritime", "shipping")):
            return "maritime"
    if coarse == "general" and family:
        inferred = _infer_profile_from_family(family)
        if inferred:
            return inferred
    return coarse if coarse != "general" else (_infer_profile_from_family(family) or "general")


def build_cognition_context(result: Dict[str, Any]) -> Dict[str, Any]:
    lock = dict(result.get("domain_immutability_lock") or {})
    domain = result.get("domain_intelligence") or {}
    if lock.get("sealed"):
        family = str(lock.get("canonical_family") or domain.get("canonical_family") or "")
        profile = str(lock.get("immutability_profile") or domain.get("immutability_profile") or "")
    else:
        family = str(domain.get("canonical_family") or _profile_from_result(result))
        profile = _resolve_cognition_profile(result)
    agent = family_agent_for(family)
    try:
        from orion_domain_specialized_agents import _DOMAIN_AGENTS, agent_for_profile

        coarse_agent = dict(_DOMAIN_AGENTS.get(profile) or {})
        if not coarse_agent:
            coarse_agent = agent_for_profile(profile)
    except ImportError:
        coarse_agent = {}

    topic_str = str(result.get("topic") or "")

    try:
        from orion_family_agent_registry import FAMILY_AGENT_REGISTRY

        family_first = profile == "general" or (
            family in FAMILY_AGENT_REGISTRY and profile not in {family}
        )
    except ImportError:
        family_first = profile == "general"
    merge_sources = (agent, coarse_agent) if family_first else (coarse_agent, agent)

    def _merge(key: str, *, limit: int = 8) -> List[str]:
        agent_key = "positive" if key == "positives" else key
        seen: List[str] = []
        for source in merge_sources:
            for item in list(source.get(agent_key if agent_key != "positives" else "positive") or ()):
                val = str(item or "").strip()
                if not val:
                    continue
                if key in {"stress", "infrastructure", "benchmarks"} and not _signal_relevant(
                    val, topic_str, {"family": family, "profile": profile}
                ):
                    continue
                if val not in seen:
                    seen.append(val)
                if len(seen) >= limit:
                    return seen
        return seen

    ctx = {
        "topic": str(result.get("topic") or ""),
        "family": family,
        "profile": profile,
        "agent_key": family if family in agent.get("registry_families", ()) else profile,
        "infrastructure": _merge("infrastructure"),
        "benchmarks": _merge("benchmarks"),
        "stress": _merge("stress"),
        "positives": _merge("positive", limit=12),
        "methodology_anchor": str(
            coarse_agent.get("methodology_anchor") or agent.get("methodology_anchor") or ""
        ),
        "ranked_references": list(result.get("ranked_references") or [])[:24],
    }
    from orion_domain_physics_engine import enrich_cognition_context

    return enrich_cognition_context(ctx, topic_str)


def _clean_signal_phrase(text: str) -> str:
    out = _AGENT_BOILERPLATE_RE.sub("", str(text or "")).strip(" ,;-")
    out = re.sub(r"\s+", " ", out).strip()
    if not out or len(out) < 4:
        return ""
    generic = {"clinical", "control", "operations", "phm", "industrial", "clinical control", "airport operations", "retail business", "forecasting"}
    if out.lower() in generic:
        return ""
    words = []
    for word in out.split():
        base = re.sub(r"[^a-z0-9]", "", word.lower())
        if base == "adsb":
            words.append("ADS-B")
        elif base in _ACRONYMS:
            words.append(base.upper())
        else:
            words.append(word.title())
    return " ".join(words)


def _family_tokens(ctx: Dict[str, Any]) -> Set[str]:
    family = str(ctx.get("family") or "").replace("_", " ")
    return set(re.findall(r"[a-z]{4,}", family.lower()))


def _topic_tokens(topic: str) -> Set[str]:
    return set(re.findall(r"[a-z]{4,}", topic.lower())) - _TOPIC_STOP


def _signal_relevant(text: str, topic: str, ctx: Dict[str, Any]) -> bool:
    low = str(text or "").lower()
    if not low or low in _GENERIC_STRESS:
        return False
    fam = _family_tokens(ctx)
    topic_w = _topic_tokens(topic)
    signal_w = set(re.findall(r"[a-z]{4,}", low))
    if signal_w & fam and not (signal_w & topic_w):
        return False
    if any(bad in low for bad in ("intelligence", "analytics", "systems intelligence")):
        return False
    return True


_METRIC_LEAD_RE = re.compile(
    r"^(?:CRPS|MAPE|RMSE|MAE|AUC|ROC|F1|BLEU|mAP|mIoU|NSE|R2|R²)\b",
    re.I,
)


def _is_acceptable_cluster_label(label: str, topic: str = "") -> bool:
    cleaned = _sanitize_cluster_label(label)
    if not cleaned or len(cleaned) < 16:
        return False
    if _METRIC_LEAD_RE.match(cleaned):
        return False
    low = cleaned.lower()
    if re.search(r"\s\d+$", cleaned):
        return False
    if re.search(r"\b(under|during|amid|and|for|with|across)\s*$", low):
        return False
    if any(
        bad in low
        for bad in (
            "delineation intelligence",
            "diagnostic evidence",
            "forecasting intelligence",
            "mission-aligned",
            "mission-driven",
            "signal analysis",
            "operational topology",
        )
    ):
        return False
    operational_markers = (
        "synchronization",
        "coordination",
        "recovery",
        "calibration",
        "propagation",
        "modeling",
        "dynamics",
        "fusion",
        "failover",
        "routing",
        "dispatch",
        "robustness",
        "escalation",
        "containment",
        "harmonization",
        "triage",
    )
    if not any(marker in low for marker in operational_markers):
        return False
    suffix_present = any(suf.lower() in low for suf in _CLUSTER_SUFFIXES)
    if len(cleaned.split()) <= 4 and not suffix_present:
        return False
    if _has_label_repetition(cleaned):
        return False
    if re.search(r"\boperational modeling\b", low) and len(cleaned.split()) <= 4:
        return False
    if re.search(r"\bretail business\b", low) and "retail" not in (topic or "").lower():
        return False
    try:
        from config.orion_x_master_orchestration import is_forbidden_cluster_label

        if is_forbidden_cluster_label(cleaned):
            return False
    except ImportError:
        pass
    return True


def _polish_cluster_label(label: str) -> str:
    """Remove duplicate tokens and awkward repeated phrases."""
    text = re.sub(r"\s+", " ", str(label or "")).strip()
    if not text:
        return ""
    words = text.split()
    polished: List[str] = []
    seen: Set[str] = set()
    for word in words:
        base = re.sub(r"[^a-z0-9]", "", word.lower())
        if base == "adsb":
            word = "ADS-B"
            base = "ads-b"
        elif base in _ACRONYMS:
            word = base.upper()
        if base and len(base) >= 4 and base in seen:
            continue
        if base and len(base) >= 4:
            seen.add(base)
        polished.append(word)
    out = " ".join(polished)
    out = re.sub(r"\s+And\s+", " and ", out)
    out = re.sub(r"\b(\w+(?:-\w+)?)\s+(?:with|and|for)\s+\1\b", r"\1", out, flags=re.I)
    out = re.sub(r"\b(Forecasting|Scheduling|Business|Control)\s+\1\b", r"\1", out, flags=re.I)
    return re.sub(r"\s+", " ", out).strip(" ,-")


def _has_label_repetition(label: str) -> bool:
    tokens = [t for t in re.findall(r"[a-z]{4,}", label.lower()) if t not in _TOPIC_STOP]
    counts: Dict[str, int] = {}
    for tok in tokens:
        counts[tok] = counts.get(tok, 0) + 1
    repeats = [tok for tok, n in counts.items() if n >= 2 and tok not in _WEAK_PHRASE_WORDS]
    return len(repeats) >= 2 or any(n >= 3 for n in counts.values())


def _score_topic_phrase(phrase: str) -> float:
    words = phrase.lower().split()
    if not words:
        return -5.0
    score = min(len(phrase) / 12.0, 4.0)
    if words[0] in _WEAK_PHRASE_WORDS:
        score -= 2.5
    if words[-1] in _WEAK_PHRASE_WORDS:
        score -= 2.0
    if len(words) == 2 and all(w in _WEAK_PHRASE_WORDS for w in words):
        score -= 3.0
    return score


def _topic_operational_phrases(topic: str, *, limit: int = 6) -> List[str]:
    words = [
        w
        for w in re.findall(r"[A-Za-z]{3,}", topic)
        if w.lower() not in _TOPIC_STOP
        and w.lower() not in {"and", "the", "for", "with", "under", "during", "over", "from"}
    ]
    phrases: List[str] = []
    for n in (3, 2):
        for i in range(max(0, len(words) - n + 1)):
            chunk = " ".join(words[i : i + n])
            if len(chunk) >= 12 and _score_topic_phrase(chunk) > -1:
                phrases.append(chunk.title())
    if not phrases and words:
        fallback = " ".join(words[: min(3, len(words))]).title()
        if len(fallback) >= 10:
            phrases = [fallback]
    ranked = sorted(dict.fromkeys(phrases), key=_score_topic_phrase, reverse=True)
    return ranked[:limit]


def _compose_domain_signal_clusters(topic: str, ctx: Dict[str, Any], *, limit: int = 6) -> List[str]:
    """Compose cluster labels from topic semantics + domain agent operational signals."""
    seed = _topic_seed(topic + str(ctx.get("family") or "") + str(ctx.get("profile") or ""))
    stress = [
        _clean_signal_phrase(s)
        for s in list(ctx.get("stress") or [])
        if _signal_relevant(s, topic, ctx)
    ]
    stress = [s for s in stress if s][:5]
    if not stress:
        stress = [p for p in _topic_operational_phrases(topic, limit=4)]

    phys_prop = [
        _clean_signal_phrase(str(p))
        for p in list(ctx.get("physics_propagation") or [])[:4]
        if _clean_signal_phrase(str(p))
    ]
    if phys_prop:
        stress = list(dict.fromkeys([*stress, *phys_prop]))[:6]

    infra = [
        _clean_signal_phrase(s)
        for s in list(ctx.get("infrastructure") or [])[:4]
        if _clean_signal_phrase(s) and _signal_relevant(s, topic, ctx)
    ]
    benchmarks = [
        _clean_signal_phrase(s)
        for s in list(ctx.get("benchmarks") or [])[:4]
        if _clean_signal_phrase(s) and _signal_relevant(s, topic, ctx)
    ]
    topic_phrases = _topic_operational_phrases(topic)
    candidates: List[str] = []

    def _add(*parts: str) -> None:
        label = _polish_cluster_label(" ".join(p.strip() for p in parts if p and p.strip()))
        if len(label) >= 16:
            candidates.append(label)

    patterns = (
        lambda st, tp, mod, suf, inf: f"{st} — {tp} {suf}",
        lambda st, tp, mod, suf, inf: f"{mod} {st} During {tp}",
        lambda st, tp, mod, suf, inf: f"{tp} {suf} Under {st}",
        lambda st, tp, mod, suf, inf: f"{inf} {suf} with {st}" if inf else f"{mod} {st} {suf}",
        lambda st, tp, mod, suf, inf: f"{st} and {tp} {suf}" if tp and tp.lower() not in st.lower() else f"{mod} {st} {suf}",
    )

    for i, st in enumerate(stress):
        tp = topic_phrases[i % max(1, len(topic_phrases))] if topic_phrases else ""
        mod = _CLUSTER_MODIFIERS[(seed + i) % len(_CLUSTER_MODIFIERS)]
        suf = _CLUSTER_SUFFIXES[(seed + i) % len(_CLUSTER_SUFFIXES)]
        inf = infra[i % len(infra)] if infra else ""
        builder = patterns[(seed + i) % len(patterns)]
        _add(builder(st, tp, mod, suf, inf))

    for j, bm in enumerate(benchmarks[:3]):
        if _METRIC_LEAD_RE.match(bm.strip()):
            continue
        tp = topic_phrases[(seed + j) % max(1, len(topic_phrases))] if topic_phrases else ""
        suf = _CLUSTER_SUFFIXES[(seed + j + 3) % len(_CLUSTER_SUFFIXES)]
        mod = _CLUSTER_MODIFIERS[(seed + j + 2) % len(_CLUSTER_MODIFIERS)]
        if tp:
            _add(bm, suf, "for", tp)
        _add(mod, bm, suf)

    names: List[str] = []
    used_structures: Set[str] = set()
    for candidate in candidates:
        polished = _polish_cluster_label(candidate)
        if not _is_acceptable_cluster_label(polished, topic):
            continue
        label = _sanitize_cluster_label(polished)
        if not label:
            continue
        structure = " ".join(sorted(set(re.findall(r"[a-z]{5,}", label.lower())))[:4])
        if structure in used_structures:
            continue
        if label.lower() not in {n.lower() for n in names}:
            used_structures.add(structure)
            names.append(label)
        if len(names) >= limit:
            break
    return names


def generate_publication_clusters(
    topic: str,
    ctx: Dict[str, Any],
    *,
    refs: Optional[Sequence[Dict[str, Any]]] = None,
    ontology_lock: Optional[Dict[str, Any]] = None,
    limit: int = 6,
    payload: Optional[Dict[str, Any]] = None,
) -> List[str]:
    """Generate publication cluster names from literature semantics and domain signals."""
    try:
        from orion_domain_immutability_core import frozen_cluster_labels_from_payload

        probe: Dict[str, Any] = dict(payload or {})
        if ontology_lock:
            probe.setdefault("ontology_lock", ontology_lock)
        if ctx.get("cluster_immutability_lock"):
            probe.setdefault("cluster_immutability_lock", ctx.get("cluster_immutability_lock"))
        frozen = frozen_cluster_labels_from_payload(probe)
        if frozen:
            return frozen[:limit]
    except ImportError:
        pass
    ref_list = [dict(r) for r in (refs or []) if isinstance(r, dict)]
    names: List[str] = []

    if ref_list:
        try:
            from semantic_engine.literature_methodology_qipsr import derive_publication_cluster_labels

            lit_names = derive_publication_cluster_labels(
                topic,
                ref_list,
                ontology_lock=ontology_lock,
                limit=limit,
            )
            names = [n for n in (_sanitize_cluster_label(n) for n in lit_names) if _is_acceptable_cluster_label(n, topic)]
        except Exception:
            names = []

    composed = _compose_domain_signal_clusters(topic, ctx, limit=limit)
    if not names:
        names = composed
    elif len(names) < limit:
        names = list(dict.fromkeys([*names, *composed]))[:limit]

    names = [_sanitize_cluster_label(_polish_cluster_label(n)) for n in names]
    names = [n for n in names if n and _is_acceptable_cluster_label(n, topic)][:limit]

    if len(names) < 2:
        try:
            from semantic_engine.literature_methodology_qipsr import _discriminative_keyphrases

            kps = _discriminative_keyphrases([topic], topic, max_terms=4, exclude_topic=False)
            if kps:
                for chunk in kps.split(" · "):
                    label = _sanitize_cluster_label(f"{chunk.title()} {_CLUSTER_SUFFIXES[0]}")
                    if label and _is_acceptable_cluster_label(label, topic) and label not in names:
                        names.append(label)
        except Exception:
            pass

    return names[:limit]


def dynamic_cluster_names_for_payload(payload: Dict[str, Any], *, limit: int = 6) -> List[str]:
    """Single entry point for non-hardcoded cluster names across all domains."""
    topic = str(payload.get("topic") or "").strip()
    if not topic:
        return []

    domain = payload.get("domain_intelligence") or payload.get("domain_intelligence_lock") or {}
    if not domain:
        try:
            from config.orion_x_domain_intelligence import resolve_domain_intelligence

            domain = resolve_domain_intelligence(topic)
        except Exception:
            domain = {}

    ctx = build_cognition_context({**payload, "topic": topic, "domain_intelligence": domain})
    refs = list(payload.get("ranked_references") or payload.get("literature_references") or [])
    ontology_lock = payload.get("ontology_lock") if isinstance(payload.get("ontology_lock"), dict) else None
    return generate_publication_clusters(topic, ctx, refs=refs, ontology_lock=ontology_lock, limit=limit)


def _sanitize_cluster_label(label: str) -> str:
    out = _polish_cluster_label(_scrub_text(str(label or "")))
    out = _FORBIDDEN_CLUSTER.sub("", out).strip(" ,-")
    out = re.sub(r"\s+", " ", out).strip()
    if len(out) < 16:
        return ""
    return out


def critique_single_reference(ref: Dict[str, Any], topic: str, ctx: Dict[str, Any]) -> str:
    try:
        from orion_literature_cognition import (
            extract_methodology_identity,
            extract_paper_benchmark,
            extract_paper_deployment,
            extract_paper_limitations,
            extract_paper_novelty,
        )

        cluster_names = list(ctx.get("cluster_names") or [])
        title = _clean(str(ref.get("title") or "Untitled study"), limit=120)
        venue = _clean(str(ref.get("venue") or ""), limit=80)
        year = str(ref.get("year") or ref.get("publication_year") or "").strip()
        header = f"**{title}**" + (f" ({venue}, {year})" if venue or year else "")
        methodology = extract_methodology_identity(ref, topic, cluster_names=cluster_names)
        benchmark = extract_paper_benchmark(ref, topic, ctx)
        novelty = extract_paper_novelty(ref, topic, ctx)
        limitations = extract_paper_limitations(ref, topic, ctx)
        deployment = extract_paper_deployment(ref, topic, ctx)
        lim = limitations[0] if limitations else ""
        return _clean(
            f"{header} Methodology line: {methodology}. Evaluation centers on {benchmark}. "
            f"{novelty} {lim} {deployment}",
            limit=900,
        )
    except ImportError:
        pass
    title = _clean(str(ref.get("title") or "Untitled study"), limit=120)
    venue = _clean(str(ref.get("venue") or ""), limit=80)
    year = str(ref.get("year") or ref.get("publication_year") or "").strip()
    metrics = ", ".join(str(m) for m in list(ref.get("reported_metrics") or [])[:3])
    infra = list(ctx.get("infrastructure") or [])[:2]
    profile = ctx.get("profile")

    novelty_axes = {
        "aviation": "trajectory–runway coupling or weather-aware rerouting",
        "industrial": "cross-camera temporal fusion or supervisor escalation budgeting",
        "medical_imaging": "multi-site harmonization or reader-workflow latency",
        "cyber": "attack-chain correlation or schema-robust parsing",
        "disaster": "GIS–field fusion or rescue routing under blackout",
        "weather": "nowcast fusion or sensor-grid dropout robustness",
        "airport_logistics": "baggage-routing synchronization or RFID dropout recovery",
        "maritime": "AIS fusion or berth-scheduling under congestion",
    }
    novelty = novelty_axes.get(str(profile), "operational synchronization or deployment realism")

    parts = [
        f"**{title}**" + (f" ({venue}, {year})" if venue or year else "") + ".",
        f"Core contribution: addresses a slice of {topic} with emphasis on reported accuracy; operational problem framing is "
        f"{'clear' if venue else 'partially specified'}.",
        f"Novelty assessment: strongest when {novelty} is explicit; weaker when evaluation stays on curated offline splits.",
        "Scientific limitations: generalization under distribution shift, uncertainty calibration, and rare-regime behavior "
        "are often under-specified relative to headline metrics.",
        f"Deployment limitations: infrastructure assumptions ({'; '.join(infra) or 'edge/cloud partitioning'}) "
        "and measured latency under load are frequently absent.",
        f"Evaluation weaknesses: metrics ({metrics or 'standard accuracy scores'}) may not capture coordination robustness, "
        "failover behavior, or human-in-the-loop escalation.",
        "Reproducibility: seeds, preprocessing, and site-calibration details are inconsistently disclosed.",
        "Operational gaps: synchronization fragility and workflow integration limits reduce translational confidence.",
    ]
    return " ".join(parts)


def build_reviewer_literature_synthesis(
    topic: str,
    ctx: Dict[str, Any],
    cluster_names: Sequence[str],
    refs: Sequence[Dict[str, Any]],
) -> str:
    clusters = ", ".join(list(cluster_names)[:4]) if cluster_names else "domain-native methodological ecosystems"
    intro_idx = _topic_seed(topic) % len(_INTRO_VARIANTS)
    intro = _INTRO_VARIANTS[intro_idx].format(topic=topic)

    profile = str(ctx.get("profile"))
    ecosystem = {
        "aviation": (
            "Most studies optimize tensor forecasting while under-modeling multi-airport broker failover, "
            "controller workload escalation, and calibrated delay-risk under rerouting cascades."
        ),
        "industrial": (
            "Detection benchmarks dominate, yet cross-camera clock drift, edge GPU throttling, and supervisor "
            "false-alarm budgets across shifts remain thinly validated."
        ),
        "medical_imaging": (
            "Single-site AUC gains are common; scanner drift, prevalence shift, and radiologist queue latency "
            "are rarely co-primary endpoints."
        ),
        "cyber": (
            "Channel-wise detection improves, but campaign replay with schema drift and analyst-queue saturation "
            "is seldom the evaluation centerpiece."
        ),
        "airport_logistics": (
            "Tracking accuracy is reported in isolation; conveyor congestion, RFID packet loss, and terminal-transfer "
            "latency seldom appear as co-equal deployment KPIs."
        ),
        "disaster": (
            "Damage classifiers advance while communication-blackout routing and aftershock resource dispatch "
            "receive limited operational stress coverage."
        ),
        "weather": (
            "Nowcast skill scores improve yet roadside sensor dropout and maintenance-dispatch coupling "
            "are underrepresented in stress design."
        ),
    }
    body = ecosystem.get(profile, (
        "Benchmark leaderboard gains outpace reporting of synchronization quality, failover paths, "
        "and human-coordination limits."
    ))

    per_paper: List[str] = []
    literature_clusters = list(ctx.get("literature_clusters") or [])
    papers_per_cluster = int(os.getenv("ORION_LITERATURE_CRITIQUE_PAPERS_PER_CLUSTER", "3"))
    if literature_clusters:
        for cluster in literature_clusters[:6]:
            label = str(cluster.get("label") or "").strip()
            cluster_refs = [
                r
                for r in refs
                if str(r.get("cluster_label") or r.get("methodology_family") or "").strip().lower()
                == label.lower()
            ]
            if not cluster_refs:
                titles = {
                    str(p.get("title") or "").strip().lower()
                    for p in (cluster.get("papers") or [])
                    if isinstance(p, dict)
                }
                cluster_refs = [
                    r for r in refs if str(r.get("title") or "").strip().lower() in titles
                ]
            for ref in cluster_refs[:papers_per_cluster]:
                if isinstance(ref, dict) and ref.get("title"):
                    note = critique_single_reference(ref, topic, ctx)
                    if note:
                        per_paper.append(f"[{label}] {note}")
    else:
        for ref in list(refs)[:12]:
            if isinstance(ref, dict) and ref.get("title"):
                per_paper.append(critique_single_reference(ref, topic, ctx))

    synthesis = f"{intro} The literature clusters around {clusters}. {body}"
    if per_paper:
        synthesis += " Paper-level reviewer notes: " + " ".join(per_paper[:8])
    return _vary_prose(_clean(synthesis, limit=2400), topic)


def build_cognition_methodology(topic: str, ctx: Dict[str, Any], constraints: str) -> str:
    profile = str(ctx.get("profile"))
    infra = "; ".join(list(ctx.get("infrastructure") or [])[:3]) or "domain-native telemetry buses"
    c = _clean(constraints, limit=140) or "latency, synchronization, and coordination envelopes"

    lifecycle: Dict[str, List[str]] = {
        "aviation": [
            "Ingest ADS-B, runway-state, and weather-front streams with sector-aligned timestamps.",
            "Materialize spatiotemporal congestion graphs coupling en-route propagation with terminal occupancy.",
            "Train uncertainty-aware predictors with calibrated delay and queue-risk targets.",
            "Validate under rerouting cascades, radar gaps, and multi-airport broker overload.",
            "Release behind controller-facing APIs with version-pinned rollback and drift monitors.",
        ],
        "airport_logistics": [
            "Fuse RFID scans, conveyor state, and terminal-transfer events with sub-second alignment.",
            "Build baggage-routing graphs linking passenger itineraries to sortation lanes.",
            "Train misroute and loss predictors with transfer-latency calibration.",
            "Stress-test RFID dropout, peak-terminal congestion, and conveyor-routing failure.",
            "Deploy to ground-operations consoles with passenger-service recovery audit trails.",
        ],
        "industrial": [
            "Calibrate multi-camera extrinsics and synchronize frame clocks across hazard zones.",
            "Run edge vision models with occlusion-aware temporal fusion and line-specific calibration.",
            "Escalate through supervisor workflows with false-alarm budgeting.",
            "Stress-test lighting shifts, camera dropout, and edge compute throttling.",
            "Release with site calibration packs and OSHA-auditable event logs.",
        ],
        "medical_imaging": [
            "Harmonize acquisition protocols and intensity normalization across screening sites.",
            "Train lesion detectors with prevalence-aware calibration and reader-uncertainty targets.",
            "Integrate into PACS worklists with clinician override capture.",
            "Validate on multi-site holdouts with scanner-shift perturbation suites.",
            "Release under hospital IT governance with latency-bounded inference.",
        ],
        "cyber": [
            "Normalize EDR, identity, and flow telemetry into unified attack-progression schemas.",
            "Correlate MITRE-aligned chains with uncertainty-aware alert prioritization.",
            "Route high-confidence chains to analyst triage within sub-minute budgets.",
            "Validate under schema drift and sustained campaign load.",
            "Deploy with SIEM/XDR playbooks and containment audit trails.",
        ],
        "disaster": [
            "Fuse seismic, InSAR, aerial imagery, and field-sensor feeds into a damage mesh.",
            "Prioritize rescue corridors and shelter capacity under blackout scenarios.",
            "Model aftershock propagation with uncertainty-aware resource routing.",
            "Stress-test sensor dropout and cascading infrastructure failure.",
            "Deploy with GIS-linked coordination hubs and rollback-safe versioning.",
        ],
        "weather": [
            "Ingest radar, NWP, and roadside sensor grids with horizon-aware sync.",
            "Fuse precipitation, visibility, and road-condition features for nowcast serving.",
            "Calibrate hazard propagation for blizzard, icing, and radar-degradation regimes.",
            "Validate lead-time stability under sensor-grid dropout.",
            "Release to transport-operations dashboards with seasonal drift monitors.",
        ],
    }
    steps = lifecycle.get(profile)
    if not steps:
        try:
            from orion_domain_specialized_agents import methodology_steps

            steps = methodology_steps(profile, topic)
        except ImportError:
            steps = []
    if not steps:
        try:
            from orion_domain_physics_engine import compose_physics, compose_infra

            phys = compose_physics(ctx, topic)
            hw = compose_infra(ctx, topic)
            prop = list(phys.get("propagation") or ("field propagation dynamics",))[0]
            steps = [
                f"Instrument {hw.get('telemetry', 'telemetry buses')} with explicit timestamp alignment and {hw.get('broker', 'stream partitioning')}.",
                f"Model {prop} as the primary state-evolution target—not offline feature tensors alone.",
                "Engineer degraded-mode failover and packet-loss recovery before inference release.",
                "Validate equilibrium recovery transients under partial infrastructure failure.",
                "Release with operator escalation loops and runtime adaptation monitors.",
            ]
        except ImportError:
            steps = [
                f"Instrument operational telemetry for {topic} with explicit synchronization metadata.",
                "Align multi-site streams under declared latency and failover envelopes.",
                "Train models on field-native labels tied to deployment KPIs.",
                "Evaluate under infrastructure overload and coordination failure—not IID holdouts alone.",
                "Harden runtime adaptation before production rollout.",
            ]
    lines = [f"Systems methodology for {topic}:"]
    for i, step in enumerate(steps, 1):
        lines.append(f"{i}. {step}")
    lines.append(f"Engineering constraints: {c}.")
    return _vary_prose("\n".join(lines), topic)


def build_cognition_deployment(topic: str, ctx: Dict[str, Any]) -> str:
    try:
        from orion_domain_physics_engine import compose_infra

        hw = compose_infra(ctx, topic)
    except ImportError:
        hw = {}
    broker = hw.get("broker") or (list(ctx.get("infrastructure") or [])[:1] or ["partitioned stream brokers"])[0]
    profile = str(ctx.get("profile"))
    text = (
        f"Production topology for {topic} anchors on {broker}. "
        f"Stream buffers absorb burst load; {hw.get('scheduler', 'inference schedulers')} enforce measured latency budgets; "
        f"{hw.get('queue', 'replay queues')} reconstruct late events; {hw.get('failover', 'failover paths')} preserve service when "
        f"brokers or edge nodes saturate. {hw.get('consensus', 'Consensus coordination')} synchronizes distributed state; "
        f"{hw.get('packet_loss', 'packet-loss recovery')} prevents silent graph corruption. "
        "Human escalation loops remain in the critical path for audit—not optional post-processing."
    )
    if profile == "aviation":
        text += " Regional ATM centers and airport-edge nodes partition training from sub-minute control-room inference."
    elif profile == "airport_logistics":
        text += " Sortation-lane gateways and terminal telemetry buses must survive peak-transfer saturation."
    elif profile == "medical_imaging":
        text += " DICOM gateways and hospital GPU clusters integrate with PACS/RIS release gates."
    return _vary_prose(_clean(text, limit=900), topic)


def build_cognition_benchmarks(topic: str, ctx: Dict[str, Any]) -> str:
    metrics = ", ".join(list(ctx.get("benchmarks") or [])[:6])
    profile = str(ctx.get("profile"))
    operational = (
        "Report coordination robustness, synchronization quality, failover resilience, uncertainty calibration, "
        "and human-system latency—not offline accuracy alone."
    )
    if profile == "aviation":
        operational = "Include rerouting latency, calibrated delay intervals, runway throughput stability, and broker failover behavior."
    elif profile == "airport_logistics":
        operational = "Include baggage tracking accuracy, transfer latency, loss-prediction recall, and conveyor-routing consistency under RFID dropout."
    elif profile == "medical_imaging":
        operational = "Include sensitivity at fixed specificity, calibration error, reader-workflow latency, and multi-site scanner drift."
    elif profile == "cyber":
        operational = "Include time-to-triage, containment delay, alert precision under volume stress, and campaign replay fidelity."
    text = f"Benchmark design for {topic}: {operational} Primary metrics: {metrics or 'domain-native operational KPIs'}."
    return _vary_prose(_clean(text, limit=820), topic)


def build_cognition_stress(topic: str, ctx: Dict[str, Any]) -> str:
    profile = str(ctx.get("profile") or "general")
    modes = ", ".join(list(ctx.get("stress") or ctx.get("stress_native") or [])[:6])
    try:
        from orion_domain_systems_cognition import build_failure_stress, SystemsDocumentMemory

        mem = SystemsDocumentMemory(topic=topic, profile=profile)
        return build_failure_stress(topic, ctx, mem)
    except ImportError:
        pass
    try:
        from orion_domain_specialized_agents import stress_prose

        native = stress_prose(profile, topic)
        if native:
            return _vary_prose(_clean(native, limit=780), topic)
    except ImportError:
        pass
    text = (
        f"Stress protocols for {topic} must exercise {modes or 'profile-native failure modes'}: "
        "cascading operational failures, broker overload, telemetry corruption, synchronization instability, "
        "nonlinear degradation, failover instability, and recovery equilibrium dynamics under human escalation load."
    )
    return _vary_prose(_clean(text, limit=780), topic)


def _vary_prose(text: str, topic: str) -> str:
    """Reduce repetitive cadence; scrub orchestration-visible terms."""
    out = _FORBIDDEN_CADENCE.sub("", text)
    out = re.sub(r"\s+", " ", out).strip()
    out = re.sub(r"\bCurrent systems\b", "Prior deployments", out, count=1)
    out = re.sub(r"\bDeployment constrained by\b", "Field rollout is bounded by", out, count=1)
    return out


def purge_visible_orchestration(result: Dict[str, Any]) -> Dict[str, Any]:
    keys = (
        "plan",
        "deployment_realism_narrative",
        "dataset_benchmark_narrative",
        "literature_review_narrative",
        "stress_testing_narrative",
        "reproducibility_narrative",
        "novelty",
        "executive_summary",
        "final_report",
        "research_proposal_markdown",
        "operational_risk_narrative",
        "gap_dossier",
    )
    out = dict(result)
    for key in keys:
        val = out.get(key)
        if isinstance(val, str) and val:
            if key == "plan":
                cleaned = "\n".join(
                    _vary_prose(ln, str(out.get("topic") or "")) if ln.strip() else ln
                    for ln in _scrub_text_preserve_lines(val).split("\n")
                )
            else:
                cleaned = _vary_prose(_scrub_text(val), str(out.get("topic") or ""))
            if cleaned:
                out[key] = cleaned
    for artifact_key in (
        "_domain_immutability_audit",
        "_domain_consistency_validation",
        "orchestration_diagnostics",
        "validator_trace",
        "execution_gate",
    ):
        out.pop(artifact_key, None)
    return out


def apply_scientific_cognition(result: Dict[str, Any]) -> Dict[str, Any]:
    """Apply reviewer-grade domain-native synthesis across downstream narrative fields."""
    out = dict(result)
    ctx = build_cognition_context(out)
    topic = ctx["topic"]
    constraints = str(out.get("constraints") or "")
    refs = list(out.get("ranked_references") or [])
    try:
        from evidence_intelligence import enrich_references_batch

        refs = enrich_references_batch(refs, topic)
        out["ranked_references"] = refs
    except Exception:
        pass

    try:
        from config.pipeline_performance import literature_max_clusters

        cluster_limit = literature_max_clusters(len(refs))
    except ImportError:
        cluster_limit = int(os.getenv("ORION_LITERATURE_MAX_CLUSTERS", "6"))

    clusters = generate_publication_clusters(
        topic,
        ctx,
        refs=refs,
        ontology_lock=out.get("ontology_lock") if isinstance(out.get("ontology_lock"), dict) else None,
        limit=cluster_limit,
    )
    existing = list(out.get("cluster_names") or [])
    merged_clusters = list(
        dict.fromkeys([*clusters, *[_sanitize_cluster_label(c) for c in existing if c]])
    )[:cluster_limit]
    merged_clusters = [c for c in merged_clusters if c]
    out["cluster_names"] = merged_clusters or clusters
    ctx["cluster_names"] = out["cluster_names"]

    try:
        from orion_literature_cognition import bind_literature_clusters_to_payload

        out = bind_literature_clusters_to_payload(out, topic=topic)
        ctx["cluster_names"] = list(out.get("cluster_names") or out["cluster_names"])
        ctx["literature_clusters"] = list(out.get("literature_clusters") or [])
    except ImportError:
        pass

    out["plan"] = build_cognition_methodology(topic, ctx, constraints)
    out["deployment_realism_narrative"] = build_cognition_deployment(topic, ctx)
    out["dataset_benchmark_narrative"] = build_cognition_benchmarks(topic, ctx)
    out["stress_testing_narrative"] = build_cognition_stress(topic, ctx)
    out["literature_review_narrative"] = build_reviewer_literature_synthesis(
        topic, ctx, out["cluster_names"], refs
    )

    blueprint = dict(out.get("methodology_blueprint") or {})
    if out.get("plan"):
        blueprint["methodology_narrative"] = _clean_preserving_lines(str(out["plan"]), limit=3200)
        blueprint["plan_context"] = blueprint["methodology_narrative"]
    out["methodology_blueprint"] = blueprint

    landscape = dict(out.get("literature_landscape") or {})
    landscape["dominant_methodologies"] = out["cluster_names"][:cluster_limit]
    landscape["literature_consensus"] = _clean(out["literature_review_narrative"], limit=600)
    out["literature_landscape"] = landscape

    if not out.get("literature_clusters"):
        bundle = dict(out.get("methodology_bundle") or {})
        if out.get("cluster_names") and not bundle.get("clusters"):
            bundle["clusters"] = [
                {"label": n, "count": sum(1 for r in refs if str(r.get("cluster_label") or "").lower() == n.lower())}
                for n in out["cluster_names"][:cluster_limit]
            ]
            out["methodology_bundle"] = bundle

    out["_scientific_cognition"] = {
        "family": ctx["family"],
        "profile": ctx["profile"],
        "cluster_count": len(out["cluster_names"]),
        "reviewer_grade": True,
    }

    out = purge_visible_orchestration(out)

    from orion_domain_systems_cognition import apply_domain_systems_synthesis

    return apply_domain_systems_synthesis(out, ctx)
