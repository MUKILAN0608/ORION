"""Unit tests for SaaS governance — no external services required."""

from __future__ import annotations

import os
import unittest


def _hydrology_lock() -> dict:
    return {
        "registry_key": "hydrology.flood_forecasting",
        "mission_ontology": {
            "forecasting": True,
            "retrieval_mission": False,
            "reinforcement_learning": False,
        },
        "collapsed_ontology": "hydrology.flood_forecasting",
    }


class TestBenchmarkFirewall(unittest.TestCase):
    def setUp(self) -> None:
        os.environ["ORION_SAAS_GOVERNANCE"] = "true"

    def test_blocks_retrieval_metrics_in_non_retrieval(self) -> None:
        from orion_saas_governance.benchmark_firewall import benchmark_lineage_firewall

        out = benchmark_lineage_firewall(
            "We compare BM25 and DPR baselines on MS MARCO.",
            _hydrology_lock(),
        )
        self.assertFalse(out["passed"])
        self.assertIn("retrieval_metrics_in_non_retrieval_mission", out["violations"])

    def test_allows_forecast_metrics_in_forecasting(self) -> None:
        from orion_saas_governance.benchmark_firewall import benchmark_lineage_firewall

        out = benchmark_lineage_firewall(
            "Report MAPE and RMSE against persistence baselines.",
            _hydrology_lock(),
        )
        self.assertGreater(out.get("benchmark_lineage_confidence", 0), 0)


class TestOntologyRouter(unittest.TestCase):
    def test_router_envelope(self) -> None:
        from orion_saas_governance.domain_router import ontology_pure_router

        out = ontology_pure_router(
            "flood peak forecasting",
            ["hydrology_agent"],
            _hydrology_lock(),
        )
        self.assertIn("routing_purity_score", out)
        self.assertEqual(out["engine"], "ontology_pure_router")


class TestTemplateFirewall(unittest.TestCase):
    def test_blocks_rl_template_leak(self) -> None:
        from orion_saas_governance.template_firewall import template_memory_firewall

        text = "Primary method: PPO with replay buffer and policy gradient clipping."
        out = template_memory_firewall(text, _hydrology_lock(), stage="plan")
        self.assertIn("sanitized_text", out)


class TestUniversalOntology(unittest.TestCase):
    def test_universal_ontology_engine(self) -> None:
        from orion_saas_governance.universal_core import universal_ontology_governance_engine

        out = universal_ontology_governance_engine(
            _hydrology_lock(), topic="flood peak forecasting"
        )
        self.assertEqual(out["engine"], "universal_ontology_governance_engine")
        self.assertIn("ontology_governance_passed", out)


class TestUniversalBenchmark(unittest.TestCase):
    def test_universal_benchmark_engine(self) -> None:
        from orion_saas_governance.universal_core import universal_benchmark_lineage_engine

        out = universal_benchmark_lineage_engine(
            "BM25 baseline on MS MARCO", _hydrology_lock()
        )
        self.assertEqual(out["engine"], "universal_benchmark_lineage_engine")
        self.assertFalse(out.get("benchmark_lineage_passed", True))


class TestGradeReport(unittest.TestCase):
    def test_build_universal_grade_report(self) -> None:
        from orion_saas_governance.universal_core import UniversalCoreOrchestrator

        state = {
            "ontology_lock": _hydrology_lock(),
            "semantic_collapse": {
                "ontology_precision_score": 0.96,
                "ontology_drift_probability": 0.01,
                "benchmark_lineage": {"benchmark_lineage_confidence": 0.94},
            },
            "saas_routing": {"routing_purity_score": 0.96},
            "saas_continuity": {"semantic_alignment_score": 0.91},
            "saas_literature": {"literature_purity_score": 0.9, "passed": True},
        }
        d = UniversalCoreOrchestrator().build_universal_grade_report(state)
        self.assertIn("dimensions", d)
        self.assertIn("ontology_precision", d["dimensions"])
        self.assertIn("system_description", d)
        self.assertIn("priority_order", d)


if __name__ == "__main__":
    unittest.main()
