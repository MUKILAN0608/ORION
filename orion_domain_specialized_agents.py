"""
ORION X — domain-specialized agent definitions (ontology, infrastructure, benchmarks, stress, methodology).
Each agent hard-blocks cross-domain terminology after lock.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Sequence, Tuple

AgentSpec = Dict[str, Any]

SPECIALIZED_AGENT_IDS: Tuple[str, ...] = (
    "aviation",
    "medical_imaging",
    "cyber",
    "industrial",
    "computer_vision",
    "disaster",
    "weather",
    "airport_logistics",
    "maritime",
    "forecasting",
    "transportation",
    "energy",
    "agriculture",
    "environmental",
    "space",
    "general",
)

_DOMAIN_AGENTS: Dict[str, AgentSpec] = {
    "aviation": {
        "registry_families": ("aviation_intelligence", "aerospace_propulsion", "uav_systems"),
        "publication_lock": "aviation_intelligence",
        "positive": (
            "ads-b",
            "atc",
            "airspace",
            "runway",
            "aircraft",
            "trajectory",
            "congestion",
            "rerouting",
            "weather-front",
            "flight path",
            "airport throughput",
        ),
        "blocked": (
            "pacs",
            "ris",
            "dicom",
            "radiologist",
            "lesion",
            "mammograph",
            "ppe compliance",
            "siem",
            "xdr",
            "baggage routing",
            "conveyor telemetry",
            "rfid gateway",
        ),
        "infrastructure": (
            "ADS-B ingestion buses",
            "runway-state synchronization",
            "regional ATM broker failover",
            "controller-facing inference APIs",
        ),
        "benchmarks": (
            "trajectory stability",
            "rerouting latency",
            "runway throughput",
            "calibrated delay intervals",
        ),
        "stress": (
            "weather-front perturbations",
            "runway saturation spikes",
            "multi-airport coordination delay",
            "rerouting cascades",
        ),
    },
    "medical_imaging": {
        "registry_families": ("medical_imaging", "radiology_ai", "pathology_ai"),
        "publication_lock": "medical_imaging",
        "positive": (
            "pacs",
            "ris",
            "dicom",
            "radiologist",
            "lesion",
            "screening",
            "mri",
            "ct scan",
            "histopathology",
            "clinical audit",
        ),
        "blocked": (
            "ads-b",
            "atc",
            "runway occupancy",
            "baggage",
            "conveyor",
            "rfid",
            "siem playbook",
            "factory-floor",
            "ppe",
            "disaster gis",
            "aftershock",
        ),
        "infrastructure": (
            "PACS/RIS integration",
            "DICOM routing",
            "hospital GPU clusters",
            "radiologist worklist hooks",
        ),
        "benchmarks": (
            "lesion localization",
            "sensitivity at fixed specificity",
            "reader agreement",
            "calibration error",
        ),
        "stress": (
            "scanner drift",
            "prevalence shift",
            "worklist saturation",
            "acquisition-quality degradation",
        ),
    },
    "computer_vision": {
        "registry_families": (
            "computer_vision",
            "computer_vision_research",
            "semiconductor_computer_vision",
            "defense_computer_vision",
        ),
        "publication_lock": "computer_vision",
        "positive": (
            "computer vision",
            "object detection",
            "semantic segmentation",
            "instance segmentation",
            "bounding box",
            "multi-camera",
            "visual inspection",
            "camera calibration",
            "optical flow",
            "depth estimation",
            "pose estimation",
            "video analytics",
            "convnet",
            "yolo",
            "opencv",
        ),
        "blocked": (
            "pacs",
            "radiologist",
            "ads-b",
            "atc",
            "runway",
            "siem",
            "baggage",
            "aftershock",
            "mammograph",
        ),
        "infrastructure": (
            "edge GPU inference clusters",
            "multi-camera frame synchronization",
            "vision pipeline brokers with frame replay",
            "camera calibration registries",
        ),
        "benchmarks": (
            "mean average precision",
            "intersection-over-union stability",
            "inference latency percentiles",
            "calibration under domain shift",
        ),
        "stress": (
            "lighting shifts",
            "camera dropout",
            "motion blur bursts",
            "occlusion cascades",
            "edge compute throttling",
        ),
    },
    "cyber": {
        "registry_families": ("cybersecurity", "threat_intelligence", "soc_automation"),
        "publication_lock": "cybersecurity",
        "positive": (
            "siem",
            "xdr",
            "edr",
            "soc",
            "lateral movement",
            "mitre",
            "telemetry pipeline",
            "containment",
            "threat hunt",
        ),
        "blocked": (
            "pacs",
            "radiologist",
            "ads-b",
            "runway",
            "baggage",
            "ppe",
            "conveyor",
            "blizzard",
            "seismic",
        ),
        "infrastructure": (
            "SIEM/XDR orchestration",
            "telemetry normalization bus",
            "analyst triage workbench",
            "containment playbook engine",
        ),
        "benchmarks": (
            "time-to-triage",
            "containment delay",
            "alert precision under volume",
            "campaign replay fidelity",
        ),
        "stress": (
            "schema drift",
            "alert-volume spikes",
            "analyst-queue saturation",
            "adversarial telemetry noise",
        ),
    },
    "industrial": {
        "registry_families": ("industrial_phm", "manufacturing_ai", "robotics_industrial"),
        "publication_lock": "industrial_phm",
        "positive": (
            "factory-floor",
            "ppe",
            "hazard zone",
            "plc",
            "scada",
            "line-stop",
            "occlusion",
            "shop-floor",
            "osha",
        ),
        "blocked": (
            "pacs",
            "radiologist",
            "ads-b",
            "atc",
            "baggage",
            "siem",
            "seismic",
            "runway",
        ),
        "infrastructure": (
            "edge camera synchronization",
            "VLAN-isolated video ingest",
            "supervisor escalation dashboards",
            "site calibration registry",
        ),
        "benchmarks": (
            "ppe compliance recall",
            "false-alarm rate",
            "edge latency percentiles",
            "occlusion-aware detection",
        ),
        "stress": (
            "camera dropout",
            "lighting shifts",
            "edge compute throttling",
            "cross-line density surges",
        ),
    },
    "disaster": {
        "registry_families": (
            "construction_infrastructure",
            "geospatial_intelligence",
            "humanitarian_logistics",
        ),
        "publication_lock": "construction_infrastructure",
        "positive": (
            "earthquake",
            "seismic",
            "aftershock",
            "rescue",
            "gis",
            "insar",
            "rubble",
            "infrastructure collapse",
            "shelter",
            "emergency response",
        ),
        "blocked": (
            "pacs",
            "radiologist",
            "ads-b",
            "baggage",
            "ppe",
            "siem",
            "runway occupancy",
        ),
        "infrastructure": (
            "GIS and satellite telemetry fusion",
            "field-sensor mesh",
            "rescue coordination hubs",
            "damage-assessment routing",
        ),
        "benchmarks": (
            "damage detection recall",
            "rescue routing latency",
            "aftershock prediction stability",
            "communication-blackout resilience",
        ),
        "stress": (
            "aftershock propagation",
            "communication blackout",
            "infrastructure collapse cascades",
            "sensor dropout in rubble zones",
        ),
    },
    "weather": {
        "registry_families": ("forecasting", "climate_systems", "atmospheric_science", "hydrology"),
        "publication_lock": "forecasting",
        "positive": (
            "weather radar",
            "precipitation",
            "blizzard",
            "black ice",
            "road condition",
            "nwp",
            "nowcast",
            "sensor grid",
            "climate stream",
        ),
        "blocked": (
            "pacs",
            "radiologist",
            "factory-floor",
            "ppe",
            "siem",
            "baggage",
            "atc",
            "lesion",
        ),
        "infrastructure": (
            "radar stream ingestion",
            "roadside sensor grids",
            "NWP fusion pipelines",
            "hazard propagation services",
        ),
        "benchmarks": (
            "CRPS",
            "precipitation skill scores",
            "road-condition estimation error",
            "lead-time stability",
        ),
        "stress": (
            "blizzard visibility collapse",
            "black-ice emergence",
            "radar degradation",
            "sensor-grid dropout",
        ),
    },
    "airport_logistics": {
        "registry_families": ("airport_operations", "supply_chain", "retail_business"),
        "publication_lock": "airport_operations",
        "positive": (
            "baggage",
            "conveyor",
            "rfid",
            "terminal transfer",
            "ground handling",
            "passenger luggage",
            "baggage loss",
            "sortation",
            "bhs",
            "airport logistics",
        ),
        "blocked": (
            "pacs",
            "ris",
            "dicom",
            "radiologist",
            "lesion",
            "mammograph",
            "ppe",
            "factory-floor",
            "siem",
            "xdr",
            "seismic",
            "aftershock",
        ),
        "infrastructure": (
            "RFID gateway mesh",
            "conveyor synchronization buses",
            "terminal telemetry brokers",
            "baggage-routing orchestration",
        ),
        "benchmarks": (
            "baggage tracking accuracy",
            "transfer latency",
            "loss-prediction recall",
            "conveyor-routing consistency",
        ),
        "stress": (
            "RFID packet loss",
            "baggage-transfer congestion",
            "conveyor-routing failure",
            "peak-terminal saturation",
        ),
    },
    "maritime": {
        "registry_families": ("ocean_marine", "maritime_autonomy"),
        "publication_lock": "ocean_marine",
        "positive": (
            "ais",
            "vessel",
            "maritime",
            "port",
            "colreg",
            "shipping lane",
            "harbor",
            "nautical",
        ),
        "blocked": ("pacs", "radiologist", "runway", "baggage", "ppe", "siem"),
        "infrastructure": ("AIS fusion", "port coordination", "marine traffic brokers"),
        "benchmarks": ("route stability", "collision-risk reduction", "port throughput"),
        "stress": ("AIS dropout", "congested shipping lanes", "weather sea-state"),
    },
    "forecasting": {
        "registry_families": ("forecasting", "retail_business", "energy_systems"),
        "publication_lock": "forecasting",
        "positive": ("forecast", "horizon", "seasonality", "demand", "time series"),
        "blocked": ("pacs", "radiologist", "ads-b", "baggage", "ppe"),
        "infrastructure": ("forecast serving layer", "feature store", "horizon routers"),
        "benchmarks": ("MAPE", "CRPS", "calibrated intervals"),
        "stress": ("regime shift", "holiday spikes", "cold-start segments"),
    },
    "transportation": {
        "registry_families": ("urban_transit", "railway_engineering", "rail_transit_systems"),
        "publication_lock": "urban_transit",
        "positive": (
            "traffic signal",
            "transit corridor",
            "rail signaling",
            "block occupancy",
            "train separation",
            "platform crowding",
            "passenger flow",
            "intersection timing",
        ),
        "blocked": ("pacs", "radiologist", "mammograph", "siem", "baggage", "runway occupancy"),
        "infrastructure": (
            "traffic signal controllers",
            "transit operations center feeds",
            "rail signaling interlock brokers",
            "AVL/APC passenger counters",
        ),
        "benchmarks": (
            "corridor travel-time stability",
            "headway adherence",
            "platform dwell variance",
            "signal offset recovery latency",
        ),
        "stress": (
            "peak-hour saturation",
            "signal communication dropout",
            "detour-induced cascade delay",
            "crowding spillover across stations",
        ),
    },
    "energy": {
        "registry_families": ("energy_systems", "renewable_wind", "hydrogen_energy"),
        "publication_lock": "energy_systems",
        "positive": (
            "grid voltage",
            "substation",
            "renewable curtailment",
            "frequency response",
            "pipeline leak",
            "pressure-wave",
            "electrolyzer load",
            "inverter dispatch",
            "pitch control",
        ),
        "blocked": ("pacs", "radiologist", "baggage", "runway", "mammograph", "siem playbook"),
        "infrastructure": (
            "SCADA/EMS historian buses",
            "PMU streaming gateways",
            "pipeline acoustic telemetry mesh",
            "DER aggregation controllers",
        ),
        "benchmarks": (
            "voltage stability margin",
            "ramp-rate adherence",
            "leak localization error",
            "dispatch cost under uncertainty",
        ),
        "stress": (
            "renewable surge ramps",
            "PMU dropout bursts",
            "pressure-wave ambiguity",
            "contingency failover under load",
        ),
    },
    "agriculture": {
        "registry_families": ("agriculture_food", "dairy_science"),
        "publication_lock": "agriculture_food",
        "positive": (
            "crop yield",
            "soil moisture",
            "precision agriculture",
            "dairy herd",
            "lameness",
            "farm aisle",
            "herd gait",
            "canopy stress",
        ),
        "blocked": ("pacs", "radiologist", "ads-b", "runway", "siem", "baggage"),
        "infrastructure": (
            "field sensor mesh",
            "farm management system APIs",
            "barn aisle camera ingest",
            "irrigation controller brokers",
        ),
        "benchmarks": (
            "yield forecast MAPE",
            "lameness detection recall",
            "soil-moisture calibration drift",
            "herd gait stability index",
        ),
        "stress": (
            "sensor dropout in fields",
            "seasonal distribution shift",
            "herd density occlusion",
            "irrigation actuator lag",
        ),
    },
    "environmental": {
        "registry_families": ("forest_management", "water_utilities"),
        "publication_lock": "forest_management",
        "positive": (
            "forest carbon",
            "carbon stock",
            "multispectral",
            "chlorine dosage",
            "water treatment",
            "municipal water",
            "ecosystem flux",
            "canopy biomass",
        ),
        "blocked": ("siem", "ads-b", "runway", "pacs", "radiologist", "baggage"),
        "infrastructure": (
            "satellite tile ingestion",
            "watershed sensor networks",
            "treatment plant SCADA historians",
            "carbon inventory registries",
        ),
        "benchmarks": (
            "biomass estimation RMSE",
            "chlorine setpoint stability",
            "satellite cloud-gap recovery",
            "ecosystem flux calibration",
        ),
        "stress": (
            "cloud cover gaps",
            "sensor fouling in basins",
            "seasonal phenology shift",
            "satellite revisit delay",
        ),
    },
    "space": {
        "registry_families": ("space_debris", "satellite_earth_observation"),
        "publication_lock": "space_debris",
        "positive": (
            "space debris",
            "orbit collision",
            "conjunction assessment",
            "maneuver planning",
            "leo constellation",
            "tle propagation",
            "catalog correlation",
            "orbital slot",
        ),
        "blocked": (
            "pacs",
            "radiologist",
            "ppe",
            "ppe compliance",
            "baggage",
            "factory-floor",
            "siem playbook",
            "mammograph",
        ),
        "infrastructure": (
            "space surveillance network feeds",
            "conjunction screening services",
            "maneuver planning brokers",
            "catalog correlation engines",
        ),
        "benchmarks": (
            "conjunction miss distance",
            "maneuver delta-v budget",
            "catalog correlation precision",
            "propagation error growth",
        ),
        "stress": (
            "catalog dropout",
            "maneuver planning latency spikes",
            "constellation density saturation",
            "tracking measurement gaps",
        ),
    },
    "general": {
        "registry_families": (),
        "publication_lock": "",
        "positive": (),
        "blocked": (
            "pacs",
            "ris",
            "ads-b",
            "siem",
            "ppe compliance",
            "baggage routing",
            "aftershock propagation",
        ),
        "infrastructure": ("domain-native telemetry bus", "operational inference tier"),
        "benchmarks": ("deployment KPIs", "calibrated error", "rare-event stability"),
        "stress": ("distribution shift", "infrastructure overload", "synchronization failure"),
    },
}

# Shallow-routing traps: generic tokens that must not alone determine domain
_SHALLOW_TRAP_TOKENS = frozenset(
    {
        "tracking",
        "monitoring",
        "detection",
        "prediction",
        "classification",
        "hazard",
        "sensor",
        "fusion",
        "intelligence",
        "analytics",
        "atc",
        "ore",
        "gis",
    }
)

# Short tokens that must match on word boundaries (avoid "atc" in "deviation", "ct" in "intelligent")
_BOUNDARY_REQUIRED_TOKENS = frozenset(
    {
        "atc",
        "ct",
        "ais",
        "gis",
        "edr",
        "xdr",
        "soc",
        "siem",
        "mitre",
        "gmp",
        "bhs",
        "rfid",
        "plc",
        "ppe",
        "mri",
        "pacs",
        "dicom",
        "uav",
        "vts",
    }
)

_PROFILE_FROM_REGISTRY: Dict[str, str] = {}
for _agent_id, _spec in _DOMAIN_AGENTS.items():
    for _fam in _spec.get("registry_families") or ():
        _PROFILE_FROM_REGISTRY[str(_fam)] = _agent_id


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", str(text or "").strip().lower())


def topic_term_match(blob: str, term: str) -> bool:
    """Match topic terms with word boundaries for short operational tokens."""
    t = _norm(term)
    if not t:
        return False
    if " " in t or len(t) > 4 or "-" in t:
        return t in blob
    if t in _BOUNDARY_REQUIRED_TOKENS or len(t) <= 3:
        return re.search(rf"(?<![a-z0-9]){re.escape(t)}(?![a-z0-9])", blob) is not None
    return t in blob


def agent_for_profile(profile: str) -> AgentSpec:
    from orion_family_agent_registry import FAMILY_AGENT_REGISTRY, family_agent_for

    key = str(profile or "").strip()
    if key in FAMILY_AGENT_REGISTRY:
        spec = family_agent_for(key)
        coarse_id = str(spec.get("immutability_profile") or "general")
        coarse = dict(_DOMAIN_AGENTS.get(coarse_id) or _DOMAIN_AGENTS["general"])
        merged = {**coarse, **spec, "agent_id": key}
        for field in ("infrastructure", "benchmarks", "stress", "blocked", "positive"):
            if spec.get(field):
                merged[field] = spec[field]
        return merged
    return dict(_DOMAIN_AGENTS.get(key) or _DOMAIN_AGENTS["general"])


def profile_for_registry_family(family: str) -> str:
    fam = str(family or "").strip()
    if fam in _PROFILE_FROM_REGISTRY:
        return _PROFILE_FROM_REGISTRY[fam]
    try:
        from config.orion_x_domain_registrations import immutability_profile_for_family

        return immutability_profile_for_family(fam)
    except ImportError:
        return "general"


def blocked_terms_for_profile(profile: str) -> Tuple[str, ...]:
    spec = agent_for_profile(profile)
    return tuple(spec.get("blocked") or ())


def _native_term_vocabulary(spec: AgentSpec) -> set[str]:
    vocab: set[str] = set()
    for term in list(spec.get("positive") or ()) + list(spec.get("blocked") or ()):
        t = _norm(str(term))
        if not t:
            continue
        vocab.add(t)
        for token in re.findall(r"[a-z0-9-]+", t):
            if len(token) >= 3:
                vocab.add(token)
    return vocab


def _term_is_native(term: str, native_vocab: set[str]) -> bool:
    t = _norm(str(term))
    if not t:
        return False
    if t in native_vocab:
        return True
    return any(
        re.search(rf"(?<![a-z0-9]){re.escape(t)}(?![a-z0-9])", phrase) is not None
        for phrase in native_vocab
        if len(t) <= 8
    )


def foreign_contamination_terms(active_profile: str, *, canonical_family: str = "") -> Tuple[str, ...]:
    """Terms from non-active agents that indicate cross-domain leakage."""
    fam = str(canonical_family or active_profile or "").strip()
    spec = agent_for_profile(fam or active_profile)
    native = _native_term_vocabulary(spec)

    terms: Tuple[str, ...] = ()
    try:
        from orion_family_agent_registry import FAMILY_AGENT_REGISTRY, foreign_terms_for_family

        if fam in FAMILY_AGENT_REGISTRY:
            terms = foreign_terms_for_family(fam)
        else:
            active = set(blocked_terms_for_profile(active_profile))
            for agent_id, agent_spec in _DOMAIN_AGENTS.items():
                if agent_id == active_profile:
                    continue
                for term in agent_spec.get("positive") or ():
                    t = _norm(term)
                    if len(t) >= 4 and t not in active:
                        active.add(t)
            terms = tuple(sorted(active))
    except ImportError:
        active = set(blocked_terms_for_profile(active_profile))
        for agent_id, agent_spec in _DOMAIN_AGENTS.items():
            if agent_id == active_profile:
                continue
            for term in agent_spec.get("positive") or ():
                t = _norm(term)
                if len(t) >= 4 and t not in active:
                    active.add(t)
        terms = tuple(sorted(active))

    return tuple(t for t in terms if not _term_is_native(t, native))


def score_agent_operational_fit(topic_blob: str, agent_id: str) -> float:
    """Operational-semantics score (not keyword overlap alone)."""
    from orion_family_agent_registry import FAMILY_AGENT_REGISTRY, score_family_operational_fit

    if agent_id in FAMILY_AGENT_REGISTRY:
        return score_family_operational_fit(topic_blob, agent_id)
    spec = _DOMAIN_AGENTS.get(agent_id) or _DOMAIN_AGENTS["general"]
    score = 0.0
    positives = spec.get("positive") or ()
    for term in positives:
        t = _norm(term)
        if not t:
            continue
        if not topic_term_match(topic_blob, t):
            continue
        weight = 3.0 if " " in t or len(t) > 8 else 1.5
        if t in _SHALLOW_TRAP_TOKENS:
            weight *= 0.35
        score += weight
    for trap in _SHALLOW_TRAP_TOKENS:
        if topic_term_match(topic_blob, trap) and not any(
            topic_term_match(topic_blob, p) for p in positives if len(p) > 5
        ):
            score -= 0.4
    for blocked in spec.get("blocked") or ():
        if topic_term_match(topic_blob, _norm(blocked)):
            score -= 2.5
    return score


def disambiguation_boost(topic_blob: str, agent_id: str) -> float:
    """Explicit fixes for known shallow-routing failures."""
    original_id = str(agent_id or "").strip()
    try:
        from orion_family_agent_registry import FAMILY_AGENT_REGISTRY, family_agent_for

        if original_id == "retail_business":
            if any(topic_term_match(topic_blob, k) for k in ("retail", "shelf", "store", "commerce", "sku", "planogram", "checkout", "demand")):
                return 14.0
        if original_id == "ocean_marine":
            if any(
                topic_term_match(topic_blob, k)
                for k in (
                    "oceanographic",
                    "ocean current",
                    "marine climate",
                    "marine current",
                    "buoy",
                    "ocean marine",
                    "sea surface",
                )
            ):
                return 14.0
        if original_id in {"legal_governance", "regulatory_affairs", "regtech"}:
            if any(
                topic_term_match(topic_blob, k)
                for k in ("legal", "contract", "regulatory", "compliance", "statute", "judicial", "clause")
            ):
                return 12.0
        if original_id == "urban_transit":
            if any(
                topic_term_match(topic_blob, k)
                for k in ("traffic signal", "urban corridor", "congestion", "multimodal transit", "urban mobility")
            ):
                return 14.0
        if original_id == "prosthetics_orthotics":
            if topic_term_match(topic_blob, "prosthetic") or topic_term_match(topic_blob, "prosthetics"):
                return 14.0
        if original_id == "agriculture_food":
            if any(
                topic_term_match(topic_blob, k)
                for k in ("crop yield", "soil moisture", "precision agriculture", "crop")
            ):
                return 14.0
        if original_id == "water_utilities":
            if any(
                topic_term_match(topic_blob, k)
                for k in ("water treatment", "municipal water", "scada", "water utility")
            ):
                return 14.0
        if original_id == "medical_imaging":
            if any(
                topic_term_match(topic_blob, k)
                for k in ("pacs", "dicom", "radiologist", "pulmonary embolism", "ct pulmonary", "worklist")
            ):
                return 12.0
        if original_id == "energy_systems":
            if any(
                topic_term_match(topic_blob, k)
                for k in ("ev charging", "charging load", "substation", "power flow", "grid substation")
            ):
                return 14.0
        if original_id == "dermatology":
            if any(
                topic_term_match(topic_blob, k)
                for k in ("dermatology", "teledermatology", "skin lesion", "lesion border")
            ):
                return 16.0
        if original_id == "pulmonology":
            if any(
                topic_term_match(topic_blob, k)
                for k in ("pulmonary nodule", "lung nodule", "low-dose ct", "pulmonology")
            ):
                return 16.0
        if original_id == "viticulture":
            if any(
                topic_term_match(topic_blob, k)
                for k in ("vineyard", "downy mildew", "canopy hyperspectral", "viticulture")
            ):
                return 16.0
        if original_id == "emergency_medicine":
            if any(
                topic_term_match(topic_blob, k)
                for k in ("ems ambulance", "hospital diversion", "surge load", "ambulance dispatch")
            ):
                return 14.0
        if original_id == "defense_computer_vision":
            if any(
                topic_term_match(topic_blob, k)
                for k in ("perimeter intrusion", "thermal camera", "intrusion detection")
            ):
                return 14.0
        if original_id == "space_debris":
            if any(
                topic_term_match(topic_blob, k)
                for k in ("space debris", "conjunction", "leo constellation", "orbit collision", "orbital debris")
            ):
                return 16.0
        if original_id == "satellite_earth_observation":
            if any(
                topic_term_match(topic_blob, k)
                for k in ("orbit collision", "leo", "conjunction", "maneuver planning", "space debris")
            ):
                return 14.0
        if original_id == "railway_engineering":
            if any(topic_term_match(topic_blob, k) for k in ("railway", "train separation", "signaling block")):
                return 14.0
        if original_id == "rail_transit_systems":
            if any(topic_term_match(topic_blob, k) for k in ("metro", "platform crowding", "passenger flow")):
                return 14.0
        if original_id == "renewable_wind":
            if topic_term_match(topic_blob, "wind turbine") or topic_term_match(topic_blob, "pitch control"):
                return 14.0
        if original_id == "oil_gas_energy":
            if any(topic_term_match(topic_blob, k) for k in ("pipeline leak", "pressure-wave", "acoustic telemetry")):
                return 14.0
        if original_id == "price_optimization":
            if any(topic_term_match(topic_blob, k) for k in ("electricity market", "energy trading", "intraday price")):
                return 14.0
        if original_id == "aerial_monitoring":
            if any(topic_term_match(topic_blob, k) for k in ("insurance claims", "disaster damage", "aerial disaster")):
                return 14.0

        if original_id in FAMILY_AGENT_REGISTRY:
            coarse = str(family_agent_for(original_id).get("immutability_profile") or "")
            if coarse and coarse in _DOMAIN_AGENTS:
                agent_id = coarse
    except ImportError:
        agent_id = original_id
    boost = 0.0
    if agent_id == "airport_logistics":
        if any(topic_term_match(topic_blob, k) for k in ("baggage", "conveyor", "rfid", "bhs", "ground handling")):
            boost += 8.0
        if "airport" in topic_blob and "track" in topic_blob:
            boost += 5.0
        if any(topic_term_match(topic_blob, k) for k in ("pacs", "radiologist", "lesion", "mammograph")):
            boost -= 6.0
    if agent_id in ("industrial", "pharma_manufacturing", "pharmaceutical_engineering", "mining_predictive_maintenance"):
        if any(topic_term_match(topic_blob, k) for k in ("mining", "haul-truck", "haul truck", "vibration telemetry")):
            boost += 9.0
        if topic_term_match(topic_blob, "ore") and any(
            topic_term_match(topic_blob, k) for k in ("mining", "geology", "haul", "subsurface", "autonomous mine")
        ):
            boost += 9.0
        if any(
            k in topic_blob
            for k in (
                "pharmaceutical",
                "pharma manufacturing",
                "batch deviation",
                "batch record",
                "manufacturing line",
                "gmp",
            )
        ):
            boost += 9.0
        if any(topic_term_match(topic_blob, k) for k in ("ppe", "factory", "osha", "manufacturing", "shop-floor")):
            boost += 6.0
    if agent_id == "geology_mining":
        if any(k in topic_blob for k in ("mine hazard", "borehole", "subsurface", "geology", "mining", "autonomous mine")):
            boost += 12.0
    if agent_id in {"industrial_mapping", "environmental_mapping", "underground_mapping", "statistical_mapping", "financial_mapping", "molecular_mapping"}:
        if any(k in topic_blob for k in ("mine hazard", "borehole", "subsurface instability", "geology mining", "autonomous mine")):
            boost -= 14.0
    if agent_id == "ocean_marine" or agent_id == "maritime":
        if any(
            topic_term_match(topic_blob, k)
            for k in (
                "ocean current",
                "oceanographic",
                "marine climate",
                "marine current",
                "buoy assimilation",
                "marine forecasting",
                "vessel traffic",
            )
        ):
            boost += 10.0
    if agent_id == "coastal_erosion":
        if any(k in topic_blob for k in ("ocean current", "buoy assimilation", "marine forecasting", "marine current")):
            boost -= 10.0
    if agent_id == "medical_imaging":
        if any(topic_term_match(topic_blob, k) for k in ("pacs", "dicom", "radiologist", "mammograph", "screening", "bi-rads", "birads", "breast", "calcification")):
            boost += 6.0
        if any(topic_term_match(topic_blob, k) for k in ("ultrasound", "lesion", "mammography")):
            boost += 5.0
        if "baggage" in topic_blob or "conveyor" in topic_blob:
            boost -= 8.0
    if agent_id == "disaster":
        if any(topic_term_match(topic_blob, k) for k in ("earthquake", "seismic", "aftershock", "rescue", "rubble")):
            boost += 7.0
        if topic_term_match(topic_blob, "hazard") and "factory" not in topic_blob and "ppe" not in topic_blob:
            boost += 2.0
    if agent_id == "weather":
        if any(
            topic_term_match(topic_blob, k)
            for k in ("snow", "blizzard", "precipitation", "road condition", "weather radar")
        ):
            boost += 6.0
        if "snow" in topic_blob and "factory" not in topic_blob:
            boost += 3.0
    if agent_id == "maritime":
        if any(
            topic_term_match(topic_blob, k)
            for k in ("ais", "vessel", "harbor", "berth", "maritime", "shipping lane", "nautical", "colreg", "port crane")
        ):
            boost += 8.0
        if "harbor" in topic_blob or "berth" in topic_blob:
            boost += 5.0
        if any(topic_term_match(topic_blob, k) for k in ("runway", "baggage", "pacs", "radiologist")):
            boost -= 6.0
    if agent_id == "aviation":
        if any(
            topic_term_match(topic_blob, k)
            for k in ("pharmaceutical", "gmp", "manufacturing line", "batch deviation", "batch record")
        ):
            boost -= 12.0
        if any(
            topic_term_match(topic_blob, k)
            for k in ("ads-b", "atc", "airspace", "en-route", "atm coordination", "runway occupancy")
        ):
            boost += 6.0
        if "airport" in topic_blob and any(k in topic_blob for k in ("congestion", "rerout", "delay")):
            boost += 4.0
    if agent_id == "cyber":
        if any(
            topic_term_match(topic_blob, k)
            for k in ("soc", "siem", "xdr", "edr", "ransomware", "lateral movement", "mitre")
        ):
            boost += 6.0
    if agent_id == "computer_vision" or agent_id.endswith("_computer_vision"):
        if any(
            topic_term_match(topic_blob, k)
            for k in (
                "computer vision",
                "object detection",
                "segmentation",
                "multi-camera",
                "visual inspection",
                "bounding box",
                "opencv",
                "yolo",
                "camera feed",
                "video analytics",
            )
        ):
            boost += 10.0
        prefix = agent_id.replace("_computer_vision", "") if agent_id.endswith("_computer_vision") else ""
        if prefix and prefix not in {"computer", "vision", "research"} and prefix not in topic_blob:
            boost -= 14.0
    if agent_id == "retail_business":
        if any(topic_term_match(topic_blob, k) for k in ("retail", "shelf", "store", "commerce", "sku", "planogram", "checkout", "demand")):
            boost += 12.0
    if agent_id == "biodiversity_monitoring":
        if any(k in topic_blob for k in ("retail", "shelf", "store", "commerce", "sku")):
            boost -= 12.0
        if not any(k in topic_blob for k in ("biodiversity", "species", "ecology", "wildlife", "habitat")):
            boost -= 6.0
    if agent_id == "forecasting":
        if any(
            topic_term_match(topic_blob, k)
            for k in ("demand forecast", "demand forecasting", "seasonality", "promotional lift", "multi-echelon", "horizon")
        ):
            boost += 8.0
    if agent_id == "forecasting" and topic_term_match(topic_blob, "retail"):
        boost += 4.0
    return boost


def _topic_native_family_override(topic: str, registry_family: str, family_ranked: List[Dict[str, Any]]) -> str:
    """Correct shallow registry misroutes when topic tokens name a specific ecosystem."""
    blob = _norm(topic)
    overrides: Tuple[Tuple[Tuple[str, ...], str], ...] = (
        (("earthquake", "aftershock", "seismic rescue", "urban rescue"), "construction_infrastructure"),
        (("ransomware", "soc alert", "soc correlation", "mitre"), "cybersecurity"),
        (("ads-b", "atc congestion", "air traffic congestion", "runway"), "aviation_intelligence"),
        (("teledermatology", "dermatology", "skin lesion"), "dermatology"),
        (("space debris", "conjunction assessment", "orbit collision", "leo constellation"), "space_debris"),
        (("traffic signal", "corridor congestion", "intersection timing"), "urban_transit"),
        (("railway signaling", "train separation", "block occupancy"), "railway_engineering"),
        (("metro passenger", "platform crowding"), "rail_transit_systems"),
        (("grid voltage", "renewable surge", "distribution grid"), "energy_systems"),
        (("pipeline leak", "pressure-wave"), "oil_gas_energy"),
        (("wind turbine pitch", "gust load"), "renewable_wind"),
        (("solar inverter", "grid frequency"), "renewable_solar"),
        (("crop yield", "soil moisture", "precision agriculture"), "agriculture_food"),
        (("dairy herd", "lameness", "farm aisle"), "dairy_science"),
        (("forest carbon", "multispectral satellite"), "forest_management"),
        (("baggage tracking", "baggage loss", "ground handling"), "airport_operations"),
        (("ct trauma", "radiologist worklist", "emergency ct"), "medical_imaging"),
        (("scada", "plc fault", "chemical plant"), "cps_scada"),
        (("fishery quota", "catch reporting", "commercial fishery"), "fisheries"),
        (("battery management", "state-of-charge", "thermal runaway"), "ev_battery_systems"),
        (("mammography", "pacs harmonization"), "medical_imaging"),
        (("wildfire perimeter", "satellite thermal"), "wildfire_intelligence"),
        (("flood risk", "hydrological sensor"), "flood_risk"),
        (("phishing detection", "threat correlation"), "cybersecurity"),
        (("pathology whole-slide", "tumor segmentation"), "pathology_ai"),
        (("port container yard", "crane scheduling"), "ocean_marine"),
        (("semiconductor wafer", "fab scale"), "semiconductor_computer_vision"),
        (("pulmonary nodule", "low-dose ct", "lung nodule"), "pulmonology"),
        (("cold-chain", "biologics", "temperature excursion"), "pharma_manufacturing"),
        (("volcanic ash", "flight path rerouting", "imc conditions"), "aviation_intelligence"),
        (("passive sonar", "littoral", "sonar contact"), "ocean_marine"),
        (("vineyard", "downy mildew", "canopy hyperspectral"), "viticulture"),
        (("anti-money laundering", "transaction graph", "aml"), "cybersecurity"),
        (("ems ambulance", "hospital diversion", "surge load"), "emergency_medicine"),
        (("landfill methane", "methane plume", "hyperspectral overpass"), "environmental_monitoring"),
        (("lithography overlay", "registration error", "high-volume fab"), "semiconductor_computer_vision"),
        (("perimeter intrusion", "thermal camera array"), "defense_computer_vision"),
    )
    for tokens, family in overrides:
        if any(topic_term_match(blob, token) for token in tokens):
            return family
    return registry_family


def select_specialized_agent(
    topic: str,
    *,
    registry_family: str = "",
    ontology_lock: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Pick the domain-specialized agent from operational semantics (all registry families)."""
    from orion_family_agent_registry import rank_family_agents_for_topic

    blob = _norm(topic)
    lock = ontology_lock or {}
    for key in (
        str(lock.get("registry_key") or ""),
        str((lock.get("mission_native") or {}).get("registry_key") or ""),
    ):
        if key:
            blob = f"{blob} {_norm(key.replace('_', ' '))}"

    scores: Dict[str, float] = {}
    for agent_id in SPECIALIZED_AGENT_IDS:
        if agent_id == "general":
            continue
        scores[agent_id] = score_agent_operational_fit(blob, agent_id) + disambiguation_boost(blob, agent_id)

    family_ranked = rank_family_agents_for_topic(topic, limit=10)
    for row in family_ranked:
        fam = str(row.get("family") or "")
        if fam:
            scores[fam] = float(row.get("score") or 0.0) + disambiguation_boost(blob, fam)

    if registry_family:
        registry_family = _topic_native_family_override(topic, registry_family, family_ranked)

    registry_authority = False
    try:
        from config.orion_x_domain_registry import _topic_semantic_family_lock

        semantic_lock = _topic_semantic_family_lock(blob)
        registry_authority = bool(semantic_lock and semantic_lock == registry_family)
    except ImportError:
        semantic_lock = ""

    if registry_family:
        reg_boost = 18.0 if registry_authority else 8.0
        scores[registry_family] = scores.get(registry_family, 0.0) + reg_boost
        reg_profile = profile_for_registry_family(registry_family)
        if reg_profile != "general":
            scores[reg_profile] = scores.get(reg_profile, 0.0) + (6.0 if registry_authority else 2.0)
    else:
        reg_profile = ""

    def _rank_key(item: Tuple[str, float]) -> Tuple[float, int, str]:
        agent_id, score = item
        prefer = 0 if agent_id in {registry_family, reg_profile} and registry_family else 1
        return (-score, prefer, agent_id)

    ranked = sorted(scores.items(), key=_rank_key)
    top_id, top_score = ranked[0] if ranked else ("", 0.0)
    if registry_family and (registry_authority or scores.get(registry_family, 0.0) >= top_score - 1.0):
        best_id = registry_family
    elif top_score > 0.5:
        best_id = top_id
        if registry_family:
            reg_score = scores.get(registry_family, 0.0)
            if reg_score >= top_score - 1.0:
                best_id = registry_family
            elif reg_profile and scores.get(reg_profile, 0.0) >= top_score - 1.0:
                best_id = reg_profile
    elif registry_family:
        best_id = registry_family
    elif reg_profile:
        best_id = reg_profile
    else:
        best_id = top_id or (str(family_ranked[0].get("family") or "") if family_ranked else "general")

    spec = agent_for_profile(best_id)
    canonical = registry_family or best_id
    if registry_family:
        canonical = registry_family
        best_id = registry_family
    immutability_profile = profile_for_registry_family(canonical) or str(
        spec.get("immutability_profile") or best_id
    )
    route_profile = str(spec.get("immutability_profile") or "")
    if immutability_profile in {"general", "industrial"} and route_profile not in {"general", "industrial", ""}:
        immutability_profile = route_profile
    if registry_authority and registry_family:
        canonical = registry_family
        best_id = registry_family
        immutability_profile = profile_for_registry_family(registry_family) or immutability_profile
    elif best_id in scores and best_id not in SPECIALIZED_AGENT_IDS and not registry_family:
        canonical = best_id
    elif best_id == "airport_logistics":
        canonical = "airport_operations"
    elif best_id == "disaster" and "construction" not in canonical:
        canonical = "construction_infrastructure"
    elif best_id == "aviation":
        canonical = "aviation_intelligence"
    elif best_id == "weather":
        canonical = "forecasting"
    elif best_id == "computer_vision":
        canonical = registry_family or "computer_vision"
    elif registry_family:
        canonical = registry_family

    blocked: List[str] = list(spec.get("blocked") or ())
    for other_id, other_score in ranked[1:5]:
        if other_score > ranked[0][1] * 0.82:
            other_spec = agent_for_profile(other_id)
            blocked.extend(list(other_spec.get("positive") or ())[:6])

    return {
        "agent_id": best_id,
        "immutability_profile": immutability_profile,
        "canonical_family": canonical,
        "publication_lock": spec.get("publication_lock") or canonical,
        "confidence": round(min(1.0, ranked[0][1] / 12.0) if ranked else 0.0, 4),
        "agent_scores": {k: round(v, 3) for k, v in ranked[:12]},
        "blocked_terms": list(dict.fromkeys(blocked))[:32],
        "blocked_agents": [aid for aid, sc in ranked[1:8] if sc > 0.5],
        "infrastructure_native": list(spec.get("infrastructure") or ()),
        "benchmark_native": list(spec.get("benchmarks") or ()),
        "stress_native": list(spec.get("stress") or ()),
        "family_agent_ranking": family_ranked[:6],
    }


