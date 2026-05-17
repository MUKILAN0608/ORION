"""Deterministic tests for QIPSR (CPU, reproducible seed)."""

import asyncio
import os
import unittest

os.environ["ORION_QIPSR_SEED"] = "42"
os.environ["ORION_QIPSR_USE_PENNYLANE"] = "false"
os.environ["ORION_QIPSR_MAX_HYPOTHESES"] = "5"

from semantic_engine.convergence.convergence import converge_semantic_state
from semantic_engine.core.representation import initialize_state
from semantic_engine.dependency.semantic_dependency_graph import SemanticDependencyGraph
from semantic_engine.engine import ProbabilisticSemanticEngine


class TestQIPSR(unittest.TestCase):
    def test_initialize_and_converge(self):
        state = initialize_state("flood prediction", ["flood model", "hydrology forecast", "rainfall"])
        state.normalize()
        out = converge_semantic_state(state)
        self.assertIn("selected_interpretation", out)
        self.assertGreaterEqual(out["confidence"], 0.0)
        self.assertLessEqual(out["uncertainty"], 1.0)
        probs = [h.probability for h in state.hypotheses]
        self.assertAlmostEqual(sum(probs), 1.0, places=4)

    def test_dependency_graph(self):
        g = SemanticDependencyGraph()
        g.build_from_texts(["air quality", "pm2.5 forecast", "atmospheric model"])
        d = g.dependency("n0", "n1")
        self.assertGreaterEqual(d, 0.0)

    def test_engine_analyze(self):
        engine = ProbabilisticSemanticEngine()
        result = asyncio.run(engine.analyze("driver drowsiness detection", "CNN monitoring"))
        self.assertIn("convergence", result)
        self.assertIn("disclaimer", result)
        self.assertIn("visualization", result)

    def test_probabilistic_retrieval(self):
        engine = ProbabilisticSemanticEngine()
        docs = [
            {"id": "1", "text": "CNN for driver monitoring"},
            {"id": "2", "text": "transformer attention for drowsiness"},
            {"id": "3", "text": "unrelated ocean currents"},
        ]
        out = asyncio.run(engine.retrieve("driver drowsiness", docs))
        self.assertTrue(out["results"])
        self.assertGreater(out["results"][0]["score"], 0)


if __name__ == "__main__":
    unittest.main()
