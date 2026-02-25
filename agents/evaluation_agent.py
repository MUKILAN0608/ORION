from difflib import SequenceMatcher


def evaluate(plan_or_output):
    """
    Compatibility evaluator for coordinator pipeline.

    - If input is text, returns a heuristic score (0-1) used by tree search.
    - If input is metrics-like data, returns structured evaluation details.
    """

    if isinstance(plan_or_output, str):
        text = plan_or_output.strip()
        if not text:
            return 0.0

        lines = [line for line in text.splitlines() if line.strip()]
        section_hits = sum(
            1 for key in [
                "hypothesis",
                "dataset",
                "evaluation",
                "ablation",
                "risk",
                "reproducibility",
            ] if key in text.lower()
        )

        score = min(1.0, (len(lines) / 40.0) * 0.5 + (section_hits / 6.0) * 0.5)
        return float(round(score, 4))

    if isinstance(plan_or_output, dict):
        return {
            "status": "evaluated",
            "quality_score": 0.5,
            "details": plan_or_output,
        }

    return {
        "status": "evaluated",
        "quality_score": 0.4,
        "details": str(plan_or_output),
    }


# =====================================================
# EXAMPLES
# =====================================================
if __name__ == "__main__":

    engine = EvaluationEngine()

    # -------- Regression (Neural Network output)
    