def resolve_coarse_agent_id(profile: str) -> str:
    """Map registry family or profile slug to a coarse _DOMAIN_AGENTS key."""
    key = str(profile or "").strip()
    if key in _DOMAIN_AGENTS:
        return key
    try:
        from orion_family_agent_registry import FAMILY_AGENT_REGISTRY, family_agent_for

        if key in FAMILY_AGENT_REGISTRY:
            coarse = str(family_agent_for(key).get("immutability_profile") or "").strip()
            if coarse in _DOMAIN_AGENTS:
                return coarse
    except ImportError:
        pass
    return key if key in _DOMAIN_AGENTS else "general"


def _spec_for_profile(profile: str) -> AgentSpec:
    return agent_for_profile(resolve_coarse_agent_id(profile))


def _methodology_spec_slots(
    profile: str,
) -> Dict[str, Any]:
    spec = _spec_for_profile(profile)
    infra = list(spec.get("infrastructure") or ())
    positives = list(spec.get("positive") or ())
    benchmarks = list(spec.get("benchmarks") or ())
    stress = list(spec.get("stress") or ())
    return {
        "ingest_primary": infra[0] if infra else (positives[0] if positives else "domain-native telemetry buses"),
        "ingest_secondary": infra[1] if len(infra) > 1 else "cross-site reconciliation and replay services",
        "ingest_tertiary": infra[2] if len(infra) > 2 else "",
        "feature_primary": positives[0] if positives else "operational entity graphs",
        "feature_secondary": positives[1] if len(positives) > 1 else (positives[0] if positives else "field coupling signals"),
        "feature_tertiary": positives[2] if len(positives) > 2 else "",
        "benchmark_primary": benchmarks[0] if benchmarks else "deployment KPIs",
        "benchmark_secondary": benchmarks[1] if len(benchmarks) > 1 else "calibrated uncertainty",
        "benchmark_extra": ", ".join(str(b) for b in benchmarks[2:5]) if len(benchmarks) > 2 else "",
        "stress_primary": stress[0] if stress else "rare-event and infrastructure-stress regimes",
        "stress_secondary": stress[1] if len(stress) > 1 else "cascading operational failures",
        "stress_extra": ", ".join(str(s) for s in stress[2:5]) if len(stress) > 2 else "",
        "deploy_path": infra[1] if len(infra) > 1 else "operational APIs with rollback-safe versioning and drift monitors",
        "positives": positives,
        "benchmarks": benchmarks,
        "stress": stress,
        "infra": infra,
    }


