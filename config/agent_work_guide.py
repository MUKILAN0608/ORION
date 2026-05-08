from __future__ import annotations

from typing import Dict, List


AGENT_WORK_GUIDE: Dict[str, Dict[str, List[str]]] = {
    "core_control": {
        "what_to_work_on": [
            "Mission framing, decomposition, routing, and governance checkpoints.",
            "Cross-stage consistency between domain scope and execution flow.",
        ],
        "how_to_work": [
            "Start with explicit topic boundary and non-goals.",
            "Pass structured context package to all downstream agents.",
            "Log stage outputs and gate transitions on quality checks.",
        ],
    },
    "core_reasoning": {
        "what_to_work_on": [
            "Evidence collection, gap/novelty extraction, hypothesis and plan generation.",
            "Methodological evaluation and reflection.",
        ],
        "how_to_work": [
            "Ground all claims in retrieved evidence.",
            "Keep novelty claims proportional to evidence strength.",
            "Ensure every plan has validation protocol, risks, and reproducibility fields.",
        ],
    },
    "advanced_semantic": {
        "what_to_work_on": [
            "Semantic relation mining, graph reasoning, concept fusion, hallucination prevention.",
            "Integrity and consistency assurance for generated research logic.",
        ],
        "how_to_work": [
            "Use concept-level alignment before introducing cross-domain fusion.",
            "Flag unsupported claims and force conservative rewrites.",
            "Promote only high-confidence cross-links into final plan context.",
        ],
    },
    "infra_memory": {
        "what_to_work_on": [
            "Retrieval quality, ranking, context filtering, caching, and memory reuse.",
            "Dataset discoverability and embedding governance.",
        ],
        "how_to_work": [
            "Retrieve broad first, then rank/filter by relevance and integrity.",
            "Persist only high-signal artifacts for future cycles.",
            "Minimize unnecessary model calls through caching and compact context.",
        ],
    },
    "domain_expert": {
        "what_to_work_on": [
            "Domain-specific assumptions, methods, datasets, and evaluation constraints.",
            "Failure modes and domain transfer risks.",
        ],
        "how_to_work": [
            "Validate domain fit before recommending methods.",
            "Suggest at least one strong baseline and one stress test.",
            "Keep recommendations operationally feasible and publication-aware.",
        ],
    },
    "publication": {
        "what_to_work_on": [
            "Publication readiness, venue fit, impact estimation.",
            "Evidence sufficiency for conference/journal submission.",
        ],
        "how_to_work": [
            "Map claims to proof obligations and missing validations.",
            "Provide venue suggestions with scope alignment rationale.",
            "Prioritize clarity, reproducibility, and risk transparency.",
        ],
    },
}


def build_agent_work_guide_text() -> str:
    lines: List[str] = ["ORION Agent Work Guide", ""]
    for category, details in AGENT_WORK_GUIDE.items():
        lines.append(f"[{category}]")
        lines.append("What to work on:")
        lines.extend([f"- {item}" for item in details["what_to_work_on"]])
        lines.append("How to work:")
        lines.extend([f"- {item}" for item in details["how_to_work"]])
        lines.append("")
    return "\n".join(lines).strip()
