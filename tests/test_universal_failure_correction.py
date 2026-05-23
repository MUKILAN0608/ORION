import os
import unittest

os.environ["ORION_UNIVERSAL_FAILURE_CORRECTION"] = "true"

from config.orion_universal_failure_correction import (
    detect_marketing_language,
    detect_ontology_superclass_collapse,
    detect_shallow_gaps,
    run_universal_failure_correction_audit,
)


class UniversalFailureCorrectionTests(unittest.TestCase):
    def test_superclass_collapse_detected(self):
        issues = detect_ontology_superclass_collapse(
            "We propose a generalized AI monitoring system for smart systems.",
            topic="retail shelf vision",
        )
        self.assertTrue(any("ontology_superclass" in i for i in issues))

    def test_shallow_gap_rejected_without_valid_signals(self):
        issues = detect_shallow_gaps("lack of automation and low accuracy in monitoring")
        self.assertTrue(issues)

    def test_robust_gap_passes_shallow_check(self):
        issues = detect_shallow_gaps(
            "Calibration instability under distribution shift limits OOD deployment."
        )
        self.assertEqual(issues, [])

    def test_marketing_language(self):
        issues = detect_marketing_language("A revolutionary cutting-edge AI-powered platform.")
        self.assertTrue(issues)

    def test_audit_passes_clean_plan(self):
        out = run_universal_failure_correction_audit(
            topic="PM2.5 air quality forecasting with ERA5 fusion",
            plan="Horizon-wise RMSE against persistence and CMAQ proxy baselines with rolling-origin validation.",
            gap_text="Weak robustness under meteorological regime shift; calibration drift at long horizons.",
        )
        self.assertTrue(out.get("passed"))


if __name__ == "__main__":
    unittest.main()
