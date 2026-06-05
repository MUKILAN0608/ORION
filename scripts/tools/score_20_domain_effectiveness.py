#!/usr/bin/env python3
"""
Score 20 domain topics through the production publication refinement path.

Usage:
  PYTHONPATH=. python3 scripts/score_20_domain_effectiveness.py
  PYTHONPATH=. python3 scripts/score_20_domain_effectiveness.py --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from typing import Any, Dict, List, Tuple

from scripts.test_20_domain_qnlp_immutable import (
    CONTAMINATION_SEED,
    FOREIGN_BY_SLUG,
    TOPIC_MISSIONS,
    _blob_has,
    _foreign_hits,
)

_ORCH_RE = re.compile(
    r"(?i)(execution gate|validator trace|orchestration diagnostic|synthesis halted|"
    r"middleware artifact|governance agent|pipeline warning)"
)
_METRIC_LEAD = re.compile(r"^(?:CRPS|MAPE|RMSE|MAE|AUC|ROC|F1|mAP)\b", re.I)
_GENERIC_PHYSICS = re.compile(
    r"(?i)(operational topology|coupled-system dynamics|field coupling under operational stress)"
)

# Expected coarse profile per mission slug (routing sanity)
_EXPECTED_PROFILE: Dict[str, str] = {
    "airport_baggage": "airport_logistics",
    "factory_ppe": "industrial",
    "mammography_screening": "medical_imaging",
    "snowfall_highway": "weather",
    "earthquake_rescue": "disaster",
    "soc_ransomware": "cyber",
    "atc_congestion": "aviation",
    "maritime_port": "maritime",
    "retail_demand": "forecasting",
    "hepatology_meld": "medical_imaging",
    "warehouse_amr": "industrial",
    "mining_phm": "industrial",
    "wildfire_satellite": "disaster",
    "pharma_gmp": "industrial",
    "cyber_phishing": "cyber",
    "pathology_wsi": "medical_imaging",
    "flood_hydrology": "weather",
    "semiconductor_defect": "industrial",
    "autonomous_vehicle": "industrial",
    "port_crane": "maritime",
}

_CRITERIA = (
    "routing_profile",
    "registry_sane",
    "systems_layer",
    "physics_depth",
    "hardware_authentic",
    "no_orchestration_leak",
    "no_halt_leak",
    "no_foreign_contamination",
    "cluster_quality",
    "weakness_coupling",
    "tradeoffs_present",
    "verdict_present",
)


def _narrative_blob(payload: Dict[str, Any]) -> str:
    keys = (
        "plan",
        "deployment_realism_narrative",
        "stress_testing_narrative",
        "dataset_benchmark_narrative",
        "literature_review_narrative",
        "executive_summary",
        "final_report",
        "research_proposal_markdown",
    )
    return " ".join(str(payload.get(k) or "") for k in keys)


def _score_case(slug: str, topic: str) -> Dict[str, Any]:
    from config.orion_x_domain_intelligence import resolve_domain_intelligence
    from orion_downstream_refinement import refine_publication_payload
    from orion_quantum_domain_nlp import resolve_quantum_domain

    qnlp = resolve_quantum_domain(topic)
    intel = resolve_domain_intelligence(topic)

    payload = {
        "topic": topic,
        "domain_intelligence": intel,
        "constraints": "sub-second latency; multi-site reliability; degraded-mode operation",
        "plan": CONTAMINATION_SEED,
        "deployment_realism_narrative": CONTAMINATION_SEED,
        "stress_testing_narrative": CONTAMINATION_SEED,
        "ranked_references": [
            {
                "title": f"Operational study on {topic[:50]}",
                "limitations": "Benchmarks omit broker failover, synchronization stress, and human escalation latency.",
                "methodology_limitations": "Single-site splits without regime-shift validation.",
            }
        ],
        "research_gap_contract": {
            "summary": "Deployment KPIs under noisy telemetry and partial infrastructure failure remain under-specified."
        },
    }

    out = refine_publication_payload(payload)
    blob = _narrative_blob(out)
    di = out.get("domain_intelligence") or {}
    audit = out.get("_domain_systems_cognition") or {}
    profile = str(audit.get("profile") or di.get("immutability_profile") or "")
    family = str(di.get("canonical_family") or qnlp.get("canonical_family") or "")
    physics = list(audit.get("physics_modeled") or [])
    clusters = list(out.get("cluster_names") or [])
    foreign = FOREIGN_BY_SLUG.get(slug, ())
    foreign_hits = _foreign_hits(blob, foreign)

    expected = _EXPECTED_PROFILE.get(slug, "")
    routing_ok = profile == expected or (
        expected == "industrial"
        and profile in {"industrial", "forecasting", "mining_predictive_maintenance"}
    )

    bad_families = {"lending_credit", "multimodal_ai", "unresolved_domain", "general_intelligence"}
    registry_ok = family not in bad_families and family != "lending_credit"

    systems_ok = bool(audit.get("profile") and audit.get("physics_modeled"))

    native_physics = [p for p in physics if not _GENERIC_PHYSICS.search(p)]
    physics_ok = len(physics) >= 2 and len(native_physics) >= 1

    deploy = str(out.get("deployment_realism_narrative") or "").lower()
    hardware_ok = sum(1 for t in ("broker", "failover", "edge", "packet", "queue", "consensus") if t in deploy) >= 3

    orch_ok = not _ORCH_RE.search(blob)
    halt_ok = not _ORCH_RE.search(str(out.get("publication_readiness") or ""))

    cluster_ok = (
        len(clusters) >= 2
        and all(not _METRIC_LEAD.match(c) for c in clusters)
        and all(len(c) >= 16 for c in clusters)
    )

    weakness_ok = int(audit.get("literature_weaknesses_coupled") or 0) >= 1
    tradeoffs_ok = len(list(audit.get("tradeoffs") or [])) >= 1
    verdict_ok = len(str(out.get("executive_summary") or "")) >= 120

    checks = {
        "routing_profile": routing_ok,
        "registry_sane": registry_ok,
        "systems_layer": systems_ok,
        "physics_depth": physics_ok,
        "hardware_authentic": hardware_ok,
        "no_orchestration_leak": orch_ok,
        "no_halt_leak": halt_ok,
        "no_foreign_contamination": not foreign_hits,
        "cluster_quality": cluster_ok,
        "weakness_coupling": weakness_ok,
        "tradeoffs_present": tradeoffs_ok,
        "verdict_present": verdict_ok,
    }

    passed = sum(1 for v in checks.values() if v)
    score_pct = round(100 * passed / len(checks))

    if score_pct >= 92:
        grade = "A"
    elif score_pct >= 83:
        grade = "B+"
    elif score_pct >= 75:
        grade = "B"
    elif score_pct >= 67:
        grade = "C+"
    else:
        grade = "C"

    return {
        "slug": slug,
        "topic": topic,
        "score_pct": score_pct,
        "grade": grade,
        "passed": passed,
        "total": len(checks),
        "checks": checks,
        "failed_checks": [k for k, v in checks.items() if not v],
        "qnlp_family": qnlp.get("canonical_family"),
        "qnlp_profile": qnlp.get("immutability_profile"),
        "output_family": family,
        "output_profile": profile,
        "physics_modeled": physics[:3],
        "clusters": clusters[:4],
        "foreign_hits": foreign_hits,
        "plan_excerpt": (out.get("plan") or "")[:180],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    results = [_score_case(slug, topic) for slug, topic in TOPIC_MISSIONS]

    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
        return 0

    print("=" * 110)
    print("20-DOMAIN EFFECTIVENESS SCORECARD — production path (refine_publication_payload)")
    print("=" * 110)
    print(
        f"{'#':<3} {'slug':<22} {'grade':<6} {'score':<7} {'profile':<18} {'family':<26} {'failures'}"
    )
    print("-" * 110)
    for i, r in enumerate(results, 1):
        fails = ",".join(r["failed_checks"]) or "—"
        print(
            f"{i:<3} {r['slug']:<22} {r['grade']:<6} {r['score_pct']:>3}%    "
            f"{r['output_profile']:<18} {r['output_family']:<26} {fails}"
        )

    avg = round(sum(r["score_pct"] for r in results) / len(results))
    a_count = sum(1 for r in results if r["grade"] == "A")
    bplus = sum(1 for r in results if r["grade"] == "B+")
    below_b = sum(1 for r in results if r["score_pct"] < 83)

    crit_pass: Dict[str, int] = {c: 0 for c in _CRITERIA}
    for r in results:
        for c, ok in r["checks"].items():
            if ok:
                crit_pass[c] += 1

    print("\n" + "=" * 110)
    print("AGGREGATE")
    print(f"  Mean score: {avg}%")
    print(f"  Grade A: {a_count}/20 | B+: {bplus}/20 | Below B+: {below_b}/20")
    print("\n  Criterion pass rates:")
    for c in _CRITERIA:
        n = crit_pass[c]
        bar = "█" * (n // 2) + "░" * (10 - n // 2)
        print(f"    {c:<28} {n:>2}/20  {bar}")

    print("\n" + "=" * 110)
    print("LOWEST SCORERS (detail)")
    print("=" * 110)
    for r in sorted(results, key=lambda x: x["score_pct"])[:5]:
        print(f"\n  {r['slug']} — {r['score_pct']}% ({r['grade']})")
        print(f"    Topic: {r['topic'][:70]}")
        print(f"    Failed: {', '.join(r['failed_checks']) or 'none'}")
        if r["foreign_hits"]:
            print(f"    Foreign terms: {r['foreign_hits']}")
        print(f"    Clusters: {r['clusters']}")
        print(f"    Physics: {r['physics_modeled']}")
        print(f"    Plan: {r['plan_excerpt']}...")

    print("\n" + "=" * 110)
    return 0 if below_b == 0 and crit_pass["no_foreign_contamination"] == 20 else 1


if __name__ == "__main__":
    sys.exit(main())
