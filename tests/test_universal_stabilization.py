"""Unit tests for ORION universal core stabilization engines."""

from __future__ import annotations

import os
import unittest


def _forecast_lock() -> dict:
    return {
        "registry_key": "forecasting",
        "immutable": True,
        "locked": True,
        "mission_ontology": {"forecasting": True, "reinforcement_learning": False},
        "ontology_precision": 0.96,
        "ontology_drift_probability": 0.005,
    }


class TestHardOntologyLock(unittest.TestCase):
    def setUp(self) -> None:
        os.environ["ORION_UNIVERSAL_CORE_STABILIZATION"] = "true"

    def test_lock_confidence_high_for_valid_mission(self) -> None:
        from orion_universal_stabilization.engines import hard_ontology_lock_engine

        out = hard_ontology_lock_engine(_forecast_lock(), topic="flood peak forecasting")
        self.assertEqual(out["engine"], "hard_ontology_lock_engine")
        self.assertGreaterEqual(out["ontology_lock_confidence"], 0.9)

    def test_blocks_general_ml_collapse(self) -> None:
        from orion_universal_stabilization.engines import hard_ontology_lock_engine

        bad = {**_forecast_lock(), "registry_key": "general_ml"}
        out = hard_ontology_lock_engine(bad)
        self.assertFalse(out["passed"])
        self.assertIn("ontology_superclass_collapse", out["violations"])


class TestBenchmarkLineageEngine(unittest.TestCase):
    def test_blocks_bm25_in_forecasting(self) -> None:
        from orion_universal_stabilization.engines import benchmark_lineage_firewall_engine

        out = benchmark_lineage_firewall_engine(
            "We compare BM25 and DPR on MS MARCO.",
            _forecast_lock(),
        )
        self.assertEqual(out["engine"], "benchmark_lineage_firewall")
        self.assertFalse(out["passed"])


class TestForecastQuarantine(unittest.TestCase):
    def test_forecast_leak_in_non_forecast_mission(self) -> None:
        from orion_universal_stabilization.engines import forecast_template_quarantine

        lock = {
            "registry_key": "face_recognition",
            "mission_ontology": {"forecasting": False},
        }
        out = forecast_template_quarantine(
            "Horizon superiority vs seasonal naive baseline.",
            lock,
        )
        self.assertGreater(out.get("forecast_contamination", 0), 0.01)


class TestTwoStageRouter(unittest.TestCase):
    def test_router_envelope(self) -> None:
        from orion_universal_stabilization.engines import two_stage_domain_router

        out = two_stage_domain_router(
            "streamflow forecasting with LSTM",
            ["hydrology_agent"],
            _forecast_lock(),
        )
        self.assertEqual(out["engine"], "two_stage_domain_router")
        self.assertIn("stage1_ontology_lock", out)
        self.assertIn("routing_purity", out)


class TestPreSynthesisGovernance(unittest.TestCase):
    def test_pre_synthesis_engine_name(self) -> None:
        from orion_universal_stabilization.engines import pre_synthesis_governance_engine

        out = pre_synthesis_governance_engine(
            text="Report RMSE and MAE against persistence.",
            topic="flood forecasting",
            ontology_lock=_forecast_lock(),
            semantic_collapse={"collapsed_ontology": "forecasting"},
        )
        self.assertEqual(out["engine"], "pre_synthesis_governance_engine")
        self.assertIn("pre_generation_purity", out)


class TestStabilizationEnabled(unittest.TestCase):
    def test_priority_order_length(self) -> None:
        from orion_universal_stabilization.priority import FINAL_PRIORITY_ORDER

        self.assertEqual(FINAL_PRIORITY_ORDER[0], "mission_ontology")
        self.assertEqual(FINAL_PRIORITY_ORDER[-1], "semantic_similarity")


if __name__ == "__main__":
    unittest.main()
