#!/usr/bin/env python3
"""
Test 20 topic titles: Quantum Domain NLP routing + immutability seal/heal.

Usage:
  PYTHONPATH=. python3 scripts/test_20_domain_qnlp_immutable.py
  PYTHONPATH=. python3 scripts/test_20_domain_qnlp_immutable.py --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from typing import Any, Dict, List, Tuple

from scripts.domain_test_topics import (
    CONTAMINATION_SEED,
    FOREIGN_BY_SLUG,
    TOPIC_MISSIONS,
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
        for k in ("plan", "deployment_realism_narrative", "stress_testing_narrative", "dataset_benchmark_narrative")
    )


def run_case(slug: str, topic: str) -> Dict[str, Any]:
    from config.orion_x_domain_intelligence import resolve_domain_intelligence
    from orion_domain_immutability import apply_domain_immutability, seal_domain_immutability_lock
    from orion_downstream_refinement import refine_publication_payload
    from orion_quantum_domain_nlp import resolve_quantum_domain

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

    # QNLP only: refine without immutability pass
    qnlp_only = refine_publication_payload(dict(contaminated))

    # QNLP + immutability: seal, refine, heal
    sealed = seal_domain_immutability_lock(dict(contaminated))
    refined = refine_publication_payload(sealed)
    immutable = apply_domain_immutability(refined)

    after_qnlp = _narrative_blob(qnlp_only)
    after_immutable = _narrative_blob(immutable)

    audit = immutable.get("_domain_immutability_audit") or {}
    lock = immutable.get("domain_immutability_lock") or {}

    return {
        "slug": slug,
        "topic_title": topic,
        "qnlp": {
            "canonical_family": qnlp.get("canonical_family"),
            "immutability_profile": qnlp.get("immutability_profile"),
            "quantum_override": qnlp.get("quantum_override"),
            "confidence": qnlp.get("routing_confidence"),
            "rationale": qnlp.get("routing_rationale"),
        },
        "before": {
            "foreign_hits": _foreign_hits(before_refine, foreign),
        },
        "qnlp_only": {
            "canonical_family": qnlp_only.get("domain_intelligence", {}).get("canonical_family"),
            "foreign_hits": _foreign_hits(after_qnlp, foreign),
            "plan_excerpt": (qnlp_only.get("plan") or "")[:160],
        },
        "qnlp_plus_immutable": {
            "canonical_family": lock.get("canonical_family"),
            "immutability_profile": lock.get("immutability_profile"),
            "sealed": lock.get("sealed"),
            "healed": audit.get("healed"),
            "audit_passed": audit.get("passed"),
            "foreign_hits": _foreign_hits(after_immutable, foreign),
            "plan_excerpt": (immutable.get("plan") or "")[:160],
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Test 20 topics with QNLP + immutability")
    parser.add_argument("--json", action="store_true", help="Emit JSON instead of table")
    args = parser.parse_args()

    results = [run_case(slug, topic) for slug, topic in TOPIC_MISSIONS]

    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        print("=" * 100)
        print("20-TOPIC TEST — Quantum Domain NLP + Immutability")
        print("=" * 100)
        print(f"{'#':<3} {'slug':<22} {'QNLP family':<28} {'profile':<18} {'Q-only leaks':<12} {'Q+Imm leaks':<12} {'healed'}")
        print("-" * 100)
        for i, r in enumerate(results, 1):
            q = r["qnlp"]
            qo = r["qnlp_only"]
            qi = r["qnlp_plus_immutable"]
            q_leaks = ",".join(qo["foreign_hits"]) or "—"
            i_leaks = ",".join(qi["foreign_hits"]) or "—"
            healed = "yes" if qi.get("healed") else "no"
            print(
                f"{i:<3} {r['slug']:<22} {q['canonical_family']:<28} {q['immutability_profile']:<18} "
                f"{q_leaks:<12} {i_leaks:<12} {healed}"
            )

        print("\n" + "=" * 100)
        print("SAMPLE DETAIL (first 3 topics)")
        print("=" * 100)
        for r in results[:3]:
            print(f"\nTitle: {r['topic_title']}")
            print(f"  QNLP lock: {r['qnlp']['canonical_family']} / {r['qnlp']['immutability_profile']}")
            print(f"  Rationale: {r['qnlp']['rationale']}")
            print(f"  Before contamination hits: {r['before']['foreign_hits']}")
            print(f"  QNLP-only plan: {r['qnlp_only']['plan_excerpt']}...")
            print(f"  QNLP+Immutable plan: {r['qnlp_plus_immutable']['plan_excerpt']}...")
            print(f"  Immutable audit passed: {r['qnlp_plus_immutable']['audit_passed']}, healed: {r['qnlp_plus_immutable']['healed']}")

        q_only_fail = sum(1 for r in results if r["qnlp_only"]["foreign_hits"])
        imm_fail = sum(1 for r in results if r["qnlp_plus_immutable"]["foreign_hits"])
        healed_n = sum(1 for r in results if r["qnlp_plus_immutable"].get("healed"))
        print("\n" + "=" * 100)
        print("SUMMARY")
        print(f"  Topics: {len(results)}")
        print(f"  QNLP-only output leaks: {q_only_fail}/{len(results)}")
        print(f"  QNLP+Immutable output leaks: {imm_fail}/{len(results)}")
        print(f"  Immutability heal triggered: {healed_n}/{len(results)}")
        print("=" * 100)

    return 0 if all(not r["qnlp_plus_immutable"]["foreign_hits"] for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
