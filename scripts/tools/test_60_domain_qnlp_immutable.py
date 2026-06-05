#!/usr/bin/env python3
"""
Test 60 domain topics: Quantum Domain NLP routing + absolute domain immutability.

Extends the 50-domain harness with 10 additional operational ecosystems.

Usage:
  PYTHONPATH=. python3 scripts/test_60_domain_qnlp_immutable.py
  PYTHONPATH=. python3 scripts/test_60_domain_qnlp_immutable.py --json
  PYTHONPATH=. python3 scripts/test_60_domain_qnlp_immutable.py --only-extra
  PYTHONPATH=. python3 scripts/test_60_domain_qnlp_immutable.py --limit 10
  PYTHONPATH=. python3 scripts/test_60_domain_qnlp_immutable.py --out tests/output/reports/domain_60_results.json
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

from scripts.domain_test_topics import TOPIC_MISSIONS_10_EXTRA, TOPIC_MISSIONS_60
from scripts.test_50_domain_qnlp_immutable import run_case


def main() -> int:
    parser = argparse.ArgumentParser(description="Test 60 domains with QNLP + immutability")
    parser.add_argument("--json", action="store_true", help="Emit JSON to stdout")
    parser.add_argument("--limit", type=int, default=0, help="Run first N topics only (0 = all)")
    parser.add_argument("--only-extra", action="store_true", help="Run only the 10 new domains (51–60)")
    parser.add_argument("--out", type=str, default="", help="Write JSON results to file")
    args = parser.parse_args()

    missions = TOPIC_MISSIONS_10_EXTRA if args.only_extra else TOPIC_MISSIONS_60
    if args.limit and args.limit > 0:
        missions = missions[: args.limit]

    t0 = time.perf_counter()
    results = [run_case(slug, topic) for slug, topic in missions]
    total_sec = round(time.perf_counter() - t0, 2)

    summary = {
        "topics": len(results),
        "total_sec": total_sec,
        "qnlp_only_leaks": sum(1 for r in results if r["qnlp_only"]["foreign_hits"]),
        "immutable_leaks": sum(1 for r in results if r["qnlp_plus_immutable"]["foreign_hits"]),
        "healed": sum(1 for r in results if r["qnlp_plus_immutable"].get("healed")),
        "audit_passed": sum(1 for r in results if r["qnlp_plus_immutable"].get("audit_passed")),
        "profile_match": sum(1 for r in results if r.get("profile_match")),
    }

    payload = {"summary": summary, "results": results}

    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"Wrote {out_path}")

    label = "10 NEW DOMAINS" if args.only_extra else "60-DOMAIN TEST"
    if args.json:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        print("=" * 110)
        print(f"{label} — Quantum Domain NLP + Absolute Immutability ({len(results)} topics, {total_sec}s)")
        print("=" * 110)
        print(
            f"{'#':<3} {'slug':<24} {'family':<26} {'profile':<18} "
            f"{'Q-leak':<7} {'Imm-leak':<8} {'profOK':<6} {'healed'}"
        )
        print("-" * 110)
        for i, r in enumerate(results, 1):
            q = r["qnlp"]
            qo = r["qnlp_only"]
            qi = r["qnlp_plus_immutable"]
            q_leak = "yes" if qo["foreign_hits"] else "—"
            i_leak = "yes" if qi["foreign_hits"] else "—"
            prof_ok = "yes" if r.get("profile_match") else "no"
            healed = "yes" if qi.get("healed") else "—"
            print(
                f"{i:<3} {r['slug']:<24} {str(q['canonical_family'] or '')[:25]:<26} "
                f"{str(q['immutability_profile'] or '')[:17]:<18} {q_leak:<7} {i_leak:<8} {prof_ok:<6} {healed}"
            )

        print("\n" + "=" * 110)
        print("SUMMARY")
        for k, v in summary.items():
            print(f"  {k}: {v}")
        fails = [r for r in results if r["qnlp_plus_immutable"]["foreign_hits"]]
        if fails:
            print("\nFAILURES (foreign terms after immutability):")
            for r in fails:
                print(f"  - {r['slug']}: {r['qnlp_plus_immutable']['foreign_hits']}")
        prof_fails = [r for r in results if not r.get("profile_match")]
        if prof_fails:
            print("\nPROFILE MISMATCHES:")
            for r in prof_fails:
                print(
                    f"  - {r['slug']}: expected={r['expected_profile']} "
                    f"got={r['qnlp_plus_immutable'].get('immutability_profile') or r['qnlp'].get('immutability_profile')}"
                )
        print("=" * 110)

    ok = (
        summary["immutable_leaks"] == 0
        and summary["profile_match"] == len(results)
        and summary.get("audit_passed", 0) == len(results)
    )
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
