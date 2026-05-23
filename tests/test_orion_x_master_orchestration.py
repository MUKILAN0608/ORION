import os
import unittest

os.environ["ORION_X_DEPLOYABLE_MASTER"] = "true"
os.environ["ORION_X_ENTERPRISE_ORCHESTRATION"] = "true"

from config.orion_x_master_orchestration import (
    orion_x_master_binding_block,
    orion_x_master_methodology_block,
)
from config.orion_x_orchestration import orion_x_binding_block


class OrionXMasterOrchestrationTests(unittest.TestCase):
    def test_binding_uses_master(self):
        block = orion_x_binding_block("PM2.5 air quality forecasting", compact=True)
        self.assertIn("ABSOLUTE FINAL MASTER PROMPT", block)
        self.assertIn("VALIDATOR FIRST", block.upper().replace("-", " "))
        self.assertNotIn("10/10 SCIENTIFIC REPORT GENERATION (BINDING)", block)

    def test_methodology_has_ten_steps(self):
        block = orion_x_master_methodology_block()
        self.assertIn("STEP 10", block)
        self.assertIn("Scientific Validation", block)
        self.assertIn("Optimization Framework", block)

    def test_forbidden_cluster_labels(self):
        from config.orion_x_master_orchestration import is_forbidden_cluster_label

        self.assertTrue(is_forbidden_cluster_label("qipsr_embedding_cluster"))
        self.assertTrue(is_forbidden_cluster_label("smart systems"))
        self.assertFalse(
            is_forbidden_cluster_label("Edge-Deployed Water Pollution Spectral Monitoring")
        )

    def test_master_block_has_priorities(self):
        block = orion_x_master_binding_block("edge vision", compact=True)
        self.assertIn("semantic_similarity", block.lower())


if __name__ == "__main__":
    unittest.main()
