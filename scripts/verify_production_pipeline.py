#!/usr/bin/env python3
"""
Production verification gate — domain routing, refinement, and leak checks.

Usage:
  PYTHONPATH=. python3 scripts/verify_production_pipeline.py
"""

from __future__ import annotations

import subprocess
import sys


def _run(label: str, cmd: list[str]) -> int:
    print(f"\n{'=' * 80}\n{label}\n{'=' * 80}")
    result = subprocess.run(cmd, cwd="/home/ammukilan06/orion")
    return int(result.returncode)


def main() -> int:
    steps = [
        ("20-domain scorecard", [sys.executable, "scripts/score_20_domain_effectiveness.py"]),
        ("Novel domain dynamic test", [sys.executable, "scripts/test_novel_domain_dynamic.py"]),
        (
            "Domain cognition unit tests",
            [sys.executable, "-m", "unittest", "tests.test_domain_systems_cognition", "tests.test_novel_domain_dynamic", "-v"],
        ),
        (
            "Downstream + final refinement tests",
            [
                sys.executable,
                "-m",
                "pytest",
                "tests/test_downstream_refinement.py",
                "tests/test_orion_final_refinement.py",
                "-q",
                "--tb=no",
            ],
        ),
    ]
    env = {"PYTHONPATH": "/home/ammukilan06/orion", **dict(**__import__("os").environ)}

    failures = 0
    for label, cmd in steps:
        result = subprocess.run(cmd, cwd="/home/ammukilan06/orion", env=env)
        if result.returncode != 0:
            print(f"FAILED: {label}")
            failures += 1
        else:
            print(f"PASSED: {label}")

    print(f"\n{'=' * 80}")
    if failures:
        print(f"PRODUCTION GATE: FAILED ({failures} step(s))")
        return 1
    print("PRODUCTION GATE: ALL PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