def methodology_power_steps(
    profile: str,
    topic: str,
    *,
    constraints: str = "",
    gap_contract: Optional[Dict[str, Any]] = None,
) -> List[Dict[str, str]]:
    """Structured methodology stages with phase, action, deliverable, and validation hooks."""
    gap_contract = gap_contract or {}
    slots = _methodology_spec_slots(profile)
    constraint_phrase = (constraints or "").strip() or "latency, synchronization, and reliability envelopes"
    gap_limit = str(gap_contract.get("current_limitation") or "").strip()
    gap_weak = str(gap_contract.get("scientific_weakness") or "").strip()
    gap_challenge = str(gap_contract.get("unresolved_challenge") or "").strip()
    gap_clause = gap_limit or gap_weak or gap_challenge

    pos_join = ", ".join(str(p) for p in slots["positives"][:4]) or slots["feature_primary"]
    bench_join = ", ".join(str(b) for b in slots["benchmarks"][:4]) or slots["benchmark_primary"]
    stress_join = ", ".join(str(s) for s in slots["stress"][:4]) or slots["stress_primary"]

    return [
        {
            "phase": "I — Evidence & synchronization",
            "action": (
                f"Ingest and harmonize {slots['ingest_primary']} with {slots['ingest_secondary']}, "
                f"enforcing packet-level timestamp alignment, sequence integrity, and broker failover handoff "
                f"for {topic}."
            ),
            "deliverable": f"Auditable telemetry corpus with gap replay and cross-site sync metadata for {pos_join}.",
            "validation": f"Synchronization drift, ingest dropout, and late-arrival recovery under {constraint_phrase}.",
        },
        {
            "phase": "II — Measurement & representation",
            "action": (
                f"Construct spatiotemporal representations coupling {slots['feature_primary']} and "
                f"{slots['feature_secondary']} to measured telemetry envelopes"
                + (f" with tertiary coupling to {slots['feature_tertiary']}." if slots["feature_tertiary"] else ".")
            ),
            "deliverable": "Schema-aligned feature tensors preserving modality structure and failure-case labels.",
            "validation": (
                f"Label fidelity, missing-data tolerance, and representation stability when {slots['stress_primary']} occurs."
            ),
        },
        {
            "phase": "III — Reasoning & uncertainty",
            "action": (
                f"Train uncertainty-calibrated models with co-primary endpoints {bench_join}, "
                f"explicitly targeting {gap_clause or 'the mission scientific gap'}."
            ),
            "deliverable": "Versioned model artifacts with calibration reports and abstention/escalation thresholds.",
            "validation": f"{slots['benchmark_secondary']} and OOD splits tied to domain-native holdout regimes.",
        },
        {
            "phase": "IV — Domain physics & propagation",
            "action": (
                f"Model field propagation physics for {stress_join}, coupling inference to operational load spikes, "
                f"queue saturation, and degraded-mode behavior—not leaderboard-only perturbations."
            ),
            "deliverable": "Physics-aware stress harness with propagation traces and recovery transients.",
            "validation": f"Equilibrium recovery after {slots['stress_secondary']} with KPI restabilization gates.",
        },
        {
            "phase": "V — Literature gap closure",
            "action": (
                "Instrument validation for each literature weakness: co-report synchronization quality, "
                "failover recovery, and deployment KPIs under realistic load."
            ),
            "deliverable": "Gap-closure evidence ledger mapping claims to field-measured endpoints.",
            "validation": "Each gap hypothesis must fail review if degraded-mode or noisy telemetry is omitted.",
        },
        {
            "phase": "VI — Ablation & attribution",
            "action": (
                "Run controlled ablations over ingestion, representation, reasoning, and constraint-handling modules "
                "so contribution is attributable—not feature stacking."
            ),
            "deliverable": "Ablation matrix linking component removals to benchmark and deployment deltas.",
            "validation": "Mandatory comparison against strongest mission-native baselines.",
        },
        {
            "phase": "VII — Stress & robustness",
            "action": (
                f"Execute coupled failure simulations: {stress_join} combined with broker loss, packet-loss bursts, "
                f"telemetry corruption, and conflicting operator priorities."
            ),
            "deliverable": "Stress-test dossier with cascade timelines and human-system latency measurements.",
            "validation": f"Recovery transients before release; no single-metric pass under {slots['stress_primary']}.",
        },
        {
            "phase": "VIII — Deployment integration",
            "action": (
                f"Deploy behind {slots['deploy_path']}"
                + (f" via {slots['ingest_tertiary']}." if slots["ingest_tertiary"] else ".")
                + " Separate training releases from field inference with rollback-safe versioning and drift monitors."
            ),
            "deliverable": "Production integration runbook with operator escalation and audit trail.",
            "validation": f"Shadow-mode parity, failover drills, and live {constraint_phrase} compliance.",
        },
    ]


