"""
ORION X — programmatic domain families to reach world-scale registry counts (default 2000).

Families are generated from sector×capability and discipline×application grids, deduped
against the core + global + extended registry. Titles are whole-word phrases suitable
for reviewer-facing domain locks.
"""

from __future__ import annotations

import os
import re
from typing import Dict, Iterable, Set, Tuple

FamilyAliases = Dict[str, Tuple[str, ...]]
FamilyTitles = Dict[str, str]

_DEFAULT_TARGET = 2000


def _target_count() -> int:
    raw = str(os.environ.get("ORION_DOMAIN_TARGET_COUNT") or _DEFAULT_TARGET).strip()
    try:
        return max(1000, int(raw))
    except ValueError:
        return _DEFAULT_TARGET


def _slug(text: str) -> str:
    out = re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")
    return out[:80] if len(out) > 80 else out


def _title_words(slug: str) -> str:
    parts = [p for p in slug.split("_") if p]
    acronyms = {"ai", "ml", "nlp", "iot", "5g", "6g", "rfid", "gis", "soc", "icu", "api", "sql", "gpu", "hpc", "cfd", "vr", "ar", "ui", "ux", "ev", "pv", "lng", "hvac", "bim", "plc", "scada"}
    words = []
    for p in parts:
        if p in acronyms or (p.isdigit() and len(p) <= 3):
            words.append(p.upper())
        else:
            words.append(p.capitalize())
    return " ".join(words)


def _aliases_for(key: str, title: str, *keywords: str) -> Tuple[str, ...]:
    base = (
        title.lower(),
        f"{title.lower()} systems",
        f"{title.lower()} intelligence",
        f"{title.lower()} analytics",
        key.replace("_", " "),
    )
    return tuple(dict.fromkeys([*base, *(k.lower().strip() for k in keywords if k)]))


# Sector × operational capability (high diversity, operationally native phrasing)
_SECTORS: Tuple[str, ...] = (
    "aerospace", "aviation", "airport", "airline", "satellite", "spaceport", "defense", "naval", "submarine",
    "maritime", "port", "shipping", "fishery", "offshore", "coastal", "hydroelectric", "nuclear", "thermal", "solar",
    "wind", "battery", "hydrogen", "grid", "microgrid", "substation", "pipeline", "refinery", "lng", "mining",
    "quarry", "steel", "aluminum", "cement", "glass", "chemical", "pharma", "biotech", "medical_device", "hospital",
    "clinic", "laboratory", "blood_bank", "pharmacy", "insurance", "banking", "capital_markets", "mortgage", "retail",
    "grocery", "ecommerce", "warehouse", "logistics", "rail", "metro", "bus", "highway", "bridge", "tunnel", "parking",
    "micromobility", "automotive", "fleet", "construction", "building", "campus", "stadium", "hotel", "restaurant",
    "air_quality", "water_utility", "wastewater", "stormwater", "wildfire", "flood", "earthquake", "volcano",
    "agriculture", "vineyard", "dairy", "livestock", "greenhouse", "forest", "wetland", "biodiversity", "museum",
    "library", "university", "school", "prison", "police", "fire", "ems", "court", "tax", "election", "border",
    "customs", "cyber", "cloud", "datacenter", "telecom", "fiber", "broadcast", "semiconductor", "fab", "pcb",
    "robotics", "drone", "autonomous", "warehouse_robot", "textile", "food_plant", "cold_chain", "brewery",
    "cosmetics", "luxury", "fashion", "media", "gaming", "streaming", "advertising", "legal", "patent", "grant",
    "research", "observatory", "accelerator", "quantum", "materials", "polymer", "ceramic", "metallurgy", "geology",
    "archaeology", "heritage", "tourism", "cruise", "theme_park", "casino", "real_estate", "property", "hvac",
    "elevator", "smart_city", "digital_twin", "humanitarian", "refugee", "public_health", "epidemic", "veterinary",
    "dental", "oncology", "cardiology", "neurology", "psychiatry", "radiology", "pathology", "genomics", "proteomics",
)

_CAPABILITIES: Tuple[str, ...] = (
    "predictive_maintenance", "anomaly_detection", "digital_twin", "process_control", "quality_inspection",
    "safety_analytics", "emissions_monitoring", "asset_tracking", "workforce_safety", "cyber_resilience",
    "energy_optimization", "demand_forecasting", "risk_scoring", "root_cause_analysis", "scheduling_optimization",
    "sensor_fusion", "computer_vision", "signal_diagnostics", "calibration_monitoring", "compliance_auditing",
)

