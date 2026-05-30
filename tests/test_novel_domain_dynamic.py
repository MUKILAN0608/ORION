"""Registry-driven tests for unseen domains — no hardcoded slug→profile map."""

from __future__ import annotations

import unittest

from scripts.test_novel_domain_dynamic import DEFAULT_NOVEL_TOPICS, _validate_topic


class NovelDomainDynamicTests(unittest.TestCase):
    def test_default_novel_topics_pass_dynamic_checks(self) -> None:
        for topic in DEFAULT_NOVEL_TOPICS:
            with self.subTest(topic=topic[:60]):
                result = _validate_topic(topic)
                self.assertTrue(
                    result["checks"]["registry_resolved"],
                    msg=f"unresolved registry for {topic}",
                )
                self.assertTrue(
                    result["checks"]["systems_layer"],
                    msg=f"systems layer inactive for {topic}",
                )
                self.assertTrue(
                    result["checks"]["no_orchestration_leak"],
                    msg=f"orchestration leak for {topic}",
                )
                self.assertTrue(
                    result["checks"]["clusters_dynamic"],
                    msg=f"cluster generation failed for {topic}",
                )

    def test_custom_topic_cli_style(self) -> None:
        topic = "Orbital Debris Conjunction Screening for LEO Satellite Constellations"
        result = _validate_topic(topic)
        self.assertNotEqual(result["registry_family"], "unresolved_domain")
        self.assertGreaterEqual(result["score_pct"], 75)


if __name__ == "__main__":
    unittest.main()
