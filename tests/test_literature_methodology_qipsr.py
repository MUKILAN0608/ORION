"""QIPSR literature methodology clustering tests."""

from __future__ import annotations

import os
import unittest
from unittest.mock import patch

from semantic_engine.embeddings import batch_cosine_similarity
from semantic_engine.literature_methodology_qipsr import (
    analyze_literature_methodologies,
    methodology_qipsr_enabled,
)
import numpy as np


class LiteratureMethodologyQipsrTests(unittest.TestCase):
    def setUp(self):
        self._env = patch.dict(
            os.environ,
            {"ORION_QIPSR_ENABLED": "true", "ORION_QIPSR_METHODOLOGY": "true"},
        )
        self._env.start()

    def tearDown(self):
        self._env.stop()

    def test_enabled(self):
        self.assertTrue(methodology_qipsr_enabled())

    def test_batch_cosine_multi_centroid(self):
        m = np.random.randn(4, 8).astype(np.float32)
        m /= np.linalg.norm(m, axis=1, keepdims=True) + 1e-8
        c = np.random.randn(3, 8).astype(np.float32)
        c /= np.linalg.norm(c, axis=1, keepdims=True) + 1e-8
        sims = batch_cosine_similarity(m, c)
        self.assertEqual(sims.shape, (4, 3))

    def test_batch_cosine_flattened_centroids_legacy(self):
        """1920 = 5*384 — legacy bug path must auto-reshape to (5, 384)."""
        m = np.random.randn(10, 384).astype(np.float32)
        m /= np.linalg.norm(m, axis=1, keepdims=True) + 1e-8
        flat = np.random.randn(5, 384).astype(np.float32)
        flat /= np.linalg.norm(flat, axis=1, keepdims=True) + 1e-8
        sims = batch_cosine_similarity(m, flat.ravel())
        self.assertEqual(sims.shape, (10, 5))

    def test_clusters_and_labels(self):
        refs = [
            {
                "title": "Temporal fusion transformer for multi-horizon electricity load forecasting",
                "abstract": "We propose a temporal fusion transformer evaluated on ETT and ECL datasets with RMSE metrics.",
            },
            {
                "title": "LSTM encoder-decoder for short-term load prediction",
                "abstract": "Bidirectional LSTM sequence model for time series forecasting on hourly electricity data.",
            },
            {
                "title": "U-Net semantic segmentation for medical CT scans",
                "abstract": "Convolutional encoder-decoder with mIoU on organ segmentation benchmarks.",
            },
        ]
        bundle = analyze_literature_methodologies(
            "electricity load forecasting with transformers",
            refs,
        )
        enriched = bundle.get("enriched_refs") or []
        self.assertEqual(len(enriched), 3)
        for r in enriched:
            self.assertEqual(r.get("methodology_source"), "ontology_native_cluster")
            self.assertTrue(str(r.get("methodology", "")).strip())
            self.assertTrue(str(r.get("methodology_family", "")).strip())
            self.assertTrue(str(r.get("methodology_group_id", "")).startswith("methodology_group_"))
        families = [r.get("methodology_family") for r in enriched]
        self.assertGreaterEqual(len(set(families)), 1)
        clusters = bundle.get("clusters") or []
        self.assertGreaterEqual(len(clusters), 1)
        cluster_labels = [c.get("label") for c in clusters]
        self.assertEqual(len(cluster_labels), len(set(l.lower() for l in cluster_labels)))
        self.assertIn("qipsr", bundle.get("backend", ""))
        brief = bundle.get("gap_novelty_brief") or ""
        self.assertIn("methodology_groups", brief)


if __name__ == "__main__":
    unittest.main()
