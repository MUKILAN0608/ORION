"""Tests for critical domain firewall enforcement."""

from __future__ import annotations

import unittest

from config.orion_x_critical_domain_firewall import (
    apply_critical_domain_firewall,
    audit_corpus_field_uniqueness,
    build_domain_lock_step1,
    build_firewall_bundle,
    critical_domain_firewall_enabled,
    sanitize_text_block,
    validate_methodology_name_firewall,
    validate_sentence,
)


class CriticalDomainFirewallTests(unittest.TestCase):
    def test_enabled(self) -> None:
        self.assertTrue(critical_domain_firewall_enabled())

    def test_domain_lock_step1(self) -> None:
        lock = build_domain_lock_step1(
            {
                "primary_domain": "Traffic Safety",
                "subdomain": "Accident Analytics",
                "secondary_domain": "Vision",
                "application_domain": "Urban Corridors",
            }
        )
        self.assertEqual(lock["primary_domain"], "Traffic Safety")
        self.assertNotIn("secondary_domain", lock)

    def test_reject_foreign_sentence(self) -> None:
        bundle = build_firewall_bundle(
            {
                "topic": "urban traffic accident severity at intersections",
                "domain_intelligence": {
                    "primary_domain": "Transportation Safety",
                    "routing_confidence": 0.88,
                },
                "domain_immutability_lock": {"immutability_profile": "transportation"},
            }
        )
        bundle["topic"] = "urban traffic accident severity at intersections"
        ok, viol = validate_sentence(
            "We optimize kubernetes microservices telemetry orchestration for transformer serving.",
            allowed_vocab=set(bundle["domain_vocabulary"]),
            forbidden_vocab=set(bundle["forbidden_vocabulary"]),
            topic=bundle["topic"],
        )
        self.assertFalse(ok)
        self.assertTrue(viol)

    def test_reject_title_fragment_methodology(self) -> None:
        ok, viol = validate_methodology_name_firewall("Customer Learn", topic="bank churn")
        self.assertFalse(ok)
        self.assertTrue(viol)

    def test_accept_evidence_methodology(self) -> None:
        ok, viol = validate_methodology_name_firewall(
            "Graph Neural Traffic Accident Prediction",
            topic="traffic accident severity",
            abstract="We propose a graph neural model for intersection accident severity forecasting.",
        )
        self.assertTrue(ok)
        self.assertFalse(viol)

    def test_sanitize_drops_infra_sentence(self) -> None:
        bundle = build_firewall_bundle(
            {
                "topic": "hospital sepsis triage workflow",
                "domain_intelligence": {"primary_domain": "Clinical Operations", "routing_confidence": 0.9},
                "domain_immutability_lock": {"immutability_profile": "medical_imaging"},
                "domain_physics_contract": {
                    "core_objects": ["icu patient queues"],
                    "core_processes": ["triage escalation"],
                },
            }
        )
        bundle["topic"] = "hospital sepsis triage workflow"
        text = (
            "Clinical triage under reader-fatigue couples to queue saturation. "
            "Kubernetes middleware orchestration improves transformer serving latency."
        )
        cleaned, dropped = sanitize_text_block(text, bundle)
        self.assertIn("triage", cleaned.lower())
        self.assertTrue(dropped)

    def test_confidence_retrenchment(self) -> None:
        payload = {
            "topic": "vague AI system",
            "domain_intelligence": {"primary_domain": "General", "routing_confidence": 0.2},
            "ranked_references": [{"title": f"p{i}", "relevance_score": 0.1} for i in range(20)],
            "gap_dossier": "Some gap text about kubernetes orchestration.",
        }
        out = apply_critical_domain_firewall(payload)
        self.assertLessEqual(len(out.get("ranked_references") or []), 20)
        self.assertIn("critical_domain_firewall", out)

    def test_uniqueness_audit(self) -> None:
        dup = audit_corpus_field_uniqueness(
            [
                {
                    "title": "A",
                    "paper_review": {
                        "limitations": ["Evaluation relies on headline accuracy without degraded-mode endpoints."],
                    },
                },
                {
                    "title": "B",
                    "paper_review": {
                        "limitations": ["Evaluation relies on headline accuracy without degraded-mode endpoints."],
                    },
                },
            ]
        )
        self.assertFalse(dup["passed"])


if __name__ == "__main__":
    unittest.main()
