#!/usr/bin/env python3
"""Build one combined markdown file with full on-screen reports for all live domains."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tests.fixtures.downstream_domain_payloads import DOMAINS  # noqa: E402
from tests.fixtures.downstream_report_renderer import (  # noqa: E402
    LIVE_REPORT_OUTPUT_DIR,
    build_ui_sections,
    finalize_live_orion_result,
    load_orion_result_json,
    write_report_from_orion_result,
)

OUT = LIVE_REPORT_OUTPUT_DIR / "ALL_DOMAINS_FULL_REPORT.md"


def main() -> int:
    parts: list[str] = ["# ORION X — Live Pipeline Full Reports (All Domains)\n"]
    missing: list[str] = []

    for domain in DOMAINS:
        latest = LIVE_REPORT_OUTPUT_DIR / f"{domain}_latest.json"
        if not latest.is_file():
            missing.append(domain)
            continue
        raw = load_orion_result_json(latest)
        from tests.fixtures.downstream_domain_payloads import get_domain_payload

        seed = str((get_domain_payload(domain).get("domain_intelligence") or {}).get("canonical_family") or "")
        result = finalize_live_orion_result(
            raw, seed_family=seed, skip_literature_recovery=True
        )
        write_report_from_orion_result(result, domain, print_terminal=False)
        sections = build_ui_sections(result)
        refs = len(result.get("ranked_references") or [])
        primary = (result.get("domain_intelligence") or {}).get("primary_domain", "")
        parts.append(f"\n\n---\n\n# Domain: {domain.upper()}\n")
        parts.append(f"**Topic:** {result.get('topic', '')}\n")
        parts.append(f"**Primary domain:** {primary} | **Ranked refs:** {refs}\n")
        for title, body in sections:
            parts.append(f"\n## {title}\n\n{body}\n")

    if missing:
        parts.append("\n\n---\n\n## Missing live runs\n\n")
        for d in missing:
            parts.append(f"- `{d}` — run: `python3 scripts/run_orion_live_report.py --domain {d}`\n")

    OUT.write_text("".join(parts), encoding="utf-8")
    print(f"Wrote {OUT} ({OUT.stat().st_size} bytes)")
    if missing:
        print("Missing domains:", ", ".join(missing))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
