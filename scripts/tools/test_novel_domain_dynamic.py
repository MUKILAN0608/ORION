#!/usr/bin/env python3
"""
Validate novel / unseen domain topics through the production path.

No hardcoded expected profiles — checks are derived from registry routing,
family-native signals, and cross-domain leak rules only.

Usage:
  PYTHONPATH=. python3 scripts/test_novel_domain_dynamic.py
  PYTHONPATH=. python3 scripts/test_novel_domain_dynamic.py --topic "Your New Domain Title Here"
"""

from __future__ import annotations

import argparse
import re
import sys
from typing import Any, Dict, List, Tuple

DEFAULT_NOVEL_TOPICS: Tuple[str, ...] = (
    "Carbon Capture Membrane Degradation Monitoring in Direct Air Capture Plants",
    "Neurology EEG Seizure Onset Detection in ICU Bedside Monitoring",
    "Veterinary Livestock Estrus Detection from Barn Thermal Imaging",
    "Archaeological LiDAR Site Reconstruction under Canopy Occlusion",
    "Quantum Error Correction Decoder Latency on Superconducting Qubit Arrays",
    "Geothermal Reservoir Pressure Forecasting for Baseload Plant Dispatch",
    "Precision Viticulture Canopy Stress Mapping from Hyperspectral Drone Surveys",
)

_ORCH_RE = re.compile(
    r"(?i)(execution gate|validator trace|orchestration diagnostic|synthesis halted|"
    r"middleware artifact|governance agent)"
)
_METRIC_LEAD = re.compile(r"^(?:CRPS|MAPE|RMSE|MAE|AUC|ROC|F1|mAP)\b", re.I)
_FORECASTING_FILLER = re.compile(
    r"(?i)(promotional-lift shock|cold-start segment instability|multi-echelon inventory)"
)

# Cross-domain signatures that should not appear unless topic/registry implies them
_CROSS_DOMAIN_SIGNATURES: Tuple[Tuple[str, Tuple[str, ...]], ...] = (
    ("aviation", ("ads-b", "runway occupancy", "rerouting cascade")),
    ("medical_imaging", ("pacs harmonization", "radiologist worklist", "mammography screening")),
    ("maritime", ("ais fusion", "berth scheduling", "vts alert")),
    ("airport_logistics", ("baggage routing", "rfid gateway", "conveyor spillback")),
    ("cyber", ("siem correlation", "lateral movement", "ransomware campaign")),
)


def _term_in_text(text: str, term: str) -> bool:
    t = term.lower().strip()
    if not t:
        return False
    if " " in t or len(t) > 4:
        return t in text.lower()
    return re.search(rf"(?<![a-z0-9]){re.escape(t)}(?![a-z0-9])", text.lower()) is not None


def _foreign_leaks(topic: str, family: str, blob: str) -> List[str]:
    topic_low = topic.lower()
    fam_low = family.lower()
    leaks: List[str] = []
    for domain_key, terms in _CROSS_DOMAIN_SIGNATURES:
        if domain_key.replace("_", " ") in fam_low or domain_key.replace("_", " ") in topic_low:
            continue
        if any(k in fam_low for k in domain_key.split("_")):
            continue
        for term in terms:
            if _term_in_text(blob, term):
                leaks.append(term)
    return leaks


def _validate_topic(topic: str) -> Dict[str, Any]:
    from config.orion_x_domain_registry import UNRESOLVED_DOMAIN, resolve_domain_family
    from orion_downstream_refinement import refine_publication_payload

    registry_family = resolve_domain_family(topic)
    out = refine_publication_payload(
        {
            "topic": topic,
            "domain_intelligence": {"canonical_family": registry_family},
            "constraints": "multi-site reliability; degraded-mode operation",
            "ranked_references": [
                {
                    "title": f"Operational evaluation of {topic[:48]}",
                    "limitations": "Failover and synchronization stress omitted from benchmarks.",
                }
            ],
            "research_gap_contract": {
                "summary": "Deployment KPIs under noisy telemetry remain under-specified."
            },
        }
    )
    di = out.get("domain_intelligence") or {}
    audit = out.get("_domain_systems_cognition") or {}
    clusters = list(out.get("cluster_names") or [])
    profile = str(audit.get("profile") or "")
    refined_family = str(di.get("canonical_family") or "")
    blob = " ".join(
        str(out.get(k) or "")
        for k in (
            "plan",
            "deployment_realism_narrative",
            "stress_testing_narrative",
            "literature_review_narrative",
            "executive_summary",
        )
    )

    checks = {
        "registry_resolved": registry_family not in {UNRESOLVED_DOMAIN, "", "multimodal_ai"},
        "family_preserved": bool(refined_family) and refined_family not in {"unresolved_domain", "multimodal_ai"},
        "systems_layer": bool(audit.get("physics_modeled")),
        "no_orchestration_leak": not _ORCH_RE.search(blob),
        "clusters_dynamic": len(clusters) >= 2 and all(len(c) >= 16 for c in clusters),
        "no_metric_led_clusters": all(not _METRIC_LEAD.match(c) for c in clusters),
        "no_cross_domain_leak": not _foreign_leaks(topic, refined_family, blob),
        "no_forecasting_filler": not (
            profile != "forecasting" and _FORECASTING_FILLER.search(blob)
        ),
    }
    passed = sum(1 for v in checks.values() if v)
    return {
        "topic": topic,
        "registry_family": registry_family,
        "refined_family": refined_family,
        "profile": profile,
        "clusters": clusters[:4],
        "physics": list(audit.get("physics_modeled") or [])[:3],
        "checks": checks,
        "failed": [k for k, v in checks.items() if not v],
        "score_pct": round(100 * passed / len(checks)),
        "passed": passed == len(checks),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Dynamic novel-domain validation (no hardcoded expected profiles)")
    parser.add_argument("--topic", action="append", help="Additional topic title to validate (repeatable)")
    args = parser.parse_args()

    topics = list(DEFAULT_NOVEL_TOPICS)
    if args.topic:
        topics.extend(args.topic)

    results = [_validate_topic(t) for t in topics]
    n_pass = sum(1 for r in results if r["passed"])

    print("=" * 100)
    print("NOVEL DOMAIN DYNAMIC TEST — registry-driven, no hardcoded expected profiles")
    print("=" * 100)
    for i, r in enumerate(results, 1):
        status = "PASS" if r["passed"] else "FAIL"
        print(f"{i:>2}. [{status}] {r['score_pct']:>3}%  {r['topic'][:72]}")
        print(f"     family={r['refined_family']} profile={r['profile']}")
        if r["failed"]:
            print(f"     failed: {', '.join(r['failed'])}")
        print(f"     clusters: {r['clusters'][:2]}")

    print("\n" + "=" * 100)
    print(f"SUMMARY: {n_pass}/{len(results)} passed")
    print("=" * 100)
    return 0 if n_pass == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
