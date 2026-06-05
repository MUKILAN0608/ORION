#!/usr/bin/env python3
"""
Test 50 domain topics: Quantum Domain NLP routing + absolute domain immutability.

Same harness as test_20_domain_qnlp_immutable.py — extended to 50 missions.

Usage:
  PYTHONPATH=. python3 scripts/test_50_domain_qnlp_immutable.py
  PYTHONPATH=. python3 scripts/test_50_domain_qnlp_immutable.py --json
  PYTHONPATH=. python3 scripts/test_50_domain_qnlp_immutable.py --limit 10
  PYTHONPATH=. python3 scripts/test_50_domain_qnlp_immutable.py --out tests/output/reports/domain_50_results.json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Tuple

from scripts.domain_test_topics import (
    CONTAMINATION_SEED,
    EXPECTED_PROFILE_BY_SLUG,
    FOREIGN_BY_SLUG,
    TOPIC_MISSIONS_50,
)


def _blob_has(text: str, term: str) -> bool:
    t = term.lower()
    if " " in t or len(t) > 4:
        return t in text.lower()
    return re.search(rf"\b{re.escape(t)}\b", text.lower()) is not None


def _foreign_hits(text: str, terms: Tuple[str, ...]) -> List[str]:
    return [t for t in terms if _blob_has(text, t)]


def _narrative_blob(payload: Dict[str, Any]) -> str:
    return " ".join(
        str(payload.get(k) or "")
        for k in (
            "plan",
            "deployment_realism_narrative",
            "stress_testing_narrative",
            "dataset_benchmark_narrative",
            "literature_review_narrative",
            "operational_risk_narrative",
            "novelty",
            "executive_summary",
            "gap_dossier",
        )
    )


def run_case(slug: str, topic: str) -> Dict[str, Any]:
    from config.orion_x_domain_intelligence import resolve_domain_intelligence
    from orion_domain_immutability import apply_domain_immutability, seal_domain_immutability_lock
    from orion_downstream_refinement import refine_publication_payload
    from orion_quantum_domain_nlp import resolve_quantum_domain

    t0 = time.perf_counter()
    qnlp = resolve_quantum_domain(topic)
    intel = resolve_domain_intelligence(topic)

    contaminated = {
        "topic": topic,
        "domain_intelligence": intel,
        "plan": CONTAMINATION_SEED,
        "deployment_realism_narrative": CONTAMINATION_SEED,
        "stress_testing_narrative": CONTAMINATION_SEED,
    }
    before_refine = _narrative_blob(contaminated)
    foreign = FOREIGN_BY_SLUG.get(slug, ("pacs", "radiologist", "baggage"))

    qnlp_only = refine_publication_payload(dict(contaminated))
    sealed = seal_domain_immutability_lock(dict(contaminated))
    refined = refine_publication_payload(sealed)
    immutable = apply_domain_immutability(refined)

    after_qnlp = _narrative_blob(qnlp_only)
    after_immutable = _narrative_blob(immutable)

    audit = immutable.get("_domain_immutability_audit") or {}
    summary = immutable.get("_domain_immutability_summary") or {}
    lock = immutable.get("domain_immutability_lock") or {}
    expected = EXPECTED_PROFILE_BY_SLUG.get(slug, "")
    actual_profile = str(lock.get("immutability_profile") or qnlp.get("immutability_profile") or "")
    profile_match = (not expected) or (expected == actual_profile) or (
        expected in actual_profile or actual_profile in expected
    )

    elapsed = round(time.perf_counter() - t0, 3)
    return {
        "slug": slug,
        "topic_title": topic,
        "elapsed_sec": elapsed,
        "expected_profile": expected,
        "profile_match": profile_match,
        "qnlp": {
            "canonical_family": qnlp.get("canonical_family"),
            "immutability_profile": qnlp.get("immutability_profile"),
            "quantum_override": qnlp.get("quantum_override"),
            "operational_ecosystem_lock": qnlp.get("operational_ecosystem_lock"),
            "operational_semantics_score": qnlp.get("operational_semantics_score"),
            "confidence": qnlp.get("routing_confidence"),
            "rationale": qnlp.get("routing_rationale"),
        },
        "before": {"foreign_hits": _foreign_hits(before_refine, foreign)},
        "qnlp_only": {
            "canonical_family": (qnlp_only.get("domain_intelligence") or {}).get("canonical_family"),
            "foreign_hits": _foreign_hits(after_qnlp, foreign),
            "plan_excerpt": (qnlp_only.get("plan") or "")[:160],
        },
        "qnlp_plus_immutable": {
            "canonical_family": lock.get("canonical_family"),
            "immutability_profile": lock.get("immutability_profile"),
            "sealed": lock.get("sealed"),
            "healed": bool(audit.get("healed")),
            "audit_passed": bool(audit.get("passed")) if audit else bool(summary.get("passed")),
            "absolute_directive": audit.get("absolute_directive"),
            "foreign_hits": _foreign_hits(after_immutable, foreign),
            "plan_excerpt": (immutable.get("plan") or "")[:160],
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Test 50 domains with QNLP + immutability")
    parser.add_argument("--json", action="store_true", help="Emit JSON to stdout")
    parser.add_argument("--limit", type=int, default=0, help="Run first N topics only (0 = all 50)")
    parser.add_argument("--out", type=str, default="", help="Write JSON results to file")
    args = parser.parse_args()

    missions = TOPIC_MISSIONS_50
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

    if args.json:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        print("=" * 110)
        print(f"50-DOMAIN TEST — Quantum Domain NLP + Absolute Immutability ({len(results)} topics, {total_sec}s)")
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
        print("=" * 110)

    ok = summary["immutable_leaks"] == 0
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
