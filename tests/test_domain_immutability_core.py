"""Tests for absolute domain immutability core."""

from __future__ import annotations

import unittest

from orion_domain_immutability_core import (
    ai_architecture_only_score,
    audit_cluster_immutability,
    audit_literature_ecosystem_firewall,
    build_cluster_immutability_lock,
    filter_refs_ecosystem_firewall,
    frozen_cluster_labels_from_payload,
    is_forbidden_generic_cluster,
    seal_cluster_immutability_lock,
)


class DomainImmutabilityCoreTests(unittest.TestCase):
    def test_forbidden_generic_clusters(self) -> None:
        self.assertTrue(is_forbidden_generic_cluster("Operational Intelligence"))
        self.assertTrue(is_forbidden_generic_cluster("Forecasting Intelligence 2"))
        self.assertFalse(is_forbidden_generic_cluster("Adaptive Corridor Congestion Stabilization"))

    def test_ai_architecture_only_penalized(self) -> None:
        ml_only = "We use reinforcement learning with transformers and federated learning."
        traffic = (
            "Urban traffic intersection congestion signal coordination vehicle flow "
            "route balancing traffic-wave propagation."
        )
        self.assertGreater(ai_architecture_only_score(ml_only), 0.4)
        self.assertLess(ai_architecture_only_score(traffic), 0.35)

    def test_cluster_seal_and_freeze(self) -> None:
        bundle = {
            "backend": "ontology_native_clustering",
            "clusters": [
                {"label": "Lithography Drift Compensation", "count": 4, "papers": []},
                {"label": "Wafer Yield Degradation Modeling", "count": 3, "papers": []},
            ],
        }
        lock = seal_cluster_immutability_lock({}, bundle, "semiconductor yield drift")
        labels = frozen_cluster_labels_from_payload({"ontology_lock": lock})
        self.assertEqual(len(labels), 2)
        self.assertIn("Lithography Drift Compensation", labels)

    def test_cluster_audit_detects_mutation(self) -> None:
        payload = {
            "ontology_lock": {
                "cluster_immutability_lock": build_cluster_immutability_lock(
                    topic="traffic",
                    methodology_bundle={
                        "clusters": [{"label": "Adaptive Corridor Congestion Stabilization", "count": 3}]
                    },
                )
            },
            "cluster_names": ["Operational Intelligence"],
        }
        audit = audit_cluster_immutability(payload)
        self.assertFalse(audit["passed"])
        self.assertTrue(any("forbidden_cluster" in v or "mutated" in v for v in audit["violations"]))

    def test_literature_ecosystem_firewall_flags_telecom_in_traffic(self) -> None:
        refs = [
            {
                "title": "Federated learning for mobile network resource allocation",
                "summary": "We optimize base station scheduling using reinforcement learning.",
            },
            {
                "title": "Adaptive signal timing for urban intersection congestion",
                "summary": "Traffic signal coordination under vehicle flow saturation and route balancing.",
            },
        ]
        audit = audit_literature_ecosystem_firewall(
            refs,
            "urban traffic intersection congestion management",
            profile="transportation",
            blocked_terms=("factory ppe", "semiconductor wafer"),
        )
        self.assertGreater(audit["contaminated_count"], 0)

    def test_filter_refs_keeps_ecosystem_aligned(self) -> None:
        refs = [
            {
                "title": "PLC state recovery synchronization under SCADA load",
                "summary": "Control loop actuators process-state synchronization OT IT coordination.",
            }
        ]
        kept, dropped = filter_refs_ecosystem_firewall(
            refs,
            "cyber-physical SCADA control loop recovery",
            profile="cyber",
        )
        self.assertEqual(len(kept), 1)
        self.assertEqual(len(dropped), 0)


if __name__ == "__main__":
    unittest.main()
