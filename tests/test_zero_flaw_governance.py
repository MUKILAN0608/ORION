"""Zero-flaw governance envelope tests."""

from __future__ import annotations

import os
import unittest

from zero_flaw_governance import (
    fully_dynamic_ontology_native_generation,
    graceful_governance_degradation_engine,
    modality_native_benchmark_synthesizer,
    ontology_pure_domain_router,
    synthesis_blocked_zero_flaw,
    true_ontology_native_collapse_engine,
    zero_flaw_enabled,
)
from vstrict_lite import lock_ontology


class ZeroFlawGovernanceTests(unittest.TestCase):
    def setUp(self):
        self._patch = unittest.mock.patch.dict(
            os.environ, {"ORION_ZERO_FLAWR": "true"}, clear=False
        )
        self._patch.start()

    def tearDown(self):
        self._patch.stop()

    def test_enabled(self):
        self.assertTrue(zero_flaw_enabled())

    def test_ontology_native_collapse_face(self):
        lock = lock_ontology(
            "Face verification attendance liveness",
            {"computer_vision": True, "forbid_retrieval_baselines": True},
        )
        hp = true_ontology_native_collapse_engine(lock, topic=lock["topic_excerpt"])
        self.assertNotIn(hp["registry_key"], ("general_ml", "general_ml_research"))
        self.assertGreaterEqual(hp["ontology_precision_score"], 0.95)

    def test_modality_strips_bm25(self):
        lock = lock_ontology("Face recognition", {"computer_vision": True})
        out = modality_native_benchmark_synthesizer(
            "We will use BM25 and MRR@10 as primary metrics.",
            lock,
        )
        self.assertIn("retrieval_metrics", str(out.get("removed_contaminants")))
        self.assertLessEqual(out["benchmark_contamination_probability"], 0.02)

    def test_graceful_degradation_survivability(self):
        deg = graceful_governance_degradation_engine(
            preventive_gate={"failures": ["template_boilerplate_detected"], "all_passed": False},
            semantic_collapse={"semantic_coherence": {"coherence_tier": "zero_flaw"}},
        )
        self.assertGreaterEqual(deg["synthesis_survivability"], 0.90)
        self.assertFalse(deg["block_synthesis"])

    def test_synthesis_not_blocked_on_template(self):
        blocked, reason = synthesis_blocked_zero_flaw(
            {"failures": ["template_boilerplate_detected"], "critical_failures": []},
            None,
            semantic_collapse={"semantic_coherence": {"coherence_tier": "zero_flaw"}},
        )
        self.assertFalse(blocked)

    def test_routing_purity(self):
        lock = lock_ontology("Face recognition", {"computer_vision": True})
        out = ontology_pure_domain_router(
            topic="face",
            routed_agents=["literature_agent", "information_retrieval", "benchmark_validator"],
            ontology_lock=lock,
        )
        self.assertNotIn("information_retrieval", out["routed_agents"])
        self.assertGreaterEqual(out["routing_purity_score"], 0.5)

    def test_dynamic_generation(self):
        good = fully_dynamic_ontology_native_generation(
            "Mission-specific face verification protocol on LFW with TAR@FAR evaluation."
        )
        self.assertTrue(good["template_free"])


if __name__ == "__main__":
    import unittest.mock

    unittest.main()
