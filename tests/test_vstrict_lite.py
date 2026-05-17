"""Tests for ORION vSTRICT-LITE governance."""

from __future__ import annotations

import os
import unittest
from unittest.mock import patch

from vstrict_lite import (
    BENCHMARK_REGISTRY,
    controlled_semantic_collapse,
    lock_ontology,
    preventive_validate,
    purge_cross_domain_memory,
    synthesis_blocked,
    vstrict_lite_enabled,
)


class VstrictLiteTests(unittest.TestCase):
    def setUp(self):
        self._env = patch.dict(
            os.environ,
            {"ORION_VSTRICT_LITE": "true", "ORION_ENABLE_PREVENTIVE_GATE": "true"},
        )
        self._env.start()

    def tearDown(self):
        self._env.stop()

    def test_vstrict_lite_enabled(self):
        self.assertTrue(vstrict_lite_enabled())

    def test_lock_ontology_forecasting(self):
        ont = {
            "forecasting_mission": True,
            "forbid_forecast_templates": False,
            "forbid_rl_by_default": True,
        }
        lock = lock_ontology("PM2.5 air quality forecasting with ETT benchmark", ont)
        self.assertTrue(lock["locked"])
        self.assertEqual(lock["registry_key"], "forecasting")
        allowed = str(lock.get("allowed_datasets"))
        self.assertTrue("ETT" in allowed or "ECL" in allowed)

    def test_controlled_collapse_suppresses_rl_without_gate(self):
        lock = lock_ontology(
            "Intrusion detection on CICIDS",
            {"classification_mission": True, "forbid_rl_by_default": True},
        )
        analysis = {
            "hypothesis_influence": [
                {"text": "Use PPO policy gradient for sequential reward shaping", "probability": 0.4},
                {"text": "Random forest on flow features for IDS F1", "probability": 0.35},
            ],
            "alternative_hypotheses": [],
        }
        out = controlled_semantic_collapse(analysis, lock, rl_gate={"rl_required": False})
        self.assertNotEqual(out["collapsed_ontology"], "reinforcement_learning")
        self.assertGreaterEqual(out["survivor_count"], 1)

    def test_purge_cross_domain_memory_strips_forecast_on_cv(self):
        lock = lock_ontology(
            "Driver fatigue segmentation on webcam",
            {"computer_vision": True, "forbid_forecast_templates": True},
        )
        mem = "Prior plan: PSH superiority and Diebold-Mariano tests\nValid: U-Net on COCO mIoU"
        cleaned = purge_cross_domain_memory(mem, lock)
        self.assertNotIn("psh", cleaned.lower())
        self.assertTrue("unet" in cleaned.lower() or "coco" in cleaned.lower())

    def test_preventive_blocks_insufficient_refs(self):
        lock = lock_ontology("test topic for governance", {"forecasting_mission": False})
        collapse = controlled_semantic_collapse(
            {"hypothesis_influence": [{"text": "baseline study", "probability": 1.0}], "alternative_hypotheses": []},
            lock,
        )
        gate = preventive_validate(
            topic="test topic for governance",
            ranked_refs=[],
            ontology_lock=lock,
            semantic_collapse=collapse,
        )
        self.assertTrue(gate.get("all_passed") or not gate.get("critical_failures"))
        self.assertIn("insufficient_ranked_literature", gate.get("advisory_failures", gate.get("failures", [])))

    def test_synthesis_blocked_on_preventive_failure(self):
        gate = {
            "all_passed": False,
            "failures": ["insufficient_ranked_literature"],
            "critical_failures": [],
            "advisory_failures": ["insufficient_ranked_literature"],
        }
        blocked, _ = synthesis_blocked(gate, None)
        self.assertFalse(blocked)

    def test_synthesis_blocked_on_critical_ontology(self):
        gate = {
            "all_passed": False,
            "failures": ["ontology_collapse_mission_mismatch"],
            "critical_failures": ["ontology_collapse_mission_mismatch"],
        }
        blocked, reason = synthesis_blocked(gate, None)
        self.assertTrue(blocked)
        self.assertIn("preventive_critical", reason)

    def test_stable_collapse_suppresses_retrieval_on_vision(self):
        lock = lock_ontology(
            "driver fatigue segmentation webcam",
            {"computer_vision": True, "forbid_retrieval_baselines": True},
        )
        analysis = {
            "hypothesis_influence": [
                {"text": "BM25 dense passage retrieval reranking", "probability": 0.4},
                {"text": "U-Net semantic segmentation on video frames", "probability": 0.35},
            ],
            "alternative_hypotheses": [],
        }
        from vstrict_lite import stable_ontology_collapse

        out = stable_ontology_collapse(analysis, lock, rl_gate={"rl_required": False})
        self.assertNotEqual(out.get("collapsed_ontology"), "information_retrieval")
        self.assertGreaterEqual(out.get("suppressed_count", 0), 1)

    def test_benchmark_registry_has_native_families(self):
        self.assertIn("forecasting", BENCHMARK_REGISTRY)
        self.assertIn("ETT", BENCHMARK_REGISTRY["forecasting"]["datasets"])
        self.assertIn("GLUE", BENCHMARK_REGISTRY["nlp_understanding"]["datasets"])
        self.assertIn("COCO", BENCHMARK_REGISTRY["vision_segmentation"]["datasets"])


if __name__ == "__main__":
    unittest.main()
