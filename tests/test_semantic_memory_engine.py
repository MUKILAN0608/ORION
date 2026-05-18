"""Unit tests for ORION Advanced Distributed Semantic Memory (no external services)."""

from __future__ import annotations

import unittest


class TestSemanticMemoryCompression(unittest.TestCase):
    def test_adaptive_compress_uncertainty(self):
        from orion_semantic_memory.compression import adaptive_semantic_compress

        long = "First sentence here. " * 20 + "Second with digits 42. " * 5
        low_u = adaptive_semantic_compress(long, uncertainty=0.1, token_budget=40)
        high_u = adaptive_semantic_compress(long, uncertainty=0.95, token_budget=40)
        self.assertLessEqual(len(high_u.split()), 41)
        self.assertLessEqual(len(low_u.split()), 41)

    def test_topic_hint_prioritizes_overlap(self):
        from orion_semantic_memory.compression import adaptive_semantic_compress

        text = "Generic methods apply. Flood hydrology calibration is critical for basins."
        out = adaptive_semantic_compress(
            text,
            uncertainty=0.3,
            token_budget=25,
            topic_hint="flood hydrology calibration",
        )
        self.assertIn("Flood", out)


class TestHierarchicalLayers(unittest.TestCase):
    def test_build_layers(self):
        from orion_semantic_memory.layers import build_hierarchical_layers

        layers = build_hierarchical_layers(
            topic="flood forecasting",
            literature_summary="paper a",
            gap_dossier="gap b",
            plan_excerpt="plan c",
            ontology_registry_key="forecasting",
            uncertainty=0.4,
            token_budget=200,
        )
        self.assertEqual(len(layers), 3)
        self.assertEqual(layers[0].layer_id, "L0")
        self.assertEqual(layers[2].layer_id, "L2")


class TestPropagation(unittest.TestCase):
    def test_qipsr_uncertainty(self):
        from orion_semantic_memory.propagation import qipsr_uncertainty

        self.assertGreater(qipsr_uncertainty({}), 0)
        self.assertLessEqual(qipsr_uncertainty({"uncertainty": 0.2}), 1.0)


if __name__ == "__main__":
    unittest.main()