def methodology_steps(profile: str, topic: str) -> List[str]:
    return [step["action"] for step in methodology_power_steps(profile, topic)]


def methodology_narrative_prose(
    topic: str,
    profile: str,
    *,
    constraints: str = "",
    gap_contract: Optional[Dict[str, Any]] = None,
) -> str:
    """Publication-grade methodology section with phased work plan and validation gates."""
    route = resolve_coarse_agent_id(profile)
    constraint_phrase = (constraints or "").strip() or "latency, synchronization, and reliability envelopes"
    power = methodology_power_steps(route, topic, constraints=constraints, gap_contract=gap_contract)
    slots = _methodology_spec_slots(route)

    lines = [
        f"Methodology for {topic}",
        "",
        "This protocol is problem-native: each phase binds evidence acquisition, modeling, validation, "
        "and deployment realism to domain-specific operational endpoints—not generic ML workflow scaffolding.",
        "",
    ]
    current_phase = ""
    step_num = 0
    for block in power:
        phase = block["phase"]
        if phase != current_phase:
            lines.append(f"{phase}")
            current_phase = phase
        step_num += 1
        lines.append(f"{step_num}. {block['action']}")
        lines.append(f"   Deliverable: {block['deliverable']}")
        lines.append(f"   Validation: {block['validation']}")
        lines.append("")

    lines.append("Co-primary operational KPIs: " + (", ".join(str(b) for b in slots["benchmarks"][:5]) or slots["benchmark_primary"]) + ".")
    lines.append("Mandatory stress regimes: " + (", ".join(str(s) for s in slots["stress"][:5]) or slots["stress_primary"]) + ".")
    lines.append(f"Binding constraints: {constraint_phrase}.")
    return "\n".join(lines)


