#!/usr/bin/env python3
"""Generate config/orion_x_domain_family_titles.py — whole-word labels for every registry family."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

scripts_dir = Path(__file__).resolve().parent
if str(scripts_dir) not in sys.path:
    sys.path.insert(0, str(scripts_dir))

from build_global_domain_taxonomy import GLOBAL_DOMAIN_SPECS  # noqa: E402
from taxonomy_expansion_catalog import expansion_family_specs  # noqa: E402

_SUFFIXES = (
    " systems",
    " intelligence",
    " analytics",
    " modeling",
    " monitoring",
    " optimization",
    " forecasting",
    " simulation",
)

_ACRONYMS = {
    "ai",
    "ml",
    "nlp",
    "iot",
    "5g",
    "6g",
    "rfid",
    "gis",
    "soc",
    "icu",
    "nicu",
    "api",
    "sql",
    "gpu",
    "cpu",
    "hpc",
    "cfd",
    "bmp",
    "aqi",
    "wdm",
    "mqtt",
    "etl",
    "gwas",
    "ivf",
    "gmp",
    "fda",
    "ocr",
    "asr",
    "tts",
    "xai",
    "gnn",
    "cabg",
    "ent",
    "lms",
    "hvac",
    "bim",
    "plc",
    "scada",
    "sdn",
    "qos",
    "atc",
    "mri",
    "ct",
    "ecg",
    "ads-b",
    "ap",
    "ar",
    "vr",
    "mr",
    "ui",
    "ux",
    "devsecops",
    "devops",
}

# Curated whole-word titles for core operational registry families.
_CORE_OPERATIONAL_TITLES: Dict[str, str] = {
    "aviation_intelligence": "Aviation Intelligence",
    "medical_imaging": "Medical Imaging",
    "computer_vision": "Computer Vision",
    "cybersecurity": "Cybersecurity",
    "construction_infrastructure": "Construction and Smart Infrastructure",
    "traffic_safety": "Traffic Safety and Road Accident Analytics",
    "energy_systems": "Energy Systems",
    "agriculture_food": "Agriculture and Food Systems",
    "ocean_marine": "Maritime Operations",
    "legal_governance": "Legal and Governance",
    "government_policy": "Government Policy",
    "retail_business": "Retail and Commerce",
    "industrial_phm": "Industrial Predictive Maintenance",
    "telecom_systems": "Telecommunications Systems",
    "multimodal_ai": "Multimodal AI",
    "reinforcement_learning": "Reinforcement Learning",
    "urban_transit": "Urban Transit",
    "highway_engineering": "Highway Engineering",
}


def _collect_spec_titles() -> Dict[str, str]:
    out: Dict[str, str] = {}
    for key, title, _keywords in [*GLOBAL_DOMAIN_SPECS, *expansion_family_specs()]:
        out[str(key).strip().lower()] = str(title).strip()
    return out


def _smart_title(text: str) -> str:
    words = re.split(r"(\s+|-)", text.strip())
    parts: List[str] = []
    for w in words:
        if not w or w.isspace():
            parts.append(w)
            continue
        wl = w.lower()
        if wl in _ACRONYMS:
            parts.append(w.upper() if wl != "ads-b" else "ADS-B")
        elif wl.isdigit() or (len(wl) <= 3 and wl.isalnum() and any(c.isdigit() for c in wl)):
            parts.append(w.upper())
        else:
            parts.append(w.capitalize())
    return "".join(parts).strip()


def _title_from_slug(key: str) -> str:
    return _smart_title(key.replace("_", " "))


def _title_from_aliases(key: str, aliases: Sequence[str]) -> str:
    slug_surface = key.replace("_", " ").lower()
    for alias in aliases:
        low = " ".join(str(alias or "").lower().split())
        if not low or low == slug_surface:
            continue
        trimmed = low
        for suf in _SUFFIXES:
            if trimmed.endswith(suf):
                trimmed = trimmed[: -len(suf)].strip()
                break
        if len(trimmed.split()) >= 2:
            return _smart_title(trimmed)
    return _title_from_slug(key)


def _load_json_base_names() -> Dict[str, str]:
    path = ROOT / "config" / "specific_domain_names.json"
    if not path.is_file():
        return {}
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    out: Dict[str, str] = {}
    for family, row in (payload.get("families") or {}).items():
        names = list((row or {}).get("base_specific_names") or [])
        if names:
            first = str(names[0]).strip()
            if first:
                out[str(family).strip().lower()] = _title_from_aliases(str(family), (first,))
    return out


def build_family_titles() -> Dict[str, str]:
    from config.orion_x_domain_registry import DOMAIN_ALIAS_GROUPS
    from config.orion_x_extended_domain_families import EXTENDED_DOMAIN_FAMILY_TITLES
    from config.orion_x_scaled_domain_families import SCALED_DOMAIN_FAMILY_TITLES
    from config.orion_x_global_domain_taxonomy import GLOBAL_DOMAIN_ALIAS_GROUPS

    spec_titles = _collect_spec_titles()
    json_titles = _load_json_base_names()
    titles: Dict[str, str] = {}

    for family in sorted(DOMAIN_ALIAS_GROUPS.keys()):
        key = str(family).strip().lower()
        if key in EXTENDED_DOMAIN_FAMILY_TITLES:
            titles[key] = EXTENDED_DOMAIN_FAMILY_TITLES[key]
            continue
        if key in SCALED_DOMAIN_FAMILY_TITLES:
            titles[key] = SCALED_DOMAIN_FAMILY_TITLES[key]
            continue
        if key in _CORE_OPERATIONAL_TITLES:
            titles[key] = _CORE_OPERATIONAL_TITLES[key]
            continue
        if key in spec_titles:
            titles[key] = spec_titles[key]
            continue
        aliases = list(DOMAIN_ALIAS_GROUPS.get(key) or ()) or list(GLOBAL_DOMAIN_ALIAS_GROUPS.get(key) or ())
        if key in json_titles:
            titles[key] = json_titles[key]
            continue
        titles[key] = _title_from_aliases(key, aliases)

    return titles


def write_titles_module(path: Path, titles: Dict[str, str]) -> None:
    lines = [
        '"""Auto-generated whole-word display titles for ORION X canonical domain families.',
        "",
        "Regenerate: python3 scripts/build_domain_family_titles.py",
        '"""',
        "",
        "from __future__ import annotations",
        "",
        "from typing import Dict",
        "",
        "DOMAIN_FAMILY_WHOLE_WORD_TITLES: Dict[str, str] = {",
    ]
    for key in sorted(titles):
        title = titles[key].replace("\\", "\\\\").replace('"', '\\"')
        lines.append(f'    "{key}": "{title}",')
    lines.append("}")
    lines.append("")
    lines.append("")
    lines.append("def whole_word_title_for_family(family: str) -> str:")
    lines.append('    """Return reviewer-facing whole-word title for a registry family slug."""')
    lines.append("    key = str(family or \"\").strip().lower()")
    lines.append("    if not key:")
    lines.append('        return "Unresolved Domain"')
    lines.append("    return DOMAIN_FAMILY_WHOLE_WORD_TITLES.get(key) or _fallback_title(key)")
    lines.append("")
    lines.append("")
    lines.append("def _fallback_title(key: str) -> str:")
    lines.append('    return " ".join(part.capitalize() for part in key.split("_") if part)')
    lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def _sync_extended_into_global_taxonomy() -> int:
    """Append extended families missing from GLOBAL_DOMAIN_ALIAS_GROUPS."""
    from config.orion_x_extended_domain_families import EXTENDED_DOMAIN_ALIAS_GROUPS
    from config.orion_x_global_domain_taxonomy import GLOBAL_DOMAIN_ALIAS_GROUPS

    tax_path = ROOT / "config" / "orion_x_global_domain_taxonomy.py"
    missing = {k: v for k, v in EXTENDED_DOMAIN_ALIAS_GROUPS.items() if k not in GLOBAL_DOMAIN_ALIAS_GROUPS}
    if not missing:
        return 0
    text = tax_path.read_text(encoding="utf-8").rstrip()
    if not text.endswith("}"):
        raise SystemExit("unexpected taxonomy module shape")
    body = text[:-1].rstrip()
    if not body.endswith(","):
        body += ","
    insert_lines = []
    for key in sorted(missing):
        aliases = missing[key]
        insert_lines.append(f'    "{key}": (')
        for alias in aliases:
            insert_lines.append(f'        "{alias.replace(chr(34), "")}",')
        insert_lines.append("    ),")
    patched = body + "\n" + "\n".join(insert_lines) + "\n}\n"
    tax_path.write_text(patched, encoding="utf-8")
    return len(missing)


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--sync-taxonomy", action="store_true", help="Append extended families to global taxonomy module")
    args = parser.parse_args()
    if args.sync_taxonomy:
        added = _sync_extended_into_global_taxonomy()
        print(f"Synced {added} extended families into orion_x_global_domain_taxonomy.py")
    titles = build_family_titles()
    out = ROOT / "config" / "orion_x_domain_family_titles.py"
    write_titles_module(out, titles)
    from config.orion_x_domain_registry import DOMAIN_ALIAS_GROUPS

    missing = set(DOMAIN_ALIAS_GROUPS.keys()) - set(titles.keys())
    print(f"Wrote {len(titles)} whole-word family titles to {out}")
    if missing:
        raise SystemExit(f"missing titles for {len(missing)} families")


if __name__ == "__main__":
    main()
