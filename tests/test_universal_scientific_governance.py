"""Tests for ORION X Universal Scientific Governance Prompt."""

from __future__ import annotations

import unittest

from config.orion_x_final_governance_contract import ENTERPRISE_REPORT_SECTIONS, apply_final_governance_contract
from config.orion_x_universal_scientific_governance import (
    UNIVERSAL_ENTERPRISE_REPORT_SECTIONS,
    apply_universal_scientific_governance,
    audit_ontology_report,
    build_existing_research_landscape,
    universal_governance_prompt,
    universal_scientific_governance_enabled,
)


class UniversalScientificGovernanceTests(unittest.TestCase):
    def test_enabled_by_default(self) -> None:
        self.assertTrue(universal_scientific_governance_enabled())

    def test_fourteen_report_sections(self) -> None:
        self.assertEqual(len(UNIVERSAL_ENTERPRISE_REPORT_SECTIONS), 14)
        self.assertEqual(len(ENTERPRISE_REPORT_SECTIONS), 14)
        ids = [s for s, _ in UNIVERSAL_ENTERPRISE_REPORT_SECTIONS]
        self.assertIn("existing_research_landscape", ids)
        self.assertEqual(ids[3], "existing_research_landscape")

    def test_universal_prompt_contains_domain_lock(self) -> None:
        prompt = universal_governance_prompt(
            topic="runway incursion detection",
            domain_lock={
                "primary_domain": "Aviation Safety",
                "subdomain": "Runway Operations",
                "application_domain": "Airport Surface Movement",
            },
        )
        self.assertIn("DOMAIN CORRECTNESS", prompt)
        self.assertIn("Aviation Safety", prompt)
        self.assertIn("14 sections", prompt)
        self.assertIn("ONTOLOGY AUDIT", prompt)

    def test_build_existing_research_landscape(self) -> None:
        body = build_existing_research_landscape(
            {
                "literature_landscape": {
                    "scientific_trends": ["Edge vision for low-visibility ops"],
                    "dominant_methodologies": ["YOLO-based detection"],
                    "literature_consensus": "Benchmarks lag field weather stress.",
                }
            }
        )
        self.assertIn("Scientific trends", body)
        self.assertIn("Edge vision", body)

    def test_apply_universal_attaches_metadata(self) -> None:
        out = apply_universal_scientific_governance(
            {
                "topic": "PPE detection",
                "domain_intelligence": {"primary_domain": "Industrial Safety"},
                "executive_summary": "Summary for auditors.",
            }
        )
        self.assertIn("universal_scientific_governance", out)
        self.assertIn("ontology_audit", out)
        erc = out.get("enterprise_report_contract") or {}
        self.assertIn("executive_summary", erc)

    def test_final_governance_includes_universal_audit(self) -> None:
        out = apply_final_governance_contract(
            {
                "topic": "traffic signal coordination",
                "domain_intelligence": {"primary_domain": "Transportation"},
                "domain_immutability_lock": {"immutability_profile": "transportation"},
                "executive_summary": "Exec.",
                "gap_dossier": "Gap.",
            }
        )
        self.assertIn("ontology_audit", out)
        sections = (out.get("final_governance_contract") or {}).get("report_sections") or []
        self.assertEqual(len(sections), 14)

    def test_ontology_audit_runs_without_crash(self) -> None:
        audit = audit_ontology_report(
            {"topic": "flood nowcast", "executive_summary": "Hydrology-focused executive summary."},
            topic="flood nowcast",
        )
        self.assertIn("passed", audit)
        self.assertIn("sections_audited", audit)


if __name__ == "__main__":
    unittest.main()
