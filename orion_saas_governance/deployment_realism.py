"""Deployment-realistic scientific synthesis requirements."""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from orion_saas_governance.config import SaaSGovernanceConfig

_DEPLOYMENT_MARKERS = re.compile(
    r"\b(latency|throughput|memory footprint|edge deploy|inference cost|"
    r"flops|gpu hours|batch size|real-time|robustness|failure mode|"
    r"reproducibility|ablation|scalability)\b",
    re.I,
)
_HYPE_MARKERS = re.compile(
    r"\b(revolutionary|game.?changing|unprecedented|state.?of.?the.?art without evidence)\b",
    re.I,
)


def deployment_realism_envelope(
    text: str,
    ontology_lock: Dict[str, Any],
    *,
    stage: str = "plan",
    cfg: Optional[SaaSGovernanceConfig] = None,
) -> Dict[str, Any]:
    """Score deployment/latency/compute realism; flag vague hype."""
    cfg = cfg or SaaSGovernanceConfig.from_env()
    blob = text or ""
    markers = len(_DEPLOYMENT_MARKERS.findall(blob))
    hype = len(_HYPE_MARKERS.findall(blob))
    score = min(1.0, 0.15 * markers)
    if hype:
        score = max(0.0, score - 0.1 * hype)

    mission = ontology_lock.get("mission_ontology") or {}
    if mission.get("edge_deployment") or mission.get("real_time"):
        if markers < 2 and cfg.require_deployment_realism:
            score = min(score, 0.35)

    passed = score >= 0.25 or not cfg.require_deployment_realism
    appendix = ""
    if cfg.require_deployment_realism and markers < 3 and stage in ("plan", "report"):
        appendix = (
            "\n[Deployment realism mandate] Include latency, compute/memory, throughput, "
            "robustness diagnostics, failure modes, and reproducibility constraints."
        )

    return {
        "deployment_realism_score": round(score, 4),
        "deployment_markers_found": markers,
        "hype_flags": hype,
        "passed": passed,
        "synthesis_appendix": appendix,
        "engine": "deployment_realism_envelope",
    }
