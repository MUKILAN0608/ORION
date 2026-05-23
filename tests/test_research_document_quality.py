import os
import unittest

os.environ["ORION_X_RESEARCH_DOCUMENT_QUALITY"] = "true"

from config.orion_x_research_document_quality import (
    filter_literature_contamination,
    is_invalid_cluster_label,
    run_research_document_quality_audit,
    stabilize_cluster_label,
)


class ResearchDocumentQualityTests(unittest.TestCase):
    def test_invalid_cluster_detected(self):
        self.assertTrue(is_invalid_cluster_label("intelligent systems"))

    def test_cluster_stabilized_from_topic(self):
        label = stabilize_cluster_label(
            "edge spectral water pollution detection",
            "smart analytics",
            methodology_hint="cnn fusion",
            operational_hint="calibration robustness",
        )
        self.assertNotIn("smart analytics", label.lower())
        self.assertGreater(len(label), 12)

    def test_contamination_filter_drops_cross_domain(self):
        refs = [
            {
                "title": "Blockchain fraud detection in finance",
                "summary": "distributed ledger smart contracts",
                "credibility_score": 0.5,
            },
            {
                "title": "PM2.5 forecasting with ERA5 meteorology fusion",
                "summary": "air quality prediction benchmark rmse",
                "credibility_score": 0.6,
            },
        ]
        kept, dropped = filter_literature_contamination(
            refs, "PM2.5 air quality forecasting", min_alignment=0.25
        )
        self.assertGreaterEqual(len(kept), 1)
        titles = " ".join(r["title"] for r in kept).lower()
        self.assertIn("pm2.5", titles)

    def test_methodology_boilerplate_audit(self):
        out = run_research_document_quality_audit(
            topic="vision",
            plan="Step 1 finalize dataset. Step 2 train model. Step 3 run validation. Step 4 deploy.",
        )
        self.assertFalse(out["passed"])


if __name__ == "__main__":
    unittest.main()
