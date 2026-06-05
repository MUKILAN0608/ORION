#!/usr/bin/env python3
"""
Run the real ORION vNext pipeline and render the 11-section report in the browser.

This uses run_orion_vnext() — same path as the API — not fixture payloads.

Requirements:
  - .env with GEMINI_API_KEY (and any other keys your ORION install needs)
  - Expect several minutes per topic (use ORION_POWER_EXECUTION for faster full-quality runs)

Examples:
  python3 scripts/run_orion_live_report.py --domain aviation --open
  python3 scripts/run_orion_live_report.py --topic "Real-time air traffic congestion prediction" \\
      --constraints "sub-minute latency; ADS-B sync" --goals "ATC decision support" --open
  python3 scripts/run_orion_live_report.py --from-json tests/output/reports/orion_live/aviation_latest.json --open
  python3 scripts/run_orion_live_report.py --all-domains --quiet
"""

from __future__ import annotations

import argparse
import os
import sys
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tests.fixtures.downstream_domain_payloads import DOMAINS  # noqa: E402
from tests.fixtures.downstream_report_renderer import (  # noqa: E402
    LIVE_REPORT_OUTPUT_DIR,
    domain_run_params,
    finalize_live_orion_result,
    load_orion_result_json,
    run_orion_live_sync,
    write_report_from_orion_result,
)


def _check_gemini_key() -> None:
    if not os.getenv("GEMINI_API_KEY", "").strip():
        print(
            "Error: GEMINI_API_KEY is not set. Add it to .env before running the live pipeline.",
            file=sys.stderr,
        )
        sys.exit(1)