_DISCIPLINES: Tuple[str, ...] = (
    "clinical", "epidemiologic", "genomic", "proteomic", "metabolomic", "neuro", "cardio", "oncologic", "pulmonary",
    "renal", "hepatic", "orthopedic", "dermatologic", "ophthalmic", "dental", "veterinary", "plant", "soil", "marine",
    "atmospheric", "hydrologic", "seismic", "volcanic", "glacial", "ecologic", "economic", "financial", "actuarial",
    "logistic", "manufacturing", "robotic", "aerial", "subsurface", "urban", "rural", "molecular", "cellular",
    "statistical", "probabilistic", "geospatial", "spectral", "acoustic", "thermal", "fluid", "structural",
)

_APPLICATIONS: Tuple[str, ...] = (
    "monitoring", "forecasting", "diagnostics", "optimization", "control", "inspection", "mapping", "tracking",
    "scheduling", "planning", "risk_assessment", "quality_assurance", "surveillance", "characterization",
    "triage", "screening", "survival_modeling", "calibration", "anomaly_screening", "capacity_planning",
)

# Curated high-value pairs (always registered if missing)
_CURATED: Tuple[Tuple[str, str, str], ...] = (
    ("traffic_safety_research", "Traffic Safety Research", "road safety research"),
    ("accident_injury_analytics", "Accident Injury Analytics", "injury severity accident"),
    ("road_network_risk", "Road Network Risk Analytics", "road network risk"),
    ("vehicle_dynamics_safety", "Vehicle Dynamics Safety", "vehicle dynamics crash"),
    ("public_transport_safety", "Public Transport Safety", "public transport passenger safety"),
)


def _iter_generated_specs() -> Iterable[Tuple[str, str, Tuple[str, ...]]]:
    for key, title, kw in _CURATED:
        yield key, title, (kw,)

    for sector in _SECTORS:
        sector_title = _title_words(sector)
        for cap in _CAPABILITIES:
            key = _slug(f"{sector}_{cap}")
            if len(key) < 6:
                continue
            cap_title = _title_words(cap)
            title = f"{sector_title} {cap_title}"
            kw1 = f"{sector.replace('_', ' ')} {cap.replace('_', ' ')}"
            kw2 = f"{title.lower()} operations"
            yield key, title, (kw1, kw2, sector, cap.replace("_", " "))

    for disc in _DISCIPLINES:
        disc_title = _title_words(disc)
        for app in _APPLICATIONS:
            key = _slug(f"{disc}_{app}")
            if len(key) < 6:
                continue
            app_title = _title_words(app)
            title = f"{disc_title} {app_title}"
            kw1 = f"{disc.replace('_', ' ')} {app.replace('_', ' ')}"
            yield key, title, (kw1, disc, app.replace("_", " "))


def scaled_domain_families(
    existing_keys: Iterable[str],
    *,
    target: int | None = None,
) -> Tuple[FamilyAliases, FamilyTitles]:
    """
    Return (alias_groups, titles) for families not in existing_keys until combined count >= target.
    """
    goal = target if target is not None else _target_count()
    existing: Set[str] = {str(k).strip().lower() for k in existing_keys if k}
    if len(existing) >= goal:
        return {}, {}

    needed = goal - len(existing)
    aliases_out: FamilyAliases = {}
    titles_out: FamilyTitles = {}

    for key, title, keywords in _iter_generated_specs():
        if key in existing or key in aliases_out:
            continue
        if key in {"unresolved_domain", "general", "forecasting"}:
            continue
        aliases_out[key] = _aliases_for(key, title, *keywords)
        titles_out[key] = title
        if len(aliases_out) >= needed:
            break

    return aliases_out, titles_out


# Module-level cache (built once per process from registry keys supplied at merge time)
_SCALED_ALIASES: FamilyAliases = {}
_SCALED_TITLES: FamilyTitles = {}


def register_scaled_families(existing_keys: Iterable[str], *, target: int | None = None) -> int:
    """Populate module cache; returns number of scaled families added."""
    global _SCALED_ALIASES, _SCALED_TITLES
    aliases, titles = scaled_domain_families(existing_keys, target=target)
    _SCALED_ALIASES = aliases
    _SCALED_TITLES = titles
    return len(aliases)


SCALED_DOMAIN_ALIAS_GROUPS: FamilyAliases = {}
SCALED_DOMAIN_FAMILY_TITLES: FamilyTitles = {}


def merge_scaled_into_registry(base_groups: Dict[str, Tuple[str, ...]]) -> int:
    """Register scaled families into base_groups; returns count added."""
    global SCALED_DOMAIN_ALIAS_GROUPS, SCALED_DOMAIN_FAMILY_TITLES
    aliases, titles = scaled_domain_families(base_groups.keys())
    SCALED_DOMAIN_ALIAS_GROUPS = aliases
    SCALED_DOMAIN_FAMILY_TITLES = titles
    for key, value in aliases.items():
        base_groups[key] = value
    return len(aliases)
