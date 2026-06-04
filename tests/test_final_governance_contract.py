"""Tests for ORION X Final Governance Contract (Rules 1–12)."""

from __future__ import annotations

import unittest

from config.orion_x_final_governance_contract import (
    ENTERPRISE_REPORT_SECTIONS,
    PAPER_REVIEW_REQUIRED_FIELDS,
    apply_final_governance_contract,
    build_domain_physics_contract,
    build_enterprise_report_contract,
    evidence_native_methodology_suffix,
    final_governance_enabled,
    heal_methodology_label,
    is_forbidden_benchmark_label,
    is_forbidden_methodology_name,
    sanitize_domain_dict,
    strip_forbidden_domain_keys,
    trim_methodology_stages,
)


class FinalGovernanceContractTests(unittest.TestCase):
    def test_enabled_by_default(self) -> None:
        self.assertTrue(final_governance_enabled())

    def test_forbidden_methodology_buzzwords(self) -> None:
        self.assertTrue(is_forbidden_methodology_name("Operational Modeling"))
        self.assertTrue(is_forbidden_methodology_name("Forecasting Intelligence"))
        self.assertFalse(is_forbidden_methodology_name("YOLO-Based License Plate Detection"))

    def test_forbidden_benchmark_templates(self) -> None:
        self.assertTrue(is_forbidden_benchmark_label("published fusion baseline"))
        self.assertFalse(is_forbidden_benchmark_label("runway occupancy latency percentiles"))

    def test_sanitize_domain_strips_hybrid(self) -> None:
        raw = {
            "primary_domain": "Traffic Safety",
            "subdomain": "Accident Analytics",
            "secondary_domain": "Computer Vision",
            "hybrid_domain": "Multimodal",
        }
        cleaned = sanitize_domain_dict(raw)
        self.assertEqual(cleaned.get("primary_domain"), "Traffic Safety")
        self.assertNotIn("secondary_domain", cleaned)
        self.assertNotIn("hybrid_domain", cleaned)

    def test_heal_methodology_label(self) -> None:
        healed = heal_methodology_label("Operational Modeling", topic="license plate detection yolo")
        self.assertNotIn("operational modeling", healed.lower())
        self.assertGreater(len(healed), 8)

    def test_evidence_native_suffix_not_operational_modeling(self) -> None:
        suffix = evidence_native_methodology_suffix("traffic prediction lstm", "")
        self.assertNotEqual(suffix.lower(), "operational modeling")

    def test_enterprise_report_fourteen_sections(self) -> None:
        self.assertEqual(len(ENTERPRISE_REPORT_SECTIONS), 14)
        section_ids = [s for s, _ in ENTERPRISE_REPORT_SECTIONS]
        self.assertIn("existing_research_landscape", section_ids)

    def test_domain_physics_contract_axes(self) -> None:
        physics = build_domain_physics_contract(
            "urban traffic congestion signal coordination",
            profile="transportation",
            family="traffic_safety",
        )
        for key in (
            "core_objects",
            "core_processes",
            "core_failures",
            "core_constraints",
            "core_kpis",
            "core_dynamics",
            "core_deployment_environment",
        ):
            self.assertIn(key, physics)
            self.assertTrue(physics.get(key) is not None and physics.get(key) != "")

    def test_trim_methodology_stages_cap(self) -> None:
        stages = [{"purpose": f"p{i}", "input": "i", "processing": "p", "output": "o", "why_it_solves_the_gap": "g"} for i in range(12)]
        trimmed = trim_methodology_stages(stages)
        self.assertLessEqual(len(trimmed), 8)

    def test_apply_governance_enriches_payload(self) -> None:
        payload = {
            "topic": "PPE detection on construction sites",
            "domain_intelligence": {
                "primary_domain": "Industrial Safety",
                "secondary_domain": "Vision",
            },
            "domain_immutability_lock": {"immutability_profile": "industrial"},
            "ranked_references": [
                {
                    "title": "Real-time helmet detection under edge compute",
                    "abstract": "We propose a YOLO-based detector evaluated on site footage with mAP reporting.",
                }
            ],
            "executive_summary": "Executive overview.",
            "gap_dossier": "Gap narrative.",
            "plan": "Six-stage plan.",
        }
        out = apply_final_governance_contract(payload)
        self.assertIn("final_governance_contract", out)
        self.assertIn("enterprise_report_contract", out)
        self.assertIn("domain_physics_contract", out)
        self.assertNotIn("secondary_domain", out.get("domain_intelligence") or {})
        ref = (out.get("ranked_references") or [{}])[0]
        review = ref.get("paper_review") if isinstance(ref, dict) else {}
        if review:
            for field in PAPER_REVIEW_REQUIRED_FIELDS:
                self.assertIn(field, review)

    def test_strip_forbidden_domain_keys_top_level(self) -> None:
        out = strip_forbidden_domain_keys({"hybrid_domain": "x", "topic": "t"})
        self.assertNotIn("hybrid_domain", out)

    def test_build_enterprise_report_contract_keys(self) -> None:
        sections = build_enterprise_report_contract(
            {"topic": "flood nowcast", "executive_summary": "Summary.", "gap_dossier": "Gap."},
            "flood nowcast",
        )
        self.assertIn("executive_summary", sections)
        self.assertIn("existing_research_landscape", sections)
        self.assertIn("reviewer_verdict", sections)


if __name__ == "__main__":
    unittest.main()
