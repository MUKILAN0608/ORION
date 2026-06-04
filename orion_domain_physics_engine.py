"""
Dynamic domain-physics and hardware-infra composition for all registry families.

Extends coarse profile templates with family-specific stress, infrastructure,
benchmark, and topic semantics so niche domains (hepatology, semiconductor, etc.)
receive native physics—not forecasting fallbacks alone.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Sequence, Tuple

BASE_DOMAIN_PHYSICS: Dict[str, Dict[str, Tuple[str, ...]]] = {
    "aviation": {
        "propagation": (
            "traffic-wave propagation along arrival fixes",
            "runway occupancy diffusion into ground queues",
            "congestion spillback across connected sectors",
            "weather-front boundary perturbation of en-route flows",
        ),
        "equilibrium": (
            "unstable delay equilibria during reroute storms",
            "nonlinear saturation at runway acceptance thresholds",
            "coupled metroplex delay recovery transients",
        ),
    },
    "airport_logistics": {
        "propagation": (
            "baggage-flow congestion waves through sortation graphs",
            "RFID dropout-induced misroute diffusion",
            "terminal-transfer queue spillback",
        ),
        "equilibrium": (
            "peak-transfer saturation equilibria",
            "passenger–luggage linkage recovery transients",
        ),
    },
    "industrial": {
        "propagation": (
            "hazard-zone occlusion propagation across camera graphs",
            "line-stop shock propagation through interlocked cells",
            "false-alarm surge diffusion to supervisor queues",
        ),
        "equilibrium": (
            "shift-long alert-rate equilibria",
            "edge-GPU throttling recovery dynamics",
        ),
    },
    "medical_imaging": {
        "propagation": (
            "prevalence-shift effects through screening queues",
            "scanner-drift error diffusion across sites",
            "reader-fatigue escalation through worklist depth",
        ),
        "equilibrium": (
            "worklist saturation equilibria",
            "multi-site harmonization recovery transients",
        ),
    },
    "cyber": {
        "propagation": (
            "lateral-movement wave propagation across identity graphs",
            "alert-volume shock diffusion into SOC queues",
            "schema-drift parser failure cascades",
        ),
        "equilibrium": (
            "analyst-queue saturation equilibria",
            "containment-delay recovery under campaign load",
        ),
    },
    "disaster": {
        "propagation": (
            "seismic damage-wave propagation through infrastructure meshes",
            "aftershock resource-demand diffusion",
            "communication-blackout corridor collapse",
        ),
        "equilibrium": (
            "rescue-routing bottleneck equilibria",
            "GIS–field-sensor fusion recovery transients",
        ),
    },
    "weather": {
        "propagation": (
            "precipitation-band propagation across sensor grids",
            "visibility-collapse diffusion along maintenance corridors",
            "black-ice emergence on heterogeneous road segments",
        ),
        "equilibrium": (
            "nowcast lead-time degradation equilibria",
            "radar-degradation recovery transients",
        ),
    },
    "maritime": {
        "propagation": (
            "AIS dropout-induced route-deviation diffusion",
            "harbor-berth congestion spillback",
            "sea-state perturbation of VTS acceptance rates",
        ),
        "equilibrium": (
            "lane-congestion saturation equilibria",
            "port-crane turnaround recovery transients",
        ),
    },
    "forecasting": {
        "propagation": (
            "promotional-lift shock propagation through demand hierarchies",
            "regime-shift error diffusion across horizons",
            "cold-start segment instability waves",
        ),
        "equilibrium": (
            "seasonal calibration equilibria",
            "multi-echelon inventory–forecast coupling transients",
        ),
    },
    "computer_vision": {
        "propagation": (
            "occlusion cascade diffusion across multi-camera inference graphs",
            "lighting-shift error propagation through calibration manifolds",
            "motion-blur burst shock through frame-synchronization pipelines",
            "camera-dropout misalignment waves across edge GPU clusters",
        ),
        "equilibrium": (
            "inference-latency saturation equilibria under burst frame load",
            "domain-shift calibration recovery transients across sites",
        ),
    },
}

BASE_INFRA_HARDWARE: Dict[str, Dict[str, str]] = {
    "aviation": {
        "broker": "regional ADS-B stream brokers with partition replay and retention windows",
        "telemetry": "sub-second ADS-B packet alignment with NTP-disciplined clock skew correction",
        "queue": "sector queue replay buffers for late-arriving radar updates",
        "scheduler": "controller-facing inference schedulers with priority tiers for reroute events",
        "failover": "active–standby broker pairs with automatic partition handoff",
        "packet_loss": "gap-fill interpolation for ADS-B dropout bursts before graph materialization",
        "consensus": "multi-airport occupancy consensus via regional coordination brokers",
        "edge": "airport-edge arbitration between cloud-trained models and on-prem control-room inference",
    },
    "airport_logistics": {
        "broker": "terminal baggage event brokers with RFID and conveyor topic partitions",
        "telemetry": "RFID scan packets timestamped to conveyor encoder ticks",
        "queue": "sortation-lane replay queues for misroute recovery",
        "scheduler": "ground-operations inference schedulers bound to transfer-latency SLOs",
        "failover": "redundant BHS gateway pairs with lane-level failover",
        "packet_loss": "RFID dropout handling via conveyor-state inference and passenger-linkage priors",
        "consensus": "terminal-transfer consensus across baggage routing graphs",
        "edge": "sortation-lane edge arbitration under peak-transfer saturation",
    },
    "industrial": {
        "broker": "shop-floor video ingest brokers with per-line VLAN isolation",
        "telemetry": "frame-clock synchronization with PTP-aligned camera timestamps",
        "queue": "alert replay queues for supervisor escalation audit",
        "scheduler": "edge GPU schedulers with line-priority inference tiers",
        "failover": "secondary edge nodes with hot-standby model shards",
        "packet_loss": "camera dropout compensation via adjacent-view temporal fusion",
        "consensus": "cross-camera hazard consensus before line-stop interlocks",
        "edge": "line-edge arbitration between detection models and safety interlock PLCs",
    },
    "medical_imaging": {
        "broker": "DICOM gateway brokers with site-partitioned study streams",
        "telemetry": "acquisition metadata packets aligned to PACS worklist events",
        "queue": "screening worklist replay for reader-fatigue studies",
        "scheduler": "hospital GPU schedulers with latency-bounded triage tiers",
        "failover": "regional inference cluster failover with read-only degraded mode",
        "packet_loss": "DICOM retransmit handling and partial-series harmonization",
        "consensus": "multi-site intensity harmonization consensus before inference release",
        "edge": "DICOM gateway arbitration between batch harmonization and near-real-time triage",
    },
    "computer_vision": {
        "broker": "multi-camera frame brokers with per-view topic partitions and retention replay",
        "telemetry": "PTP-synchronized frame packets with exposure and calibration metadata",
        "queue": "frame replay queues for occlusion and dropout audit reconstruction",
        "scheduler": "edge GPU inference schedulers with per-camera priority tiers",
        "failover": "active–standby vision gateway pairs with model shard handoff",
        "packet_loss": "camera dropout compensation via adjacent-view temporal fusion",
        "consensus": "cross-camera detection consensus before downstream actuation",
        "edge": "line-edge arbitration between cloud-trained weights and on-prem inference releases",
    },
    "cyber": {
        "broker": "SIEM telemetry brokers with tenant-isolated partitions",
        "telemetry": "schema-versioned EDR and flow packet normalization",
        "queue": "analyst triage replay queues for campaign reconstruction",
        "scheduler": "correlation-engine schedulers prioritizing attack-chain completeness",
        "failover": "regional correlation shard failover with parser hot-swap",
        "packet_loss": "late-arriving log backfill with chain-integrity tagging",
        "consensus": "cross-telemetry attack-chain consensus before containment playbooks",
        "edge": "tenant-edge arbitration between cloud analytics and on-prem containment hooks",
    },
    "disaster": {
        "broker": "GIS and field-sensor fusion brokers with damage-mesh partitions",
        "telemetry": "seismic and InSAR packet alignment to field-assessment timestamps",
        "queue": "rescue-corridor replay queues under communication blackout",
        "scheduler": "resource-dispatch schedulers with aftershock-priority tiers",
        "failover": "coordination-hub failover with offline GIS cache",
        "packet_loss": "field-sensor dropout inference from aerial and satellite priors",
        "consensus": "multi-agency corridor consensus before resource commitment",
        "edge": "field-gateway arbitration between cloud damage models and local dispatch consoles",
    },
    "weather": {
        "broker": "radar and roadside sensor stream brokers with horizon partitions",
        "telemetry": "NWP blend packets aligned to roadside probe cadence",
        "queue": "nowcast replay buffers for maintenance-dispatch validation",
        "scheduler": "transport-operations schedulers with visibility-priority tiers",
        "failover": "regional nowcast node failover with radar-degradation fallback",
        "packet_loss": "sensor-grid dropout fill from NWP and adjacent-probe interpolation",
        "consensus": "multi-source nowcast consensus before dispatch escalation",
        "edge": "roadside-edge arbitration between cloud NWP and local hazard serving",
    },
    "maritime": {
        "broker": "AIS and port-state brokers with lane-partitioned topics",
        "telemetry": "AIS position packets aligned to berth-schedule events",
        "queue": "VTS alert replay queues for route-deviation reconstruction",
        "scheduler": "harbor scheduling schedulers with berth-turnaround SLOs",
        "failover": "VTS gateway failover with coastal AIS cache",
        "packet_loss": "AIS gap handling via radar and port-state priors",
        "consensus": "berth-allocation consensus across crane and vessel agents",
        "edge": "harbor-edge arbitration between cloud route models and VTS consoles",
    },
    "forecasting": {
        "broker": "demand feature brokers with horizon-partitioned streams",
        "telemetry": "promotional-event packets aligned to inventory echelon updates",
        "queue": "forecast replay queues for regime-shift backtesting",
        "scheduler": "horizon routers with cold-start segment priority tiers",
        "failover": "feature-store failover with lagged-feature degraded mode",
        "packet_loss": "late sales-ticket backfill with echelon reconciliation",
        "consensus": "multi-echelon forecast consensus before replenishment commits",
        "edge": "store-edge arbitration between central forecasts and local override policies",
    },
}

BASE_TRADEOFFS: Dict[str, Tuple[str, ...]] = {
    "aviation": (
        "sub-minute rerouting latency versus delay-risk calibration stability",
        "sector throughput versus weather-front robustness",
        "broker fan-out scalability versus ADS-B synchronization fidelity",
        "compute budget versus multi-airport consensus depth",
    ),
    "airport_logistics": (
        "transfer-latency budgets versus loss-prediction recall under RFID dropout",
        "sortation throughput versus misroute recovery depth",
        "edge inference cost versus peak-terminal saturation resilience",
    ),
    "industrial": (
        "detection sensitivity versus supervisor false-alarm budgets",
        "edge latency versus cross-camera fusion depth",
        "line uptime versus hazard containment aggressiveness",
    ),
    "medical_imaging": (
        "screening throughput versus reader-workflow latency",
        "sensitivity versus multi-site calibration stability",
        "GPU cost versus scanner-drift robustness",
    ),
    "computer_vision": (
        "detection recall versus edge inference latency",
        "multi-camera fusion depth versus frame-synchronization overhead",
        "calibration stability versus domain-shift robustness",
        "model capacity versus GPU memory on edge clusters",
    ),
    "cyber": (
        "alert precision versus analyst triage throughput",
        "containment speed versus chain-reconstruction completeness",
        "parser freshness versus schema-drift tolerance",
    ),
    "disaster": (
        "rescue-corridor optimism versus aftershock robustness",
        "GIS fusion depth versus field-latency under blackout",
        "resource dispatch speed versus corridor consensus quality",
    ),
    "weather": (
        "nowcast lead time versus roadside sensor fidelity",
        "maintenance dispatch speed versus visibility-collapse safety margins",
        "NWP blend depth versus edge serving latency",
    ),
    "maritime": (
        "berth throughput versus sea-state route robustness",
        "AIS fusion latency versus lane-congestion prediction stability",
        "crane scheduling optimism versus turnaround variance",
    ),
    "forecasting": (
        "horizon accuracy versus cold-start segment stability",
        "promotional-lift responsiveness versus seasonal calibration",
        "inventory coupling depth versus compute budget",
    ),
}

_DOMAIN_PHYSICS = BASE_DOMAIN_PHYSICS
_INFRA_HARDWARE = BASE_INFRA_HARDWARE
_TRADEOFFS = BASE_TRADEOFFS

_PROFILE_REGISTRY_FAMILY: Dict[str, str] = {
    "aviation": "aviation_intelligence",
    "industrial": "industrial_phm",
    "cyber": "cybersecurity",
    "medical_imaging": "medical_imaging",
    "computer_vision": "computer_vision",
    "forecasting": "forecasting",
    "airport_logistics": "airport_operations",
    "disaster": "construction_infrastructure",
    "weather": "forecasting",
    "maritime": "ocean_marine",
}

_PROFILE_STRESS_PROPAGATION: Dict[str, str] = {
    "aviation": "{stress} perturbation along arrival-fix traffic waves",
    "airport_logistics": "{stress} diffusion through sortation and transfer graphs",
    "industrial": "{stress} shock propagation through interlocked production cells",
    "medical_imaging": "{stress} error diffusion across screening and review queues",
    "computer_vision": "{stress} wave diffusion across multi-camera inference graphs",
    "cyber": "{stress} cascade diffusion through identity and telemetry graphs",
    "disaster": "{stress} propagation through infrastructure and rescue meshes",
    "weather": "{stress} diffusion across sensor grids and dispatch corridors",
    "maritime": "{stress} deviation diffusion through lane and berth graphs",
    "forecasting": "{stress} shock propagation through demand hierarchies",
}

_PROFILE_STRESS_EQUILIBRIUM: Dict[str, str] = {
    "aviation": "{stress} saturation and recovery transients at runway acceptance thresholds",
    "airport_logistics": "{stress} queue saturation equilibria during peak transfer windows",
    "industrial": "{stress} alert-rate equilibria under edge-GPU throttling",
    "medical_imaging": "{stress} worklist saturation and harmonization recovery transients",
    "computer_vision": "{stress} inference-latency equilibria under burst frame load",
    "cyber": "{stress} analyst-queue saturation under campaign-scale load",
    "disaster": "{stress} resource-routing bottleneck equilibria during blackout corridors",
    "weather": "{stress} nowcast degradation equilibria under radar dropout",
    "maritime": "{stress} berth-congestion equilibria under AIS gap recovery",
    "forecasting": "{stress} seasonal calibration equilibria under regime shift",
}

_GENERIC_STRESS = frozenset(
    {
        "distribution shift",
        "synchronization failure",
        "infrastructure overload",
    }
)

_AGENT_BOILERPLATE_RE = re.compile(
    r"(?i)(telemetry synchronization bus|operational inference tier|multi-site coordination fabric|"
    r"operational kpi adherence|calibrated error under shift|rare-regime stability|domain compliance|"
    r"infrastructure overload|synchronization failure)"
)

_TOPIC_STOP = frozenset(
    {
        "intelligent", "based", "real", "time", "multi", "site", "using", "with", "for",
        "detection", "prediction", "tracking", "monitoring", "analysis", "analytics",
        "system", "systems", "platform", "framework",
    }
)


def profile_registry_family(profile: str) -> str:
    return str(_PROFILE_REGISTRY_FAMILY.get(str(profile or "").strip(), "") or "")


def registry_families_for_profile(profile: str) -> Tuple[str, ...]:
    try:
        from orion_domain_specialized_agents import _DOMAIN_AGENTS

        spec = _DOMAIN_AGENTS.get(str(profile or "").strip()) or {}
        return tuple(str(f) for f in (spec.get("registry_families") or ()) if f)
    except ImportError:
        fam = profile_registry_family(profile)
        return (fam,) if fam else ()


def _humanize_family(family: str) -> str:
    skip = {"ai", "phm", "ml", "iot"}
    return " ".join(p.capitalize() for p in str(family or "").split("_") if p and p not in skip)


def _clean_signal(text: str) -> str:
    out = _AGENT_BOILERPLATE_RE.sub("", str(text or "")).strip(" ,;-")
    out = re.sub(r"\s+", " ", out).strip()
    if not out or len(out) < 4:
        return ""
    if out.lower() in _GENERIC_STRESS:
        return ""
    if any(b in out.lower() for b in ("intelligence", "analytics systems")):
        return ""
    return out.title()


def _topic_phrases(topic: str, *, limit: int = 4) -> List[str]:
    words = [
        w for w in re.findall(r"[A-Za-z]{3,}", topic)
        if w.lower() not in _TOPIC_STOP and w.lower() not in {"and", "the", "under", "during"}
    ]
    phrases: List[str] = []
    for n in (3, 2):
        for i in range(max(0, len(words) - n + 1)):
            chunk = " ".join(words[i : i + n])
            if len(chunk) >= 10:
                phrases.append(chunk.title())
    return list(dict.fromkeys(phrases))[:limit]


def _resolve_compose_profile(ctx: Dict[str, Any]) -> str:
    profile = str(ctx.get("profile") or "").strip()
    if profile and profile not in {"general", "unresolved_domain", "multimodal_ai"}:
        return profile
    family = str(ctx.get("family") or "").strip()
    if family:
        try:
            from config.orion_x_domain_registrations import immutability_profile_for_family

            inferred = immutability_profile_for_family(family)
            if inferred and inferred != "general":
                return inferred
        except ImportError:
            pass
    return profile or "industrial"


def compose_physics(ctx: Dict[str, Any], topic: str) -> Dict[str, Tuple[str, ...]]:
    """Merge profile physics templates with family stress, infra, and topic semantics."""
    profile = _resolve_compose_profile(ctx)
    family = str(ctx.get("family") or "")
    family_label = _humanize_family(family) or profile.replace("_", " ").title()

    base = dict(_DOMAIN_PHYSICS.get(profile) or _DOMAIN_PHYSICS.get("industrial") or {})
    propagation: List[str] = list(base.get("propagation") or ())
    equilibrium: List[str] = list(base.get("equilibrium") or ())

    prop_pattern = _PROFILE_STRESS_PROPAGATION.get(profile) or _PROFILE_STRESS_PROPAGATION["industrial"]
    eq_pattern = _PROFILE_STRESS_EQUILIBRIUM.get(profile) or _PROFILE_STRESS_EQUILIBRIUM["industrial"]

    for raw in list(ctx.get("stress") or [])[:6]:
        s = _clean_signal(str(raw))
        if not s:
            continue
        low = s.lower()
        propagation.append(prop_pattern.format(stress=low))
        equilibrium.append(eq_pattern.format(stress=low))

    for raw in list(ctx.get("infrastructure") or [])[:4]:
        inf = _clean_signal(str(raw))
        if inf:
            propagation.append(f"frame and telemetry spillback through {inf.lower()} under burst load")

    for raw in list(ctx.get("benchmarks") or [])[:3]:
        bm = _clean_signal(str(raw))
        if bm and bm.lower() not in {"mape", "crps", "rmse", "mae", "auc"}:
            equilibrium.append(f"{bm.lower()} stability envelope under regime shift")

    for tp in _topic_phrases(topic, limit=3):
        propagation.append(f"{tp.lower()} coupled dynamics under {profile.replace('_', ' ')} load")

    positives = list(ctx.get("positives") or [])[:3]
    for raw in positives:
        p = _clean_signal(str(raw))
        if p and len(p) >= 8:
            propagation.append(f"{p.lower()} field coupling under operational stress")

    return {
        "propagation": tuple(dict.fromkeys(propagation))[:10],
        "equilibrium": tuple(dict.fromkeys(equilibrium))[:8],
    }


def compose_infra(ctx: Dict[str, Any], topic: str) -> Dict[str, str]:
    """Hardware-authentic infra derived from profile template + family signals."""
    profile = _resolve_compose_profile(ctx)
    family_label = _humanize_family(str(ctx.get("family") or ""))
    hw = dict(_INFRA_HARDWARE.get(profile) or _INFRA_HARDWARE.get("industrial") or {})

    infra_signals = [_clean_signal(str(x)) for x in list(ctx.get("infrastructure") or [])]
    infra_signals = [x for x in infra_signals if x]
    stress_signals = [_clean_signal(str(x)) for x in list(ctx.get("stress") or [])]
    stress_signals = [x for x in stress_signals if x]

    if family_label:
        hw["broker"] = (
            f"{family_label} stream brokers with partitioned telemetry topics, "
            "retention replay, and cross-site failover handoff"
        )
    if infra_signals:
        hw["telemetry"] = f"{infra_signals[0]} packet streams with sequence numbers and clock-skew metadata"
        if len(infra_signals) > 1:
            hw["scheduler"] = f"{infra_signals[1]}-aware distributed inference schedulers with priority tiers"
            hw["consensus"] = f"{infra_signals[1]} state consensus before operator escalation"
    if stress_signals:
        hw["packet_loss"] = (
            f"{stress_signals[0].lower()} dropout handling via backfill queues and degraded-mode inference"
        )
        hw["queue"] = f"{stress_signals[0].lower()} event replay queues for post-incident audit"
    if not hw.get("edge"):
        hw["edge"] = f"{family_label or 'Field'} edge arbitration between cloud training releases and on-prem inference"
    if not hw.get("failover"):
        hw["failover"] = "active–standby gateway pairs with automatic partition handoff"

    return hw


def compose_tradeoffs(ctx: Dict[str, Any], topic: str) -> Tuple[str, ...]:
    profile = _resolve_compose_profile(ctx)
    items: List[str] = list(_TRADEOFFS.get(profile) or _TRADEOFFS.get("industrial") or ())

    benchmarks = [_clean_signal(str(b)) for b in list(ctx.get("benchmarks") or []) if _clean_signal(str(b))]
    if len(benchmarks) >= 2:
        items.append(f"{benchmarks[0].lower()} versus {benchmarks[1].lower()} under sustained operational load")
    if benchmarks:
        items.append(f"compute budget versus {benchmarks[0].lower()} calibration depth")

    stress = [_clean_signal(str(s)) for s in list(ctx.get("stress") or []) if _clean_signal(str(s))]
    if stress:
        items.append(f"throughput versus resilience under {stress[0].lower()}")

    return tuple(dict.fromkeys(items))[:8]


def compose_corpus_gap(profile: str, family: str, topic: str) -> str:
    family_label = _humanize_family(family) or topic[:80]
    gaps = {
        "aviation": "rerouting cascade and runway diffusion stress rarely co-reported with delay calibration",
        "airport_logistics": "RFID packet loss and conveyor spillback seldom co-primary with tracking accuracy",
        "industrial": "supervisor false-alarm budgets and occlusion propagation under-reported",
        "medical_imaging": "scanner drift and reader-fatigue coupling thin in multi-site studies",
        "cyber": "campaign replay with schema drift and queue saturation under-modeled",
        "disaster": "aftershock corridor collapse and blackout routing inconsistently validated",
        "weather": "sensor-grid dropout and dispatch coupling missing from nowcast benchmarks",
        "maritime": "AIS gap recovery and berth spillback rarely joint evaluation targets",
        "forecasting": "regime-shift and promotional-lift propagation absent from horizon benchmarks",
        "computer_vision": "lighting-shift and camera-dropout coupling thin in multi-site visual inspection studies",
    }
    if profile in gaps:
        return gaps[profile]
    family_label = _humanize_family(family) or topic[:80]
    return (
        f"{family_label} field stress, synchronization quality, and deployment KPIs "
        "are inconsistently co-reported with headline benchmark scores"
    )


def score_operational_physics_alignment(
    text: str,
    topic: str,
    *,
    profile: str = "",
    ontology_lock: Optional[Dict[str, Any]] = None,
) -> float:
    """Score whether text reflects domain-native operational physics, not infrastructure abstractions."""
    low = re.sub(r"\s+", " ", str(text or "").lower()).strip()
    if not low:
        return 0.0
    prof = profile
    family = ""
    if ontology_lock and isinstance(ontology_lock, dict):
        di = ontology_lock.get("domain_intelligence") or {}
        prof = prof or str(di.get("immutability_profile") or di.get("specialized_agent") or "")
        family = str(ontology_lock.get("registry_key") or di.get("canonical_family") or "")
    ctx: Dict[str, Any] = {"profile": prof, "family": family}
    phys = compose_physics(ctx, topic)
    terms = list(phys.get("propagation") or ()) + list(phys.get("equilibrium") or ())
    if not terms:
        return 0.30
    hits = 0
    for phrase in terms:
        tokens = [t for t in re.findall(r"[a-z]{5,}", phrase.lower()) if t not in _TOPIC_STOP]
        if tokens and any(tok in low for tok in tokens[:6]):
            hits += 1
    mission_overlap = len(set(re.findall(r"[a-z]{5,}", low)) & set(re.findall(r"[a-z]{5,}", topic.lower())))
    base = hits / max(2.0, len(terms) * 0.40)
    return min(1.0, base + min(0.15, mission_overlap * 0.03))


def enrich_cognition_context(ctx: Dict[str, Any], topic: str) -> Dict[str, Any]:
    """Attach composed physics, infra, and tradeoffs for downstream synthesis and clusters."""
    out = dict(ctx)
    phys = compose_physics(out, topic)
    out["physics_propagation"] = list(phys.get("propagation") or ())
    out["physics_equilibrium"] = list(phys.get("equilibrium") or ())
    out["composed_infra"] = compose_infra(out, topic)
    out["composed_tradeoffs"] = list(compose_tradeoffs(out, topic))
    out["corpus_gap_hint"] = compose_corpus_gap(str(out.get("profile") or ""), str(out.get("family") or ""), topic)
    return out


def _family_topic_anchor_fit(topic: str, family: str) -> bool:
    """True when the family slug carries meaningful tokens present in the mission topic."""
    slug_tokens = [t for t in re.findall(r"[a-z]{4,}", str(family or "").lower()) if t not in _TOPIC_STOP]
    if not slug_tokens:
        return True
    low = str(topic or "").lower()
    return any(token in low for token in slug_tokens)


def resolve_registry_family(topic: str, domain: Dict[str, Any], *, profile: str = "") -> str:
    """Correct shallow registry family when topic semantics and profile disagree."""
    family = str(domain.get("canonical_family") or "").strip().lower()
    prof = profile or str(domain.get("specialized_agent") or domain.get("immutability_profile") or "").strip()

    try:
        from orion_scientific_cognition import _topic_profile_from_hints

        hinted = _topic_profile_from_hints(topic) or prof
    except ImportError:
        hinted = prof

    if not hinted:
        return family or "unresolved_domain"

    expected_families = registry_families_for_profile(hinted)
    expected_canon = profile_registry_family(hinted)

    if family and expected_families and family in expected_families:
        return family
    if family and expected_canon and family == expected_canon:
        return family

    try:
        from config.orion_x_domain_registrations import immutability_profile_for_family

        if family:
            current = immutability_profile_for_family(family)
            if hinted == current and _family_topic_anchor_fit(topic, family):
                return family
            if hinted != current and expected_canon:
                return expected_canon
            if hinted == current and not _family_topic_anchor_fit(topic, family) and expected_canon:
                return expected_canon
    except ImportError:
        pass

    if expected_canon:
        return expected_canon
    if expected_families:
        return expected_families[0]
    return family or "unresolved_domain"