def deployment_prose(profile: str, topic: str) -> str:
    spec = _spec_for_profile(profile)
    infra = "; ".join(list(spec.get("infrastructure") or ())[:4])
    stress = ", ".join(list(spec.get("stress") or ())[:2])
    return (
        f"Deployment for {topic} is anchored in {infra or 'domain-native stream brokers and inference tiers'}. "
        f"Measured inference latency, broker failover, and synchronization under peak load are release gates. "
        f"Stress validation must cover {stress or 'infrastructure overload and degraded-mode recovery'}."
    )


def benchmark_prose(profile: str, topic: str) -> str:
    spec = _spec_for_profile(profile)
    metrics = ", ".join(list(spec.get("benchmarks") or ())[:5])
    return (
        f"Benchmarks for {topic} must report {metrics or 'deployment KPIs and calibrated error'} "
        "under operational envelopes—not generic offline scores alone."
    )


def stress_prose(profile: str, topic: str) -> str:
    spec = _spec_for_profile(profile)
    modes = ", ".join(list(spec.get("stress") or ())[:5])
    return (
        f"Stress testing for {topic} must simulate {modes or 'cascading operational failures'} "
        "as domain-native failure modes."
    )


def research_statement_prose(topic: str, profile: str, *, constraint_phrase: str) -> str:
    spec = _spec_for_profile(profile)
    infra = list(spec.get("infrastructure") or ())[:1]
    stress = list(spec.get("stress") or ())[:1]
    positives = list(spec.get("positive") or ())[:1]
    anchor = infra[0] if infra else (positives[0] if positives else "domain-native telemetry")
    stress_mode = stress[0] if stress else "infrastructure-stress regimes"
    return (
        f"The operational problem is to sustain decision-grade inference for {topic} when {anchor} "
        f"and field coordination pressures shift together under {constraint_phrase}. "
        f"The deployment challenge is maintaining stable, auditable behavior under {stress_mode}."
    )


