"""
ORION X — canonical domain registrations for all registry families and routing surfaces.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional, Tuple

from config.orion_x_domain_registry import (
    DOMAIN_ALIAS_GROUPS,
    DOMAIN_LOCK_DEFAULTS,
    UNRESOLVED_DOMAIN,
    _BASE_DOMAIN_ALIAS_GROUPS,
    _EXACT_DOMAIN_LOOKUP,
    domain_lock_defaults as _registry_domain_lock_defaults,
    resolve_domain_family,
)

IMMUTABILITY_PROFILES: Tuple[str, ...] = (
    "aviation",
    "industrial",
    "cyber",
    "medical_imaging",
    "computer_vision",
    "maritime",
    "disaster",
    "forecasting",
    "weather",
    "airport_logistics",
    "transportation",
    "energy",
    "agriculture",
    "environmental",
    "space",
    "general",
)

REGISTRY_FAMILY_ALIASES: Dict[str, str] = {
    "maritime_autonomy": "ocean_marine",
    "maritime_intelligence": "ocean_marine",
    "disaster_intelligence": "construction_infrastructure",
}

_PROFILE_KEYWORDS: Dict[str, Tuple[str, ...]] = {
    "airport_logistics": (
        "baggage",
        "conveyor",
        "rfid",
        "bhs",
        "ground handling",
        "terminal transfer",
        "luggage",
        "sortation",
    ),
    "disaster": (
        "earthquake",
        "seismic",
        "aftershock",
        "rescue",
        "rubble",
        "disaster response",
        "infrastructure collapse",
    ),
    "weather": (
        "blizzard",
        "snowfall",
        "black ice",
        "weather radar",
        "road condition",
        "precipitation",
        "nowcast",
    ),
    "maritime": (
        "maritime",
        "vessel",
        "ais",
        "shipping",
        "harbor",
        ),
    "aviation": (
        "aviation",
        "aircraft",
        "airspace",
        "atc",
        "flight",
        "airport",
        "uav",
        "drone",
        "aerospace",
        "propulsion",
        "runway",
    ),
    "industrial": (
        "industrial",
        "manufacturing",
        "factory",
        "phm",
        "predictive maintenance",
        "turbine",
        "plc",
        "scada",
        "supply chain",
        "warehouse",
        "robotics",
        "gmp",
        "pharmaceutical",
        "batch deviation",
        "batch record",
        "pharma manufacturing",
    ),
    "cyber": (
        "cyber",
        "security",
        "malware",
        "intrusion",
        "soc",
        "threat",
        "vulnerability",
        "zero trust",
        "siem",
    ),
    "medical_imaging": (
        "medical",
        "radiology",
        "mammograph",
        "ct scan",
        "mri",
        "pacs",
        "dicom",
        "pathology imaging",
        "clinical imaging",
    ),
    "maritime": (
        "maritime",
        "vessel",
        "shipping",
        "harbor berth",
        "ais",
        "nautical",
        "marine traffic",
    ),
    "disaster": (
        "earthquake",
        "seismic",
        "disaster",
        "rescue",
        "wildfire",
        "flood response",
        "emergency",
        "humanitarian",
    ),
    "forecasting": (
        "forecast",
        "time series",
        "demand planning",
        "weather prediction",
        "seasonality",
        "horizon",
    ),
    "transportation": (
        "traffic signal",
        "transit",
        "railway",
        "rail",
        "metro",
        "train separation",
        "corridor congestion",
        "signaling block",
        "platform crowding",
        "highway",
        "intersection",
    ),
    "energy": (
        "grid",
        "voltage",
        "substation",
        "renewable",
        "solar inverter",
        "wind turbine",
        "pipeline leak",
        "electrolyzer",
        "hydrogen",
        "power flow",
        "electricity market",
        "curtailment",
        "frequency response",
    ),
    "agriculture": (
        "crop yield",
        "precision agriculture",
        "soil moisture",
        "dairy herd",
        "lameness",
        "farm aisle",
        "livestock",
        "herd",
    ),
    "environmental": (
        "forest carbon",
        "carbon stock",
        "multispectral",
        "conservation",
        "ecosystem",
        "biodiversity",
        "water treatment",
        "chlorine dosage",
        "municipal water",
    ),
    "space": (
        "space debris",
        "orbit collision",
        "leo constellation",
        "conjunction assessment",
        "maneuver planning",
        "orbital",
        "satellite tracking",
    ),
    "computer_vision": (
        "computer vision",
        "object detection",
        "image segmentation",
        "semantic segmentation",
        "visual inspection",
        "bounding box",
        "convnet",
        "yolo",
        "opencv",
        "multi-camera",
        "camera feed",
        "video analytics",
        "visual recognition",
        "image classification",
        "depth estimation",
        "pose estimation",
        "optical flow",
    ),
}

# Slug-token rules: map registry family names to coarse profiles without per-family hardcoding.
_FAMILY_SLUG_PROFILE_RULES: Tuple[Tuple[Tuple[str, ...], str], ...] = (
    (("computer_vision", "opencv", "object_detection", "segmentation", "detection", "recognition"), "computer_vision"),
    (("cyber", "security", "malware", "threat", "intrusion", "ransomware", "phishing"), "cyber"),
    (("medical", "radiology", "pathology", "clinical", "health", "neurology", "veterinary", "oncology", "hepatology", "dermatology", "cardio", "mammograph"), "medical_imaging"),
    (("aviation", "aircraft", "airspace", "aerospace", "atm", "uav", "drone"), "aviation"),
    (("maritime", "ocean", "marine", "vessel", "port", "harbor", "shipping", "nautical"), "maritime"),
    (("airport", "baggage", "ground_handling"), "airport_logistics"),
    (("earthquake", "seismic", "wildfire", "flood", "rescue", "disaster"), "disaster"),
    (("weather", "climate", "atmospheric", "hydrology", "meteorol"), "weather"),
    (("forecast", "demand", "time_series"), "forecasting"),
    (("retail", "commerce", "shelf", "store", "customer"), "forecasting"),
    (("oncology", "cancer", "tumor", "carcinoma", "pulmonology", "lung"), "medical_imaging"),
    (("space", "orbit", "debris", "satellite", "leo", "conjunction", "aerospace"), "space"),
    (("transit", "traffic", "rail", "railway", "metro", "signaling", "highway", "mobility", "accident", "crash", "collision", "pedestrian", "telematics"), "transportation"),
    (("sepsis", "icu", "trauma", "stroke", "triage", "hospital bed", "readmission"), "medical_imaging"),
    (("ransomware", "insider threat", "misconfiguration", "prompt injection", "llm ops", "rag "), "cyber"),
    (("carbon accounting", "scope 3", "ghg", "emissions inventory"), "environmental"),
    (("energy", "grid", "power", "wind", "solar", "hydrogen", "electrolyzer", "inverter", "turbine", "pipeline", "utility", "substation"), "energy"),
    (("agriculture", "crop", "dairy", "farm", "viticulture", "herd", "livestock", "soil"), "agriculture"),
    (("forest", "biodiversity", "ecology", "conservation", "carbon_stock"), "environmental"),
    (("water", "hydrology", "treatment", "chlorine", "municipal"), "environmental"),
    (("education", "learning", "lms", "dropout", "student"), "forecasting"),
    (("insurance", "claims", "aerial damage"), "disaster"),
    (("legal", "judicial", "court", "governance", "policy", "contract"), "forecasting"),
    (("telecom", "network", "wireless", "5g", "6g"), "forecasting"),
    (("mining", "industrial", "manufacturing", "factory", "semiconductor", "robotics", "warehouse", "pharma", "construction", "textile", "glass", "hvac", "scada", "plc", "nuclear"), "industrial"),
    (("archaeolog", "quantum", "robot"), "industrial"),
)


def _infer_profile_from_family_slug(family: str) -> str:
    """Derive immutability profile from canonical family slug tokens."""
    slug = canonical_registry_family(family).lower()
    blob = f"{slug} {slug.replace('_', ' ')}"
    best_profile = ""
    best_score = 0
    for tokens, profile in _FAMILY_SLUG_PROFILE_RULES:
        score = sum(1 for token in tokens if token in blob)
        if score > best_score:
            best_score = score
            best_profile = profile
    if best_profile:
        return best_profile
    if slug in DOMAIN_ALIAS_GROUPS:
        return "general"
    return "general"

_PUBLICATION_LABEL_OVERRIDES: Dict[str, Dict[str, str]] = {
    "aviation_intelligence": {
        "primary_domain": "Aviation Operational Systems",
        "subdomain": "Real-Time Air Traffic Congestion Prediction",
        "application_domain": "Weather-Aware Flight Path Optimization and Airspace Coordination",
    },
    "industrial_phm": {
        "primary_domain": "Industrial Predictive Maintenance",
        "subdomain": "Vibration and Thermal Anomaly Detection",
        "application_domain": "Plant-Wide Asset Reliability and Downtime Reduction",
    },
    "pharma_manufacturing": {
        "primary_domain": "Pharmaceutical Manufacturing Operations",
        "subdomain": "Deviation Detection on Regulated Manufacturing Lines",
        "application_domain": "Batch Record Compliance and Line Stop Prevention",
    },
    "cybersecurity": {
        "primary_domain": "Cybersecurity Operations",
        "subdomain": "SOC Alert Triage and Incident Correlation",
        "application_domain": "Enterprise Security Telemetry Fusion",
    },
    "medical_imaging": {
        "primary_domain": "Clinical Imaging Operations",
        "subdomain": "Radiology Workflow and Lesion Detection",
        "application_domain": "Multi-Site Screening Harmonization",
    },
    "ocean_marine": {
        "primary_domain": "Maritime Operational Systems",
        "subdomain": "AIS Fusion and Route Optimization",
        "application_domain": "Coastal Shipping Lane Coordination",
    },
    "forecasting": {
        "primary_domain": "Spatiotemporal Operational Forecasting",
        "subdomain": "Horizon-Aware Prediction Under Uncertainty",
        "application_domain": "Operational Planning and Resource Allocation",
    },
}


def canonical_registry_family(family: str) -> str:
    key = str(family or "").strip().lower()
    return REGISTRY_FAMILY_ALIASES.get(key, key)


def _humanize_family(family: str) -> str:
    try:
        from config.orion_x_domain_family_titles import whole_word_title_for_family

        return whole_word_title_for_family(canonical_registry_family(family))
    except ImportError:
        pass
    return " ".join(part.capitalize() for part in canonical_registry_family(family).split("_") if part)


def _infer_immutability_profile(family: str) -> str:
    canon = canonical_registry_family(family)
    slug_profile = _infer_profile_from_family_slug(canon)
    blob = f"{canon} {canon.replace('_', ' ')}"
    base_aliases = _BASE_DOMAIN_ALIAS_GROUPS.get(canon) or _BASE_DOMAIN_ALIAS_GROUPS.get(family) or ()
    blob = f"{blob} {' '.join(base_aliases[:12])}"
    scores: Dict[str, int] = {}
    for profile, keys in _PROFILE_KEYWORDS.items():
        score = 0
        for key in keys:
            if key in blob:
                score += 1
        if score:
            scores[profile] = score
    if scores:
        keyword_profile = max(scores.items(), key=lambda item: (item[1], item[0]))[0]
        if scores[keyword_profile] >= 2:
            return keyword_profile
        if scores[keyword_profile] > scores.get(slug_profile, 0):
            return keyword_profile
    return slug_profile


_IMMUTABILITY_PROFILE_OVERRIDES: Dict[str, str] = {
    "airport_operations": "airport_logistics",
    "ground_handling": "airport_logistics",
    "baggage_handling": "airport_logistics",
    "pharma_manufacturing": "industrial",
    "pharmaceutical_engineering": "industrial",
    "autonomous_vehicles": "industrial",
    "geology_mining": "disaster",
    "mining_predictive_maintenance": "industrial",
    "computer_vision": "computer_vision",
    "computer_vision_research": "computer_vision",
    "retail_business": "forecasting",
    "oncology": "medical_imaging",
    "pulmonology": "medical_imaging",
    "dermatology": "medical_imaging",
    "crop_disease": "agriculture",
    "construction_safety": "industrial",
    "biodiversity_monitoring": "environmental",
    "illumination_engineering": "computer_vision",
    "robotics": "industrial",
    "traffic_safety": "transportation",
    "pedestrian_safety": "transportation",
    "vehicular_telematics": "transportation",
    "driver_monitoring_systems": "transportation",
    "intersection_traffic_control": "transportation",
    "fleet_collision_prediction": "transportation",
    "railway_grade_crossing_safety": "transportation",
    "maritime_collision_avoidance": "maritime",
    "bicycle_mobility_safety": "transportation",
    "work_zone_traffic_safety": "transportation",
    "impaired_driving_detection": "transportation",
    "highway_incident_detection": "transportation",
    "parking_occupancy_analytics": "transportation",
    "micromobility_operations": "transportation",
    "autonomous_vehicle_safety": "transportation",
    "traffic_emissions_modeling": "transportation",
    "black_box_event_reconstruction": "transportation",
    "license_plate_analytics": "transportation",
    "speed_enforcement_analytics": "transportation",
    "pavement_condition_survey": "transportation",
    "snow_removal_operations": "transportation",
    "bus_network_headway": "transportation",
    "rail_delay_root_cause": "transportation",
    "transit_fare_evasion": "transportation",
    "cardiac_arrest_prediction": "medical_imaging",
    "neonatal_sepsis_screening": "medical_imaging",
    "radiology_dose_optimization": "medical_imaging",
    "genomic_variant_interpretation": "medical_imaging",
    "carbon_capture_operations": "energy",
    "offshore_wind_availability": "energy",
    "substation_transformer_health": "energy",
    "5g_network_slice_ops": "forecasting",
    "data_center_cooling_ops": "industrial",
    "pcb_defect_aoi": "industrial",
    "oil_well_integrity": "industrial",
    "mining_ventilation_control": "industrial",
    "construction_worker_safety": "industrial",
    "bridge_structural_monitoring": "disaster",
    "river_basin_flood_ops": "disaster",
    "forest_fire_fuel_management": "disaster",
    "news_misinformation_detection": "cyber",
    "legal_contract_clause_risk": "forecasting",
    "maritime_piracy_risk": "maritime",
    "drone_airspace_compliance": "aviation",
    "airline_revenue_management": "aviation",
    "trauma_triage_prediction": "disaster",
    "sepsis_early_prediction": "medical_imaging",
    "icu_mortality_risk": "medical_imaging",
    "stroke_outcome_prediction": "medical_imaging",
    "hospital_bed_occupancy": "forecasting",
    "ransomware_soc_analytics": "cyber",
    "insider_threat_analytics": "cyber",
    "cloud_misconfiguration_detection": "cyber",
    "ot_ics_security": "cyber",
    "enterprise_llm_operations": "forecasting",
    "grid_frequency_control": "energy",
    "enterprise_carbon_accounting": "environmental",
    "wildfire_smoke_forecast": "disaster",
    "landslide_early_warning": "disaster",
    "dam_safety_monitoring": "disaster",
    "pipeline_leak_detection": "industrial",
    "airport_delay_prediction": "aviation",
    "port_congestion_analytics": "maritime",
    "urban_transit": "transportation",
    "railway_engineering": "transportation",
    "rail_transit_systems": "transportation",
    "highway_engineering": "weather",
    "energy_systems": "energy",
    "renewable_wind": "energy",
    "renewable_solar": "energy",
    "hydrogen_energy": "energy",
    "oil_gas_energy": "energy",
    "distribution_grid": "energy",
    "price_optimization": "forecasting",
    "forest_management": "environmental",
    "agriculture_food": "agriculture",
    "dairy_science": "agriculture",
    "space_debris": "space",
    "satellite_earth_observation": "space",
    "aerospace_propulsion": "aviation",
    "last_mile_delivery": "aviation",
    "education_learning": "forecasting",
    "water_utilities": "environmental",
    "audio_sensing": "energy",
    "building_automation": "industrial",
    "nuclear_anomaly_detection": "industrial",
    "aerial_monitoring": "disaster",
    "flood_risk": "disaster",
    "legal_governance": "forecasting",
    "insurance_claims": "disaster",
    "ev_battery_systems": "industrial",
    "cps_scada": "industrial",
    "fisheries": "maritime",
    "electric_vehicles": "industrial",
    "wildfire_intelligence": "disaster",
    "pathology_ai": "medical_imaging",
    "semiconductor_computer_vision": "industrial",
    "gis_urban_planning": "disaster",
    "stream_processing": "aviation",
    "tsunami_warning": "cyber",
    "viticulture": "agriculture",
    "emergency_medicine": "disaster",
    "environmental_monitoring": "environmental",
    "defense_computer_vision": "computer_vision",
    "pulmonology": "medical_imaging",
}


def _load_snapshot_profiles() -> Dict[str, str]:
    path = Path(__file__).resolve().parent / "specific_domain_names.json"
    if not path.is_file():
        return {}
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    out: Dict[str, str] = {}
    for family, row in (payload.get("families") or {}).items():
        profile = str((row or {}).get("immutability_profile") or "").strip()
        if profile:
            out[canonical_registry_family(family)] = profile
    return out


_SNAPSHOT_PROFILES = _load_snapshot_profiles()

REGISTRY_FAMILY_TO_IMMUTABILITY_PROFILE: Dict[str, str] = {}
for _family in DOMAIN_ALIAS_GROUPS:
    _canon = canonical_registry_family(_family)
    if _canon in _SNAPSHOT_PROFILES:
        REGISTRY_FAMILY_TO_IMMUTABILITY_PROFILE[_canon] = _SNAPSHOT_PROFILES[_canon]
    elif _canon not in REGISTRY_FAMILY_TO_IMMUTABILITY_PROFILE:
        REGISTRY_FAMILY_TO_IMMUTABILITY_PROFILE[_canon] = _infer_immutability_profile(_canon)

REGISTRY_FAMILY_TO_IMMUTABILITY_PROFILE.update(_IMMUTABILITY_PROFILE_OVERRIDES)
for _family, _profile in list(REGISTRY_FAMILY_TO_IMMUTABILITY_PROFILE.items()):
    if _profile == "general":
        REGISTRY_FAMILY_TO_IMMUTABILITY_PROFILE[_family] = _infer_profile_from_family_slug(_family)


def immutability_profile_for_family(family: str) -> str:
    canon = canonical_registry_family(family)
    profile = REGISTRY_FAMILY_TO_IMMUTABILITY_PROFILE.get(canon, "")
    if profile and profile != "general":
        return profile
    inferred = _infer_immutability_profile(canon)
    if inferred != "general":
        return inferred
    return _infer_profile_from_family_slug(canon)


def _publication_labels_for_family(family: str) -> Dict[str, str]:
    canon = canonical_registry_family(family)
    override = _PUBLICATION_LABEL_OVERRIDES.get(canon)
    if override:
        return dict(override)
    title = _humanize_family(canon)
    profile = immutability_profile_for_family(canon)
    profile_title = profile.replace("_", " ").title()
    return {
        "primary_domain": f"{title} Operational Systems",
        "subdomain": f"{title} Process Modeling",
        "application_domain": f"Field-Deployed {title} Operations and Validation",
    }


FAMILY_PUBLICATION_LABELS: Dict[str, Dict[str, str]] = {
    family: _publication_labels_for_family(family) for family in DOMAIN_ALIAS_GROUPS
}


def publication_labels_for_family(family: str) -> Dict[str, str]:
    canon = canonical_registry_family(family)
    return dict(FAMILY_PUBLICATION_LABELS.get(canon) or _publication_labels_for_family(canon))


def list_domain_families_whole_words() -> List[Dict[str, str]]:
    """Return every routable registry family with whole-word title and immutability profile."""
    from config.orion_x_domain_family_titles import DOMAIN_FAMILY_WHOLE_WORD_TITLES, whole_word_title_for_family

    rows: List[Dict[str, str]] = []
    for registry_key in sorted(DOMAIN_ALIAS_GROUPS.keys()):
        canon = canonical_registry_family(registry_key)
        rows.append(
            {
                "registry_key": canon,
                "whole_word_title": DOMAIN_FAMILY_WHOLE_WORD_TITLES.get(canon)
                or whole_word_title_for_family(canon),
                "immutability_profile": immutability_profile_for_family(canon),
            }
        )
    return rows


def _synthetic_lock_defaults(family: str) -> Dict[str, Any]:
    title = _humanize_family(family)
    slug = canonical_registry_family(family)
    return {
        "scalability_assumptions": [f"{slug}_workload_growth", "multi_site_scaling"],
        "systems_engineering_assumptions": [f"{title.lower()}_operational_stack"],
        "deployment_constraints": [f"{slug}_latency_and_safety_constraints"],
        "communication_assumptions": [f"{slug}_sensor_and_control_feedback"],
        "compute_constraints": [f"{slug}_edge_and_cloud_budget"],
        "regulatory_constraints": [f"{slug}_domain_compliance"],
        "scientific_compatibility_family": f"{slug}_operational_systems",
    }


COMPLETE_DOMAIN_LOCK_DEFAULTS: Dict[str, Dict[str, Any]] = {}
for _family in DOMAIN_ALIAS_GROUPS:
    _canon = canonical_registry_family(_family)
    if _canon in COMPLETE_DOMAIN_LOCK_DEFAULTS:
        continue
    COMPLETE_DOMAIN_LOCK_DEFAULTS[_canon] = dict(
        DOMAIN_LOCK_DEFAULTS.get(_canon)
        or DOMAIN_LOCK_DEFAULTS.get(_family)
        or _synthetic_lock_defaults(_canon)
    )


def domain_lock_defaults_for_family(family: str) -> Dict[str, Any]:
    canon = canonical_registry_family(family)
    if canon in COMPLETE_DOMAIN_LOCK_DEFAULTS:
        row = COMPLETE_DOMAIN_LOCK_DEFAULTS[canon]
        return {
            "scalability_assumptions": list(row.get("scalability_assumptions") or []),
            "systems_engineering_assumptions": list(row.get("systems_engineering_assumptions") or []),
            "deployment_constraints": list(row.get("deployment_constraints") or []),
            "communication_assumptions": list(row.get("communication_assumptions") or []),
            "compute_constraints": list(row.get("compute_constraints") or []),
            "regulatory_constraints": list(row.get("regulatory_constraints") or []),
            "scientific_compatibility_family": str(row.get("scientific_compatibility_family") or canon),
        }
    return _registry_domain_lock_defaults(canon)


@dataclass(frozen=True)
class DomainSurfaceRegistration:
    surface: str
    canonical_family: str
    immutability_profile: str
    publication_labels: Dict[str, str]
    lock_defaults: Dict[str, Any]


def all_surface_registrations() -> Iterator[DomainSurfaceRegistration]:
    for surface, family in sorted(_EXACT_DOMAIN_LOOKUP.items()):
        canon = canonical_registry_family(family)
        yield DomainSurfaceRegistration(
            surface=surface,
            canonical_family=canon,
            immutability_profile=immutability_profile_for_family(canon),
            publication_labels=publication_labels_for_family(canon),
            lock_defaults=domain_lock_defaults_for_family(canon),
        )


def registration_summary() -> Dict[str, Any]:
    families = sorted({canonical_registry_family(f) for f in DOMAIN_ALIAS_GROUPS})
    by_profile: Dict[str, int] = {}
    for family in families:
        profile = immutability_profile_for_family(family)
        by_profile[profile] = by_profile.get(profile, 0) + 1
    return {
        "canonical_families": len(families),
        "routing_surfaces": len(_EXACT_DOMAIN_LOOKUP),
        "expanded_alias_rows": sum(len(v) for v in DOMAIN_ALIAS_GROUPS.values()),
        "families_by_immutability_profile": by_profile,
        "immutability_profiles": list(IMMUTABILITY_PROFILES),
    }


def resolve_registration(topic: str, ontology_lock: Optional[Dict[str, Any]] = None) -> Tuple[str, str]:
    family = resolve_domain_family(topic, ontology_lock)
    if family == UNRESOLVED_DOMAIN:
        return UNRESOLVED_DOMAIN, "general"
    canon = canonical_registry_family(family)
    return canon, immutability_profile_for_family(canon)
