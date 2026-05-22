"""Unit tests for ORION Expansion Layer."""

from __future__ import annotations

import os
import unittest


class TestExpansionOrchestration(unittest.TestCase):
    def setUp(self) -> None:
        os.environ["ORION_EXPANSION_ENABLED"] = "true"

    def test_agent_selection(self) -> None:
        from orion_expansion.orchestration.adaptive import AdaptiveOrchestrationEngine

        eng = AdaptiveOrchestrationEngine()
        out = eng.select_agents(["planner_agent", "gap_agent", "literature_agent"])
        self.assertIn("selected", out)
        self.assertLessEqual(len(out["selected"]), 4)

    def test_branch_pruning(self) -> None:
        from orion_expansion.orchestration.adaptive import AdaptiveOrchestrationEngine

        eng = AdaptiveOrchestrationEngine()
        branches = [
            {"uncertainty": 0.2, "ontology_alignment": 0.9},
            {"uncertainty": 0.9},
        ]
        out = eng.prune_branches(branches)
        self.assertEqual(out["pruned_count"], 1)


class TestDomainSwarms(unittest.TestCase):
    def test_match_climate(self) -> None:
        from orion_expansion.domain_swarms.registry import match_domain_swarms

        out = match_domain_swarms(
            {"registry_key": "hydrology.flood_forecasting"},
            "climate flood forecasting",
        )
        self.assertTrue(out["matched_swarms"])


class TestAnalytics(unittest.TestCase):
    def test_citation_analytics(self) -> None:
        from orion_expansion.analytics.engine import DistributedAnalyticsEngine

        papers = [
            {"title": "A", "year": 2024, "citationCount": 10},
            {"title": "B", "year": 2023, "citationCount": 100},
        ]
        out = DistributedAnalyticsEngine().citation_analytics(papers)
        self.assertEqual(out["total_citations"], 110)


class TestExpansionEngine(unittest.TestCase):
    def test_health(self) -> None:
        from orion_expansion.engine import OrionExpansionEngine

        h = OrionExpansionEngine().health()
        self.assertIn("components", h)


if __name__ == "__main__":
    unittest.main()
