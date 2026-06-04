"""Tests for ORION X Power Tier engine."""

from __future__ import annotations

import unittest

from config.orion_x_power_tier_engine import (
    apply_power_tier_enhancements,
    build_methodology_stages_from_physics,
    dedupe_cluster_phrase_families,
    domain_confidence_reject_floor,
    power_tier_enabled,
    rank_references_by_operational_ecosystem,
    should_reject_domain_confidence,
)


class PowerTierEngineTests(unittest.TestCase):
    def test_enabled_with_governance_default(self) -> None:
        self.assertTrue(power_tier_enabled())

    def test_stricter_confidence_floor(self) -> None:
        self.assertGreaterEqual(domain_confidence_reject_floor(), 0.42)

    def test_reject_low_confidence(self) -> None:
        self.assertTrue(should_reject_domain_confidence(0.2, strict=True))
        self.assertFalse(should_reject_domain_confidence(0.9, strict=True))

    def test_dedupe_phrase_families(self) -> None:
        labels = dedupe_cluster_phrase_families(
            [
                "Traffic Congestion Prediction",
                "Corridor Congestion Forecasting",
                "YOLO License Plate Detection",
            ]
        )
        self.assertGreaterEqual(len(labels), 2)
        self.assertTrue(any("YOLO" in x or "License" in x for x in labels))

    def test_methodology_stages_count(self) -> None:
        stages = build_methodology_stages_from_physics(
            "urban traffic accident severity",
            gap="Models fail under shift.",
            physics={
                "core_objects": ["intersections"],
                "core_processes": ["queue spillback"],
                "core_failures": ["signal drift"],
                "core_deployment_environment": "field corridors",
            },
        )
        self.assertGreaterEqual(len(stages), 6)
        self.assertLessEqual(len(stages), 8)
        self.assertIn("purpose", stages[0])

    def test_rank_refs_drops_weak(self) -> None:
        refs = [
            {
                "title": "Kubernetes microservices orchestration for transformers",
                "abstract": "We use reinforcement learning and federated learning for model serving.",
            },
            {
                "title": "Urban traffic accident severity at intersections",
                "abstract": "We propose a workflow-native model evaluated on corridor holdout with latency KPIs under degraded-mode deployment.",
            },
        ]
        ranked = rank_references_by_operational_ecosystem(
            refs,
            "traffic accident severity prediction at intersections",
            profile="transportation",
            min_score=0.25,
        )
        self.assertGreaterEqual(len(ranked), 1)
        self.assertIn("accident", ranked[0]["title"].lower())

    def test_apply_power_tier(self) -> None:
        payload = {
            "topic": "PPE detection construction sites",
            "domain_intelligence": {"primary_domain": "Industrial Safety", "routing_confidence": 0.88},
            "domain_immutability_lock": {"immutability_profile": "industrial"},
            "domain_physics_contract": {"core_objects": ["cameras"], "core_deployment_environment": "site edge"},
            "ranked_references": [
                {
                    "title": "Helmet detection under edge GPUs",
                    "abstract": "We propose YOLO detection with multi-site deployment latency benchmarks and failover stress.",
                }
            ],
            "gap_dossier": "False alarms under shift.",
            "plan": "Staged rollout.",
        }
        out = apply_power_tier_enhancements(payload)
        self.assertIn("power_tier_metrics", out)
        self.assertGreater(float(out["power_tier_metrics"]["power_score"]), 40)
        self.assertIn("literature_intelligence", out)
        bundle = out.get("methodology_bundle") or {}
        self.assertTrue(bundle.get("stages"))


if __name__ == "__main__":
    unittest.main()
