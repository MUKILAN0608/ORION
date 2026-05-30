#!/usr/bin/env python3
"""Export config/domain_registration_catalog.json from live registrations."""

from __future__ import annotations

import json
from pathlib import Path

from config.orion_x_domain_registrations import (
    FAMILY_PUBLICATION_LABELS,
    all_surface_registrations,
    canonical_registry_family,
    domain_lock_defaults_for_family,
    immutability_profile_for_family,
    registration_summary,
)
from config.orion_x_domain_registry import DOMAIN_ALIAS_GROUPS, _BASE_DOMAIN_ALIAS_GROUPS


def main() -> None:
    summary = registration_summary()
    families = []
    seen: set[str] = set()
    for family in sorted(DOMAIN_ALIAS_GROUPS):
        canon = canonical_registry_family(family)
        if canon in seen:
            continue
        seen.add(canon)
        families.append(
            {
                "canonical_family": canon,
                "immutability_profile": immutability_profile_for_family(canon),
                "publication_labels": FAMILY_PUBLICATION_LABELS.get(canon, {}),
                "base_alias_count": len(_BASE_DOMAIN_ALIAS_GROUPS.get(canon) or ()),
                "expanded_alias_count": len(DOMAIN_ALIAS_GROUPS.get(canon) or ()),
                "lock_defaults": domain_lock_defaults_for_family(canon),
            }
        )

    surfaces = [
        {
            "surface": reg.surface,
            "canonical_family": reg.canonical_family,
            "immutability_profile": reg.immutability_profile,
        }
        for reg in all_surface_registrations()
    ]

    payload = {
        "summary": summary,
        "families": families,
        "surfaces": surfaces,
    }
    out = Path(__file__).resolve().parents[1] / "config" / "domain_registration_catalog.json"
    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        f"Wrote {out} ({summary['canonical_families']} families, "
        f"{summary['routing_surfaces']} surfaces)"
    )


if __name__ == "__main__":
    main()
