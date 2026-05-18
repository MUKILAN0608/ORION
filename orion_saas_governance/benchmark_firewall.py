"""Benchmark lineage firewall — block cross-domain metric contamination."""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from orion_saas_governance.config import SaaSGovernanceConfig

_RETRIEVAL = re.compile(
    r"\b(?:bm25|dpr|dense passage|colbert|mrr@|ndcg@|recall@k|ms marco|beir|reranker)\b",
    re.I,
)
_FORECAST = re.compile(r"\b(?:mape|rmse|mae|smape|diebold.?mariano|horizon)\b", re.I)
_RL = re.compile(r"\b(?:ppo|sac|td3|dqn|maddpg|marl)\b", re.I)


def benchmark_lineage_firewall(
    text: str,
    ontology_lock: Dict[str, Any],
    *,
    ranked_refs: Optional[List[Dict[str, Any]]] = None,
    cfg: Optional[SaaSGovernanceConfig] = None,
) -> Dict[str, Any]:
    """Unified benchmark validation + text sanitization."""
    cfg = cfg or SaaSGovernanceConfig.from_env()
    violations: List[str] = []
    contamination = 0.0

    mission = ontology_lock.get("mission_ontology") or {}
    reg_key = str(ontology_lock.get("registry_key", "")).lower()

    if not mission.get("retrieval_mission") and _RETRIEVAL.search(text or ""):
        violations.append("retrieval_metrics_in_non_retrieval_mission")
        contamination = max(contamination, 0.85)

    if not mission.get("forecasting") and _FORECAST.search(text or ""):
        violations.append("forecast_metrics_outside_forecasting")
        contamination = max(contamination, 0.7)

    if not mission.get("reinforcement_learning") and _RL.search(text or ""):
        violations.append("rl_formalism_outside_rl_mission")
        contamination = max(contamination, 0.65)

    lineage: Dict[str, Any] = {}
    try:
        from benchmark_lineage import benchmark_lineage_validation_engine

        lineage = benchmark_lineage_validation_engine(ontology_lock, ranked_refs or [])
        conf = float(lineage.get("benchmark_lineage_confidence", 0))
        if conf < 0.85:
            violations.append(f"low_lineage_confidence:{conf}")
    except ImportError:
        lineage = {"benchmark_lineage_confidence": 0.5}

    sanitized = text or ""
    try:
        from zero_flaw_governance import modality_native_benchmark_synthesizer

        out = modality_native_benchmark_synthesizer(sanitized, ontology_lock)
        if isinstance(out, dict):
            sanitized = out.get("sanitized_text", sanitized)
        elif isinstance(out, str):
            sanitized = out
    except ImportError:
        pass

    passed = contamination <= cfg.benchmark_contamination_max and not violations
    return {
        "passed": passed,
        "benchmark_contamination_probability": round(contamination, 4),
        "benchmark_lineage_confidence": lineage.get("benchmark_lineage_confidence", 0),
        "violations": violations,
        "sanitized_text": sanitized,
        "lineage": lineage,
        "engine": "benchmark_lineage_firewall",
    }
