"""SaaS novelty governance — saturation-aware, deployment-realistic novelty."""

from __future__ import annotations

import re
from typing import Any, Dict, Optional

_ACRONYM_STACK = re.compile(
    r"\b(?:MARL|CV|PPO|GAN|Transformer)\s*\+\s*(?:MARL|CV|PPO|GAN|Transformer)",
    re.I,
)


def saas_novelty_governance(
    novelty_text: str,
    ontology_lock: Dict[str, Any],
    *,
    hgfc_result: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Extend HGFC verdict with SaaS deployment/ontology novelty rules."""
    violations = []
    blob = novelty_text or ""

    if _ACRONYM_STACK.search(blob):
        violations.append("superficial_multimodal_acronym_stacking")

    if re.search(r"\bnovel architecture\b", blob, re.I) and not re.search(
        r"\b(latency|robustness|deployment|ablation|compute)\b", blob, re.I
    ):
        violations.append("architecture_stacking_without_operational_claim")

    try:
        from orion_saas_governance.deployment_realism import deployment_realism_envelope

        dep = deployment_realism_envelope(blob, ontology_lock, stage="novelty")
        if not dep.get("passed"):
            violations.append("low_deployment_realism_in_novelty")
    except ImportError:
        dep = {}

    hgfc = hgfc_result or {}
    verdict = hgfc.get("verdict") or {}
    collision = float(verdict.get("collision_probability", 0))
    originality = float(verdict.get("originality_score", 0))

    accepted = bool(verdict.get("accepted", True)) and not violations
    if collision > 0.72:
        accepted = False
        violations.append(f"novelty_collision:{collision}")

    return {
        "accepted": accepted,
        "violations": violations,
        "hgfc_verdict": verdict,
        "deployment_realism": dep,
        "operational_novelty_valid": accepted and originality >= 0.38,
        "engine": "saas_novelty_governance",
    }
