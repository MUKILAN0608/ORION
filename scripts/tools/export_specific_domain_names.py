#!/usr/bin/env python3
"""Export config/specific_domain_names.json from the live domain registry."""

from __future__ import annotations

import json
from pathlib import Path

from config.orion_x_domain_registrations import (
    canonical_registry_family,
    immutability_profile_for_family,
)
from config.orion_x_domain_registry import (
    DOMAIN_ALIAS_GROUPS,
    _BASE_DOMAIN_ALIAS_GROUPS,
    _EXACT_DOMAIN_LOOKUP,
)


def main() -> None:
    families: dict = {}
    surfaces_by_family: dict[str, set[str]] = {}
    for surface, family in _EXACT_DOMAIN_LOOKUP.items():
        canon = canonical_registry_family(family)
        surfaces_by_family.setdefault(canon, set()).add(surface)

    for family in sorted(DOMAIN_ALIAS_GROUPS):
        canon = canonical_registry_family(family)
        if canon in families:
            continue
        base = list(_BASE_DOMAIN_ALIAS_GROUPS.get(canon) or _BASE_DOMAIN_ALIAS_GROUPS.get(family) or ())
        expanded = list(DOMAIN_ALIAS_GROUPS.get(canon) or DOMAIN_ALIAS_GROUPS.get(family) or ())
        routing = sorted(surfaces_by_family.get(canon, set()))
        families[canon] = {
            "immutability_profile": immutability_profile_for_family(canon),
            "base_specific_names": base,
            "expanded_alias_count": len(expanded),
            "routing_surfaces": routing,
        }

    payload = {
        "description": "Specific routable domain names for ORION X (world-scale registry export)",
        "canonical_family_count": len(families),
        "total_base_specific_names": sum(len(v["base_specific_names"]) for v in families.values()),
        "total_expanded_aliases": sum(v["expanded_alias_count"] for v in families.values()),
        "total_routing_surfaces": len(_EXACT_DOMAIN_LOOKUP),
        "families": families,
    }
    out = Path(__file__).resolve().parents[2] / "config" / "specific_domain_names.json"
    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {out} ({payload['canonical_family_count']} families, {payload['total_routing_surfaces']} surfaces)")


if __name__ == "__main__":
    main()