def contribution_prose(topic: str, profile: str, *, gap_contract: Optional[Dict[str, Any]] = None) -> str:
    gap_contract = gap_contract or {}
    spec = _spec_for_profile(profile)
    benchmarks = list(spec.get("benchmarks") or ())[:2]
    infra = list(spec.get("infrastructure") or ())[:1]
    stress = list(spec.get("stress") or ())[:2]
    positives = [str(p).strip() for p in list(spec.get("positive") or ())[:4] if str(p).strip()]
    native_anchor = ", ".join(p.upper() if len(p) <= 4 else p for p in positives[:3])
    scientific = str(gap_contract.get("scientific_weakness") or "").strip()
    operational = str(gap_contract.get("operational_consequence") or "").strip()
    if scientific or operational:
        anchor_clause = f" through {native_anchor} integration" if native_anchor else ""
        return (
            f"The proposed work advances {topic} by closing {scientific or 'core scientific bottlenecks'} "
            f"while improving {operational or 'operational reliability'}{anchor_clause} "
            "under realistic deployment constraints."
        )
    return (
        f"The contribution integrates {native_anchor or 'domain-native operational signals'} for {topic} "
        f"with uncertainty-aware evaluation on {benchmarks[0] if benchmarks else 'deployment KPIs'}. "
        f"Deployment novelty is anchored in {infra[0] if infra else 'operational inference tiers'}. "
        f"Robustness targets {', '.join(stress) or 'rare-regime stability under load'}."
    )


def literature_gap_prose(topic: str, profile: str, clusters: str) -> str:
    spec = _spec_for_profile(profile)
    stress = list(spec.get("stress") or ())[:2]
    benchmarks = list(spec.get("benchmarks") or ())[:1]
    return (
        f"Literature on {topic} clusters around {clusters}. Prior work emphasizes methodological benchmarks, "
        f"but deployment literature shows gaps in {', '.join(stress) or 'operational stress coupling'} "
        f"and {benchmarks[0] if benchmarks else 'field KPI'} validation under realistic load."
    )
