"""Strong-scoring governance envelope tests."""

from __future__ import annotations

import os
import unittest
import unittest.mock

from strong_scoring_governance import (
    deep_semantic_coherence_engine,
    high_precision_ontology_collapse,
    high_tier_evidence_filter,
    strong_scoring_enabled,
    template_free_dynamic_synthesis,
)
from vstrict_lite import classify_gate_failures, lock_ontology


class StrongScoringTests(unittest.TestCase):
    def setUp(self):
        self._env_patch = unittest.mock.patch.dict(
            os.environ, {"ORION_STRONG_SCORING": "true"}, clear=False
        )
        self._env_patch.start()

    def tearDown(self):
        self._env_patch.stop()

    def test_strong_scoring_enabled(self):
        self.assertTrue(strong_scoring_enabled())

    def test_high_precision_blocks_general_ml_for_face(self):
        lock = lock_ontology(
            "Face recognition attendance with liveness anti-spoofing",
            {"computer_vision": True, "forbid_retrieval_baselines": True},
        )
        hp = high_precision_ontology_collapse(lock, topic=lock["topic_excerpt"])
        self.assertNotIn(hp["registry_key"], ("general_ml", "general_ml_research"))
        self.assertGreaterEqual(hp["ontology_precision"], 0.80)

    def test_deep_semantic_coherence_strong_tier(self):
        lock = lock_ontology("ETT electricity load forecasting", {"forecasting_mission": True})
        collapse = {
            "collapsed_ontology": "forecasting",
            "collapse_confidence": 0.72,
            "semantic_instability": False,
        }
        deep = deep_semantic_coherence_engine(
            "ETT forecasting",
            lock,
            collapse,
            qipsr_analysis={"semantic_alignment": 0.7, "coherence": 0.68, "uncertainty": 0.4},
        )
        self.assertGreaterEqual(deep["semantic_alignment_score"], 0.80)
        self.assertGreaterEqual(deep["context_coherence_score"], 0.75)
        self.assertLessEqual(deep["uncertainty"], 0.30)

    def test_template_detection(self):
        bad = template_free_dynamic_synthesis(
            "Use orchestration layer template-driven synthesis with stale planner trace."
        )
        self.assertFalse(bad["template_free"])
        good = template_free_dynamic_synthesis(
            "We propose a mission-specific face verification protocol on LFW with TAR@FAR."
        )
        self.assertTrue(good["template_free"])

    def test_template_failures_advisory_under_strong_scoring(self):
        crit, adv = classify_gate_failures(["template_boilerplate_detected"])
        self.assertNotIn("template_boilerplate_detected", crit)
        self.assertIn("template_boilerplate_detected", adv)

    def test_high_tier_literature_filter(self):
        refs = [
            {"title": "Face verification", "venue": "CVPR 2024", "credibility_score": 0.72, "composite_rank_score": 0.9},
            {"title": "Liveness", "venue": "ICCV 2023", "credibility_score": 0.68, "composite_rank_score": 0.85},
            {"title": "FRVT report", "venue": "NIST FRVT", "credibility_score": 0.65, "composite_rank_score": 0.8},
        ]
        filtered, meta = high_tier_evidence_filter(refs)
        self.assertGreaterEqual(meta["mean_credibility"], 0.70)
        self.assertGreaterEqual(meta["high_tier_venue_ratio"], 0.65)
        self.assertEqual(len(filtered), 3)


if __name__ == "__main__":
    unittest.main()
