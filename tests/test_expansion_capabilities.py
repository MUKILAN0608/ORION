"""Tests for expansion optional capabilities and RL policy."""

from __future__ import annotations

import os
import unittest


class TestCapabilities(unittest.TestCase):
    def test_probe_returns_summary(self) -> None:
        from orion_expansion.capabilities import get_capabilities

        s = get_capabilities().summary()
        self.assertIn("orchestration", s)
        self.assertIn("multimodal", s)
        self.assertIn("fully_provisioned", s)

    def test_thompson_bandit(self) -> None:
        from orion_expansion.orchestration.rl_policy import ThompsonSamplingBandit

        b = ThompsonSamplingBandit()
        arms = ["a", "b", "c", "d"]
        sel = b.select(arms, k=2)
        self.assertEqual(len(sel), 2)
        b.update("a", 0.9)
        b.update("b", 0.1)


class TestMultimodalFusion(unittest.TestCase):
    def test_fuse_with_equations(self) -> None:
        from orion_expansion.multimodal.pipeline import MultimodalScientificPipeline

        out = MultimodalScientificPipeline().fuse_multimodal(
            text="Energy $E=mc^2$ and results in Table 1.",
            tables=[{"preview": ["col1", "col2"]}],
        )
        self.assertIn("fused_text", out)
        self.assertGreater(out.get("equation_count", 0), 0)


if __name__ == "__main__":
    unittest.main()
