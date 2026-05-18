"""Precision stabilization and mission-native ontology tests."""

from __future__ import annotations

import os
import unittest
from unittest.mock import patch

from precision_stabilization import (
    benchmark_family_router,
    infer_mission_native_ontology,
    pre_synthesis_preventive_gate,
    semantic_coherence_enforcer,
)
from vstrict_lite import lock_ontology, stable_ontology_collapse


class PrecisionStabilizationTests(unittest.TestCase):
    def test_mission_native_face_attendance(self):
        native = infer_mission_native_ontology(
            "Biometric attendance system with face recognition and anti-spoofing liveness",
            {"computer_vision": True, "biometrics_mission": True},
        )
        self.assertIn(
            native["mission_native_ontology"],
            (
                "biometric_attendance_ai",
                "anti_spoofing_biometrics",
                "face_recognition_security_systems",
            ),
        )
        self.assertNotEqual(native["registry_key"], "general_ml")

    def test_benchmark_router_blocks_retrieval_on_vision(self):
        lock = lock_ontology(
            "Driver fatigue segmentation on webcam",
            {"computer_vision": True, "forbid_retrieval_baselines": True},
        )
        route = benchmark_family_router(lock)
        forbidden_blob = " ".join(route.get("forbidden") or []).lower()
        self.assertIn("bm25", forbidden_blob)
        self.assertFalse(route.get("retrieval_baselines_allowed", True))

    def test_coherence_flags_retrieval_leak(self):
        lock = lock_ontology(
            "Face recognition security",
            {"computer_vision": True, "forbid_retrieval_baselines": True},
        )
        collapse = {"collapsed_ontology": "face_recognition", "collapse_confidence": 0.7}
        coh = semantic_coherence_enforcer(
            "face recognition",
            lock,
            collapse,
            context_excerpt="We will benchmark BM25 and DPR dense passage retrieval",
        )
        self.assertFalse(coh["coherence_ok"])
        self.assertTrue(coh["drift_signals"])

    def test_pre_synthesis_blocks_template(self):
        lock = lock_ontology("ETT electricity forecasting", {"forecasting_mission": True})
        gate = pre_synthesis_preventive_gate(
            topic="ETT forecasting",
            ontology_lock=lock,
            semantic_collapse={
                "collapsed_ontology": "forecasting",
                "collapse_confidence": 0.6,
                "synthesis_confidence": 0.5,
                "semantic_instability": False,
                "benchmark_routing": {"routing": "benchmark_family_router"},
                "survivors": [{"id": "h0", "composite_confidence": 0.5, "synthesis_confidence": 0.4}],
            },
            coherence={"coherence_ok": True, "coherence_score": 0.7},
            confidence={"synthesis_authority": 0.45},
            plan="Use orchestration layer template-driven synthesis with stale planner trace.",
        )
        self.assertFalse(gate["checks"].get("no_template_synthesis", True))
        template_hits = [
            f
            for f in (gate.get("failures") or [])
            + (gate.get("critical_failures") or [])
            + (gate.get("advisory_failures") or [])
            if "template" in str(f).lower()
        ]
        self.assertTrue(template_hits)

    def test_stable_collapse_suppresses_bm25_on_face(self):
        with patch.dict(os.environ, {"ORION_PRECISION_STABILIZATION": "true"}):
            lock = lock_ontology(
                "Face recognition attendance with liveness detection",
                {"computer_vision": True, "forbid_retrieval_baselines": True},
            )
            analysis = {
                "hypothesis_influence": [
                    {"text": "BM25 dense passage reranking baseline", "probability": 0.45},
                    {"text": "ArcFace embedding with TAR@FAR evaluation on LFW", "probability": 0.4},
                ],
                "alternative_hypotheses": [],
            }
            out = stable_ontology_collapse(analysis, lock, rl_gate={"rl_required": False})
            self.assertNotEqual(out.get("collapsed_ontology"), "information_retrieval")
            self.assertIn("trajectory_dominance", out)


if __name__ == "__main__":
    unittest.main()
