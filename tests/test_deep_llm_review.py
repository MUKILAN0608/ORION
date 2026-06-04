"""Tests for deep LLM paper review (mocked Gemini)."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from orion_deep_llm_review import (
    build_single_paper_review_prompt,
    deep_llm_review_enabled,
    enrich_references_deep_llm,
    normalize_llm_review_payload,
)


class DeepLlmReviewTests(unittest.TestCase):
    def test_prompt_contains_governance(self) -> None:
        prompt = build_single_paper_review_prompt(
            {
                "title": "YOLO helmet detection on construction sites",
                "abstract": "We propose a real-time detector evaluated on site footage with mAP and latency KPIs.",
            },
            "PPE detection construction",
            profile="industrial",
        )
        self.assertIn("peer reviewer", prompt.lower())
        self.assertIn("JSON", prompt)
        self.assertIn("Operational Modeling", prompt)

    def test_normalize_valid_payload(self) -> None:
        ref = {"title": "Test paper", "abstract": "We propose graph neural traffic prediction."}
        parsed = {
            "scientific_contribution": "Addresses corridor congestion under signal drift.",
            "core_methodology": "Graph Neural Traffic Prediction",
            "novelty": "Joint queue spillback modeling.",
            "strengths": ["Reports latency percentiles"],
            "limitations": ["Synthetic holdout only"],
            "deployment_weaknesses": ["Edge rollout underspecified"],
            "benchmark_weaknesses": ["No degraded-mode co-primary"],
            "ood_weaknesses": ["IID split"],
            "scalability_weaknesses": ["Single city"],
            "reproducibility_risks": ["No code release"],
            "future_extensions": ["Multi-city stress"],
        }
        review = normalize_llm_review_payload(parsed, ref, topic="traffic")
        self.assertIsNotNone(review)
        assert review is not None
        self.assertEqual(review["review_source"], "gemini_deep")
        self.assertIn("Graph", review["core_methodology"])

    @patch.dict("os.environ", {"GEMINI_API_KEY": "test-key", "ORION_DEEP_LLM_REVIEW": "true"})
    @patch("gemini_client.ask_gemini")
    def test_enrich_mocked_gemini(self, mock_ask) -> None:
        mock_ask.return_value = """{
          "scientific_contribution": "Improves helmet compliance monitoring.",
          "core_methodology": "YOLO-Based Helmet Detection",
          "novelty": "Multi-camera edge fusion.",
          "strengths": ["Real-time mAP on site footage"],
          "limitations": ["Night-shift glare not stressed"],
          "deployment_weaknesses": ["Thermal throttling omitted"],
          "benchmark_weaknesses": ["No failover latency KPI"],
          "ood_weaknesses": ["Clean split bias"],
          "scalability_weaknesses": ["Single contractor site"],
          "reproducibility_risks": ["Weights not released"],
          "future_extensions": ["Cross-site harmonization"]
        }"""
        with patch("orion_deep_llm_review.deep_llm_review_enabled", return_value=True):
            refs = [
                {
                    "title": "Helmet detection",
                    "abstract": "We propose YOLO for PPE on construction sites with deployment metrics.",
                    "operational_ecosystem_score": 0.8,
                }
            ]
            enriched, tel = enrich_references_deep_llm(refs, "PPE construction sites", {"profile": "industrial"})
            self.assertEqual(tel.get("reviewed"), 1)
            pr = enriched[0].get("paper_review") or {}
            self.assertEqual(pr.get("review_source"), "gemini_deep")
            self.assertIn("YOLO", pr.get("core_methodology", ""))

    def test_disabled_without_key(self) -> None:
        with patch.dict("os.environ", {"GEMINI_API_KEY": "", "ORION_DEEP_LLM_REVIEW": "true"}, clear=False):
            with patch("orion_deep_llm_review.deep_llm_review_enabled", return_value=False):
                enriched, tel = enrich_references_deep_llm([{"title": "t"}], "topic")
                self.assertFalse(tel.get("enabled"))


if __name__ == "__main__":
    unittest.main()
