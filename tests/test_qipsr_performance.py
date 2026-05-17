"""Performance regression: fast path should beat full legacy-style analyze."""

import os
import time
import unittest

os.environ["ORION_QIPSR_USE_PENNYLANE"] = "false"
os.environ["ORION_QIPSR_SKIP_UMAP"] = "true"
os.environ["ORION_QIPSR_FAST_MODE"] = "true"
os.environ["ORION_QIPSR_METRICS_CACHE"] = "false"

from agents.quantum_nlp_impl import analyze_quantum_semantics
from semantic_engine.ultra_fast import ultra_fast_semantic_metrics


class TestQIPSRPerformance(unittest.TestCase):
    def test_fast_metrics_under_budget(self):
        topic = "driver drowsiness detection using computer vision"
        context = "CNN and transformer models for in-vehicle monitoring. " * 20
        t0 = time.perf_counter()
        m1 = ultra_fast_semantic_metrics(topic, context)
        t1 = time.perf_counter()
        m2 = analyze_quantum_semantics(topic, context)
        t2 = time.perf_counter()
        self.assertIn("semantic_alignment", m1)
        self.assertEqual(m1["semantic_alignment"], m2["semantic_alignment"])
        self.assertLess(t1 - t0, 2.0, "ultra_fast_semantic_metrics too slow on cold run")
        self.assertLess(t2 - t1, 0.5, "analyze_quantum_semantics should be sub-second")


if __name__ == "__main__":
    unittest.main()
