#!/usr/bin/env python3
"""Render on-screen ORION reports from TEST FIXTURES (fast, not the live pipeline).

For real ORION output use:
  python3 scripts/run_orion_live_report.py --domain aviation --open

Fixture usage (synthetic inputs, your refinement code only):
  python3 scripts/render_downstream_report.py aviation
  python3 scripts/render_downstream_report.py --all --open
"""

from __future__ import annotations

import argparse
import sys
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tests.fixtures.downstream_domain_payloads import DOMAINS  # noqa: E402
from tests.fixtures.downstream_report_renderer import (  # noqa: E402
    REPORT_OUTPUT_DIR,
    render_all_domains,
    write_domain_report,
)


def main() -> int:
    parser = argparse.ArgumentParser(description="Render ORION downstream report previews")
    parser.add_argument(
        "domains",
        nargs="*",
        help=f"Domain(s): {', '.join(DOMAINS)}",
    )
    parser.add_argument("--all", action="store_true", help="Render all domain fixtures")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=REPORT_OUTPUT_DIR,
        help=f"Output directory (default: {REPORT_OUTPUT_DIR})",
    )
    parser.add_argument("--open", action="store_true", help="Open HTML report in default browser")
    parser.add_argument("--quiet", action="store_true", help="Do not print sections to terminal")
    args = parser.parse_args()

    domains = list(DOMAINS) if args.all else args.domains
    if not domains:
        parser.error("Specify at least one domain or use --all")

    paths = []
    for domain in domains:
        try:
            path = write_domain_report(
                domain,
                output_dir=args.output_dir,
                print_terminal=not args.quiet,
            )
            paths.append(path)
        except ValueError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 1

    if args.open and paths:
        webbrowser.open(paths[-1].resolve().as_uri())

    if len(paths) > 1:
        print(f"\nRendered {len(paths)} reports under {args.output_dir.resolve()}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
