"""Calibrated scientific scoring tests."""

from __future__ import annotations

import unittest

from precision_stabilization import detect_cross_domain_contamination
from scientific_scoring_calibration import evaluate_calibrated_plan


class ScientificScoringCalibrationTests(unittest.TestCase):
    def test_cross_domain_detects_retrieval_on_vision(self):
        lock = {
            "registry_key": "face_recognition",
            "mission_ontology": {"forbid_retrieval_baselines": True, "computer_vision": True},
            "forbidden_cross_domain": ["BM25"],
        }
        hits = detect_cross_domain_contamination("We benchmark BM25 and DPR reranking", lock)
        self.assertIn("retrieval_baselines_leak", hits)

    def test_calibrated_score_rewards_ontology_aligned_plan(self):
        plan = (
            "We evaluate face verification on LFW with TAR@FAR and EER. "
            "Baselines include ArcFace and mobile CNN. Deployment latency p99 under 50ms. "
            "Ablation on lighting OOD and anti-spoofing gate. Reproducibility: seeds, docker, github."
        )
        lock = {
            "registry_key": "face_recognition",
            "allowed_metrics": ["TAR@FAR", "EER"],
            "allowed_datasets": ["LFW"],
            "mission_native": {"mission_native_confidence": 0.72},
            "benchmark_card": {"native_metrics": ["TAR@FAR", "EER"]},
        }
        ev = evaluate_calibrated_plan(plan, ontology_lock=lock)
        self.assertGreaterEqual(ev["total_score"], 0.52)
        self.assertGreaterEqual(ev["ontology_consistency_score"], 0.5)
        self.assertEqual(ev["calibration_mode"], "ontology_native_v1")


if __name__ == "__main__":
    unittest.main()
