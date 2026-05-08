from __future__ import annotations

from typing import Dict, List


CURRENT_SYSTEM_STATUS = {
    "strengths": [
        "structured research generation",
        "multi-agent orchestration",
        "scientific formatting",
        "benchmark-oriented planning",
        "publication-style output generation",
    ],
    "major_gap": "Limited evidence-grounded autonomous reasoning depth.",
    "missing_capability": "Autonomous scientific self-correction and collaborative reasoning.",
    "priority_order": [
        "Literature intelligence refinement",
        "Autonomous self-correction loops",
        "True multi-agent collaborative reasoning",
        "Failure diagnostics and robustness analysis",
        "Statistical reasoning depth",
        "Runtime and retrieval optimization",
        "Explainability enhancement",
    ],
}


def build_combined_constraints_profile(constraints_text: str, domain_requirements_text: str) -> Dict[str, List[str] | str]:
    constraint_items = [item.strip() for item in (constraints_text or "").split(",") if item.strip()]
    if not constraint_items:
        constraint_items = ["Low compute", "Real-time prediction", "Public datasets only"]

    domain_lines = [line.strip("- ").strip() for line in (domain_requirements_text or "").splitlines() if line.strip()]
    domain_focus = [line for line in domain_lines if line and not line.lower().startswith("domain requirement profile")]
    domain_focus = domain_focus[:8]

    return {
        "constraints": constraint_items,
        "domain_requirements": domain_focus,
        "current_strengths": CURRENT_SYSTEM_STATUS["strengths"],
        "major_gap": CURRENT_SYSTEM_STATUS["major_gap"],
        "missing_capability": CURRENT_SYSTEM_STATUS["missing_capability"],
        "priority_order": CURRENT_SYSTEM_STATUS["priority_order"],
    }
