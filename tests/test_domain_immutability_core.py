"""Tests for absolute domain immutability core."""

from __future__ import annotations

import os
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

    def test_infrastructure_only_routing_penalized(self) -> None:
        from config.orion_x_absolute_domain_directive import score_infrastructure_only_routing

        infra = "Kubernetes microservices telemetry orchestration middleware distributed serving."
        ops = (
            "Hospital sepsis triage icu workflow clinician escalation bedside monitoring "
            "patient deterioration cascade."
        )
        self.assertGreater(score_infrastructure_only_routing(infra), 0.35)
        self.assertLess(score_infrastructure_only_routing(ops), 0.35)

    def test_strict_gate_rejects_ai_architecture_dominance(self) -> None:
        from config.orion_x_strict_domain_enforcement import validate_domain_resolution

        gate = validate_domain_resolution(
            topic="AI-based prediction with transformers and RL orchestration",
            registry_key="traffic_safety",
            immutability_profile="transportation",
            routing_confidence=0.9,
            strict_domain_lock=True,
            operational_ecosystem_lock=False,
            operational_semantics_score=0.12,
            ai_architecture_only_score=0.72,
        )
        self.assertFalse(gate["passed"])
        self.assertIn("weak_operational_ecosystem_lock", gate["violations"])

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

    def test_no_cross_domain_rejects_foreign_paper_without_backfill(self) -> None:
        import os

        os.environ["ORION_NO_CROSS_DOMAIN"] = "true"
        refs = [
            {
                "title": "Federated learning for mobile network resource allocation",
                "summary": "We optimize base station scheduling using reinforcement learning.",
            },
            {
                "title": "PLC state recovery synchronization under SCADA load",
                "summary": "Control loop actuators process-state synchronization OT IT coordination.",
            },
        ]
        kept, dropped = filter_refs_ecosystem_firewall(
            refs,
            "cyber-physical SCADA control loop recovery",
            profile="cyber",
        )
        self.assertEqual(len(kept), 1)
        self.assertEqual(len(dropped), 1)
        titles = " ".join(str(r.get("title") or "") for r in kept).lower()
        self.assertNotIn("federated", titles)
        self.assertNotIn("mobile network", titles)
        self.assertIn("scada", titles)


    def test_strict_domain_gate_rejects_unresolved(self) -> None:
        from config.orion_x_strict_domain_enforcement import (
            strict_domain_enforcement_enabled,
            validate_domain_resolution,
        )

        os.environ["ORION_STRICT_DOMAIN_ENFORCEMENT"] = "true"
        self.assertTrue(strict_domain_enforcement_enabled())
        gate = validate_domain_resolution(
            topic="urban traffic congestion",
            registry_key="unresolved_domain",
            immutability_profile="general",
            routing_confidence=0.2,
            strict_domain_lock=True,
        )
        self.assertFalse(gate["passed"])
        self.assertIn("unresolved_registry_family", gate["violations"])

    def test_registry_reaches_two_thousand_domains(self) -> None:
        from config.orion_x_domain_registry import DOMAIN_ALIAS_GROUPS

        self.assertGreaterEqual(len(DOMAIN_ALIAS_GROUPS), 2000)

    def test_whole_word_titles_cover_all_families(self) -> None:
        from config.orion_x_domain_family_titles import DOMAIN_FAMILY_WHOLE_WORD_TITLES, whole_word_title_for_family
        from config.orion_x_domain_registry import DOMAIN_ALIAS_GROUPS

        self.assertEqual(len(DOMAIN_FAMILY_WHOLE_WORD_TITLES), len(DOMAIN_ALIAS_GROUPS))
        for family in DOMAIN_ALIAS_GROUPS:
            title = whole_word_title_for_family(family)
            self.assertTrue(title)
            self.assertNotIn("_", title)

    def test_road_accident_topic_locks_traffic_safety(self) -> None:
        from config.orion_x_domain_family_titles import whole_word_title_for_family
        from config.orion_x_domain_registry import resolve_domain_family

        topic = "AI-Based Road Accident Severity Prediction System"
        family = resolve_domain_family(topic)
        self.assertEqual(family, "traffic_safety")
        self.assertEqual(
            whole_word_title_for_family(family),
            "Traffic Safety and Road Accident Analytics",
        )

    def test_extended_domain_families_registered(self) -> None:
        from config.orion_x_extended_domain_families import EXTENDED_DOMAIN_ALIAS_GROUPS, EXTENDED_DOMAIN_FAMILY_TITLES
        from config.orion_x_domain_registry import DOMAIN_ALIAS_GROUPS, resolve_domain_family

        self.assertGreaterEqual(len(EXTENDED_DOMAIN_ALIAS_GROUPS), 200)
        for key in EXTENDED_DOMAIN_ALIAS_GROUPS:
            self.assertIn(key, DOMAIN_ALIAS_GROUPS)
            self.assertIn(key, EXTENDED_DOMAIN_FAMILY_TITLES)
        self.assertEqual(resolve_domain_family("Pedestrian crosswalk crash risk near schools"), "pedestrian_safety")
        self.assertEqual(resolve_domain_family("Ransomware encryption spike SOC triage"), "ransomware_soc_analytics")
        self.assertEqual(resolve_domain_family("Sepsis early warning qSOFA alert before septic shock"), "sepsis_early_prediction")
        self.assertEqual(
            resolve_domain_family("Road pavement IRI cracking survey for highway maintenance"),
            "pavement_condition_survey",
        )
        self.assertEqual(resolve_domain_family("Fake news claim verification pipeline for publishers"), "news_misinformation_detection")


if __name__ == "__main__":
    unittest.main()
