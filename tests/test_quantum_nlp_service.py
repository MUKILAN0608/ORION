import os
import unittest

os.environ["ORION_QIPSR_ULTRA_FAST"] = "true"
os.environ["ORION_QIPSR_SKIP_QUANTUM_LLM_AGENT"] = "true"

from agents.quantum_nlp_service import (
    run_quantum_semantics,
    skip_quantum_llm_agent,
    without_quantum_llm_agent,
)
from agents.vnext_agents import run_specialist_brief


class TestQuantumNLPService(unittest.TestCase):
    def test_skip_llm_agent(self):
        self.assertTrue(skip_quantum_llm_agent())

    def test_filter_agent_list(self):
        ids = without_quantum_llm_agent(["quantum_nlp", "semantic_similarity"])
        self.assertEqual(ids, ["semantic_similarity"])

    def test_scores_shape(self):
        s = run_quantum_semantics("flood prediction", "hydrology CNN")
        self.assertIn("semantic_alignment", s)

    def test_specialist_brief_no_gemini(self):
        text = run_specialist_brief(
            "Quantum NLP Agent",
            "Detect hidden semantic relations.",
            "driver drowsiness",
            "CNN monitoring",
            max_tokens=50,
        )
        self.assertIn("multi-hypothesis", text.lower())


if __name__ == "__main__":
    unittest.main()
