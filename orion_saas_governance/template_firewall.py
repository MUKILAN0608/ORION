"""Template memory firewall — block forecast/RL/retrieval template leakage."""

from __future__ import annotations

import re
from typing import Any, Dict, Optional

from orion_saas_governance.config import SaaSGovernanceConfig

_TEMPLATE_MARKERS = re.compile(
    r"(?:mandatory baselines|evaluation scaffolding|orchestration layer|"
    r"recursive reflection loop|generalized benchmark structure|"
    r"step\s*1:\s*literature|template synthesis scaffold)",
    re.I,
)


def template_memory_firewall(
    text: str,
    ontology_lock: Dict[str, Any],
    *,
    stage: str = "plan",
    cfg: Optional[SaaSGovernanceConfig] = None,
) -> Dict[str, Any]:
    cfg = cfg or SaaSGovernanceConfig.from_env()
    prob = 0.0
    if _TEMPLATE_MARKERS.search(text or ""):
        prob = max(prob, 0.4)

    try:
        from precision_stabilization import detect_template_driven_synthesis

        det = detect_template_driven_synthesis(text)
        if isinstance(det, dict):
            prob = max(prob, float(det.get("template_probability", 0)))
        elif isinstance(det, list) and det:
            prob = max(prob, 0.5)
    except ImportError:
        pass

    try:
        from zero_flaw_governance import fully_dynamic_ontology_native_generation, zero_flaw_enabled

        if zero_flaw_enabled():
            dyn = fully_dynamic_ontology_native_generation(text)
            prob = max(prob, float(dyn.get("template_detection_probability", 0)))
    except ImportError:
        pass

    mission = ontology_lock.get("mission_ontology") or {}
    if not mission.get("forecasting") and re.search(r"\b(horizon|seasonal naive|arima)\b", text or "", re.I):
        prob = max(prob, 0.35)
    if not mission.get("reinforcement_learning") and re.search(r"\b(reward function|policy gradient)\b", text or "", re.I):
        prob = max(prob, 0.35)

    passed = prob <= cfg.template_contamination_max
    sanitized = text or ""
    if not passed and mission.get("reinforcement_learning") is False:
        sanitized = re.sub(
            r"\b(?:PPO|policy gradient|replay buffer)\b[^.\n]*\.?",
            "",
            sanitized,
            flags=re.I,
        ).strip()
    return {
        "passed": passed,
        "template_contamination_probability": round(prob, 4),
        "stage": stage,
        "ontology_valid_templates_only": passed,
        "sanitized_text": sanitized,
        "engine": "template_memory_firewall",
    }