def main() -> int:
    parser = argparse.ArgumentParser(description="ORION vNext live pipeline → on-screen HTML report")
    parser.add_argument("--domain", choices=DOMAINS, help="Preset domain topic (runs full pipeline)")
    parser.add_argument("--topic", type=str, help="Custom research topic (runs full pipeline)")
    parser.add_argument("--constraints", type=str, default="", help="Operational constraints")
    parser.add_argument("--goals", type=str, default="", help="Research goals")
    parser.add_argument("--domains", type=str, default="", help="Comma-separated selected_domains lock")
    parser.add_argument(
        "--from-json",
        type=Path,
        help="Skip pipeline; render HTML from a saved run_orion_vnext JSON file",
    )
    parser.add_argument("--slug", type=str, default="", help="Output filename slug (default: domain or topic)")
    parser.add_argument("--user-id", type=str, default="live-report-preview")
    parser.add_argument("--agent-mode", type=str, default="hybrid", choices=["hybrid", "normal", "powerful"])
    parser.add_argument("--relaxed-domain-lock", action="store_true")
    parser.add_argument("--output-dir", type=Path, default=LIVE_REPORT_OUTPUT_DIR)
    parser.add_argument("--open", action="store_true", help="Open HTML in default browser after render")
    parser.add_argument("--quiet", action="store_true", help="Do not print report sections to terminal")
    parser.add_argument(
        "--skip-literature-recovery",
        action="store_true",
        help="When using --from-json, skip supplemental literature fetch (faster re-render)",
    )
    parser.add_argument(
        "--no-save-json",
        action="store_true",
        help="Do not write JSON snapshot under output dir",
    )
    parser.add_argument(
        "--all-domains",
        action="store_true",
        help="Run live pipeline for aviation, industrial, cyber, and medical",
    )
    args = parser.parse_args()

    def _apply_live_literature_env() -> None:
        os.environ.setdefault("ORION_LITERATURE_MIN_RANKED", "12")
        os.environ.setdefault("ORION_LITERATURE_S2_ENABLED", "true")
        os.environ.setdefault("ORION_SKIP_PAGINATED_SS_BUNDLE", "false")
        os.environ.setdefault("ORION_POWER_SKIP_PAGINATED_SS", "false")
        os.environ.setdefault("ORION_PERF_SKIP_PAGINATED_SS", "false")
        os.environ.setdefault("ORION_LITERATURE_RANK_MIN_SCORE_RELAXED", "0.18")
        os.environ.setdefault("ORION_LIT_MIN_CREDIBILITY", "0.22")
        os.environ["ORION_POWER_EXECUTION"] = "false"
        os.environ["ORION_FAST_MODE"] = "false"
        os.environ.setdefault("ORION_DISTRIBUTED_ENABLED", "false")

    if args.from_json:
        path = args.from_json.resolve()
        if not path.is_file():
            print(f"Error: JSON not found: {path}", file=sys.stderr)
            return 1
        result = load_orion_result_json(path)
        seed = ""
        if args.domain:
            seed = domain_run_params(args.domain).get("selected_domains", [""])[0]
        result = finalize_live_orion_result(
            result, seed_family=seed, skip_literature_recovery=args.skip_literature_recovery
        )
        slug = args.slug or path.stem.replace("_latest", "").split("_")[0] or "orion"
        html_path, _ = write_report_from_orion_result(
            result,
            slug,
            output_dir=args.output_dir,
            print_terminal=not args.quiet,
        )
        if args.open:
            webbrowser.open(html_path.resolve().as_uri())
        return 0

    if args.domain:
        params = domain_run_params(args.domain)
        topic = params["topic"]
        constraints = args.constraints or params["constraints"]
        goals = args.goals or params["goals"]
        selected = (
            [d.strip() for d in args.domains.split(",") if d.strip()]
            if args.domains
            else params["selected_domains"]
        )
        slug = args.slug or args.domain
    elif args.topic:
        topic = args.topic.strip()
        constraints = args.constraints
        goals = args.goals
        selected = [d.strip() for d in args.domains.split(",") if d.strip()]
        slug = args.slug or re_slug(topic)
    elif args.all_domains:
        _check_gemini_key()
        args.output_dir.mkdir(parents=True, exist_ok=True)
        _apply_live_literature_env()
        paths: list[Path] = []
        for domain in DOMAINS:
            params = domain_run_params(domain)
            print(f"\n=== Live ORION: {domain} ===\n", flush=True)
            run_orion_live_sync(
                topic=params["topic"],
                slug=domain,
                constraints=params["constraints"],
                goals=params["goals"],
                selected_domains=params["selected_domains"],
                user_id=args.user_id,
                strict_domain_lock=not args.relaxed_domain_lock,
                agent_mode=args.agent_mode,
                output_dir=args.output_dir,
                print_terminal=not args.quiet,
                save_json=not args.no_save_json,
            )
            paths.append(args.output_dir / f"{domain}_report.html")
        links = "\n".join(
            f'<li><a href="{d}_report.html">{d.title()}</a> '
            f'(<a href="{d}_latest.json">json</a>)</li>'
            for d in DOMAINS
        )
        (args.output_dir / "index.html").write_text(
            f"<!DOCTYPE html><html><head><meta charset=utf-8>"
            f"<title>ORION live reports</title></head><body>"
            f"<h1>ORION X live pipeline reports</h1><ul>{links}</ul></body></html>",
            encoding="utf-8",
        )
        if args.open and paths:
            webbrowser.open((args.output_dir / "index.html").resolve().as_uri())
        print(f"\nAll domains written under {args.output_dir.resolve()}")
        return 0
    else:
        parser.error("Provide --domain, --topic, --all-domains, or --from-json")

    _check_gemini_key()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    _apply_live_literature_env()

    print(
        "Running ORION vNext (live). This may take several minutes…\n"
        f"  topic: {topic}\n"
        f"  output: {args.output_dir.resolve()}\n",
        flush=True,
    )

    run_orion_live_sync(
        topic=topic,
        slug=slug,
        constraints=constraints,
        goals=goals,
        selected_domains=selected,
        user_id=args.user_id,
        strict_domain_lock=not args.relaxed_domain_lock,
        agent_mode=args.agent_mode,
        output_dir=args.output_dir,
        print_terminal=not args.quiet,
        save_json=not args.no_save_json,
    )

    html_path = args.output_dir / f"{slug}_report.html"
    if args.open and html_path.is_file():
        webbrowser.open(html_path.resolve().as_uri())

    return 0


def re_slug(topic: str) -> str:
    import re

    s = re.sub(r"[^a-zA-Z0-9]+", "_", topic.lower()).strip("_")
    return (s[:48] or "orion").rstrip("_")


if __name__ == "__main__":
    raise SystemExit(main())
