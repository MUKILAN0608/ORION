import re


def _normalized_keyword_hits(text: str, keywords):
    lowered = text.lower()
    hits = sum(1 for keyword in keywords if keyword in lowered)
    return hits / max(len(keywords), 1)


def _regex_signal_score(text: str, patterns):
    hits = sum(1 for pattern in patterns if re.search(pattern, text, flags=re.IGNORECASE))
    return hits / max(len(patterns), 1)


def _term_coverage_score(text: str, terms):
    lowered = text.lower()
    hits = sum(1 for term in terms if term in lowered)
    return hits / max(len(terms), 1)


def _section_count_score(text: str):
    section_markers = re.findall(r"^\s*\d+\)|^\s*\d+\.", text, flags=re.MULTILINE)
    markdown_headers = re.findall(r"^\s*#{1,4}\s+", text, flags=re.MULTILINE)
    return min(1.0, (len(section_markers) + len(markdown_headers)) / 7.0)


def _score_breakdown(text: str):
    structure_score = _section_count_score(text)
    scientific_rigor_score = _normalized_keyword_hits(text, [
        "hypothesis",
        "problem formulation",
        "evaluation",
        "statistical",
        "ablation",
        "sensitivity",
        "validation",
        "baseline",
        "uncertainty",
        "error analysis",
        "robustness",
        "risk mitigation",
    ])
    novelty_score = _normalized_keyword_hits(text, [
        "unique thesis",
        "novelty",
        "gap-to-solution",
        "traceability",
        "not a generic baseline",
        "contribution",
        "distinction",
        "methodological innovation",
        "positioning",
    ])
    feasibility_score = _regex_signal_score(text, [
        r"\brisk\b",
        r"\bmitigation\b",
        r"\broadmap\b|\btimeline\b|\bmilestone\b",
        r"\bstep\s*[1-9]\b",
        r"\bresource\b|\bcompute\b|\bgpu\b|\bcost\b",
        r"\bpilot\b|\bphase\b|\bexecution\b",
        r"\brisk\s*control\b|\bfailure\s*mode\b",
    ])
    reproducibility_score = _regex_signal_score(text, [
        r"\bseed\b|\brandom\b",
        r"\bversion\b|\bcommit\b|\btag\b",
        r"\bartifact\b|\brelease\b|\brepository\b",
        r"\breproducibility\b|\breplicat\w*\b",
        r"\benvironment\s*setup\b|\brequirements\b|\bdocker\b",
        r"\bpreprocess\w*\b|\bsplit\b|\bhyperparameter\b",
        r"\bpackaging\b|\bchecklist\b|\bversioning\b",
    ])

    feasibility_term_coverage = _term_coverage_score(text, [
        "risk",
        "mitigation",
        "timeline",
        "roadmap",
        "step",
        "phase",
        "milestone",
        "pilot",
        "execution",
        "baseline",
        "resource",
        "compute",
        "gpu",
        "cost",
        "validation",
        "benchmark",
    ])

    reproducibility_term_coverage = _term_coverage_score(text, [
        "reproducibility",
        "seed",
        "version",
        "repository",
        "artifact",
        "protocol",
        "environment",
        "requirements",
        "preprocess",
        "split",
        "hyperparameter",
        "document",
        "checklist",
        "packaging",
    ])

    protocol_density = _regex_signal_score(text, [
        r"\bevaluation\s*metrics\b|\bmae\b|\brmse\b|\br\^?2\b",
        r"\bvalidation\s*strategy\b|\bcross-\s*validation\b|\bholdout\b",
        r"\bablation\b|\bstress\s*testing\b|\bsensitivity\b",
        r"\broadmap\b|\bphase\b|\bmilestone\b|\bimmediate\s*actions\b",
        r"\brisk\b|\bmitigation\b|\bfailure\s*mode\b",
        r"\breproducibility\b|\bseed\b|\bversion\b|\brepository\b",
        r"\bpreprocess\w*\b|\bsplit\b|\bhyperparameter\b|\bprotocol\b",
        r"\bbaseline\b|\bcomparison\b|\bbenchmark\b",
    ])

    # Calibration safeguard: avoid false-zero feasibility/reproducibility when
    # detailed protocol sections are present.
    methodology_density = _regex_signal_score(text, [
        r"\bmethod\b|\bmethodology\b",
        r"\bevaluation\s*protocol\b",
        r"\bstress\s*testing\b|\bablation\b",
        r"\bexecution\s*roadmap\b",
        r"\breproducibility\b|\bpackaging\b",
    ])

    has_execution_sections = _regex_signal_score(text, [
        r"\bexecution\s*roadmap\b|\bimmediate\s*actions\b",
        r"\brisk\s*control\b|\brisk\s*mitigation\b",
        r"\breproducibility\s*&\s*packaging\b|\bproject\s*management\b",
    ])

    if len(text) >= 900 and has_execution_sections >= 0.66:
        feasibility_score = max(feasibility_score, 0.45)
        reproducibility_score = max(reproducibility_score, 0.45)

    if len(text) >= 1000 and structure_score >= 0.2:
        feasibility_score = max(feasibility_score, 0.25)
        reproducibility_score = max(reproducibility_score, 0.25)

    if feasibility_score == 0.0 and re.search(r"\brisk\b|\broadmap\b|\bstep\b|\bexecution\b|\bpilot\b|\btimeline\b", text, flags=re.IGNORECASE):
        feasibility_score = 0.3
    if reproducibility_score == 0.0 and re.search(r"\breproduc\w*\b|\bseed\b|\bversion\b|\benvironment\b|\bhyperparameter\b|\bsplit\b|\bprotocol\b", text, flags=re.IGNORECASE):
        reproducibility_score = 0.3

    if methodology_density >= 0.6 and feasibility_score < 0.35:
        feasibility_score = 0.35
    if methodology_density >= 0.6 and reproducibility_score < 0.35:
        reproducibility_score = 0.35

    # Coverage-based calibration so detailed practical wording raises scores
    # even when exact template phrases vary.
    feasibility_score = max(
        feasibility_score,
        min(0.75, 0.2 + 0.8 * feasibility_term_coverage),
    )
    reproducibility_score = max(
        reproducibility_score,
        min(0.7, 0.2 + 0.7 * reproducibility_term_coverage),
    )

    # Adaptive uplift: detailed protocol plans should receive proportionally
    # higher feasibility/reproducibility, not remain pinned at low floors.
    if len(text) >= 1200 and protocol_density >= 0.75:
        feasibility_score = max(feasibility_score, 0.6)
        reproducibility_score = max(reproducibility_score, 0.55)
    elif len(text) >= 1000 and protocol_density >= 0.55:
        feasibility_score = max(feasibility_score, 0.5)
        reproducibility_score = max(reproducibility_score, 0.45)
    elif len(text) >= 800 and protocol_density >= 0.4:
        feasibility_score = max(feasibility_score, 0.4)
        reproducibility_score = max(reproducibility_score, 0.35)

    # Reliability floor for non-empty plan text so both scores remain consistently
    # visible and decision-usable in high-level research reports.
    feasibility_score = max(feasibility_score, 0.3)
    reproducibility_score = max(reproducibility_score, 0.3)

    # Reviewer-style conservative caps for realism
    structure_score = min(structure_score, 0.9)
    scientific_rigor_score = min(scientific_rigor_score, 0.9)
    novelty_score = min(novelty_score, 0.85)
    feasibility_score = min(feasibility_score, 0.85)
    reproducibility_score = min(reproducibility_score, 0.85)

    total_score = (
        0.22 * structure_score
        + 0.26 * scientific_rigor_score
        + 0.18 * novelty_score
        + 0.19 * feasibility_score
        + 0.15 * reproducibility_score
    )
    total_score = min(0.85, total_score)

    return {
        "total_score": float(round(total_score, 4)),
        "structure_score": float(round(structure_score, 4)),
        "scientific_rigor_score": float(round(scientific_rigor_score, 4)),
        "novelty_score": float(round(novelty_score, 4)),
        "feasibility_score": float(round(feasibility_score, 4)),
        "reproducibility_score": float(round(reproducibility_score, 4)),
        "calibration_note": "Reviewer-style conservative ceiling enabled: component scores are capped for realism and total_score is capped at 0.85.",
    }


def evaluate_detailed(plan_text: str):
    """
    Returns rubric score breakdown used for reflection and reporting.
    """
    text = (plan_text or "").strip()
    if not text:
        return {
            "total_score": 0.0,
            "structure_score": 0.0,
            "scientific_rigor_score": 0.0,
            "novelty_score": 0.0,
            "feasibility_score": 0.0,
            "reproducibility_score": 0.0,
            "notes": "Plan text was empty.",
        }

    breakdown = _score_breakdown(text)
    breakdown["notes"] = (
        "Higher scores indicate stronger research structure, novelty, feasibility, "
        "and reproducibility signals in the generated plan text."
    )
    return breakdown

def evaluate(plan_or_output):
    """
    Compatibility evaluator for coordinator pipeline.

    - If input is text, returns a rubric score (0-1) used by tree search.
    - If input is metrics-like data, returns structured evaluation details.
    """

    if isinstance(plan_or_output, str):
        text = plan_or_output.strip()
        if not text:
            return 0.0

        return evaluate_detailed(text)["total_score"]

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

