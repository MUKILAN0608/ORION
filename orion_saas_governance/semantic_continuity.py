"""Global semantic continuity engine — stabilize trajectories across pipeline."""

from __future__ import annotations

from typing import Any, Dict, Optional

from orion_saas_governance.config import SaaSGovernanceConfig


def global_semantic_continuity_engine(
    semantic_collapse: Dict[str, Any],
    *,
    ontology_lock: Optional[Dict[str, Any]] = None,
    memory_context: str = "",
    cfg: Optional[SaaSGovernanceConfig] = None,
) -> Dict[str, Any]:
    cfg = cfg or SaaSGovernanceConfig.from_env()
    try:
        from zero_flaw_governance import global_semantic_continuity_engine as _gsc

        out = _gsc(semantic_collapse, ontology_lock=ontology_lock)
    except ImportError:
        try:
            from strong_scoring_governance import deep_semantic_coherence_engine

            out = deep_semantic_coherence_engine(semantic_collapse, ontology_lock=ontology_lock)
        except ImportError:
            out = dict(semantic_collapse)

    if memory_context:
        try:
            from precision_stabilization import semantic_coherence_enforcer

            drift = semantic_coherence_enforcer(memory_context, ontology_lock or {})
            out["memory_drift_signals"] = drift.get("signals", [])
            if drift.get("retrieval_leak_detected"):
                out["retrieval_contamination_risk"] = True
        except ImportError:
            pass

    align = float(out.get("semantic_alignment_score", out.get("semantic_alignment", 0.5)) or 0.5)
    coh = float(out.get("context_coherence_score", out.get("coherence", 0.5)) or 0.5)
    unc = float(out.get("uncertainty", 0.3) or 0.3)

    out["continuity_passed"] = (
        align >= cfg.semantic_alignment_target * 0.85
        and coh >= cfg.coherence_target * 0.85
        and unc <= cfg.uncertainty_max * 1.5
    )
    out["engine"] = "global_semantic_continuity_engine_saas"
    return out
