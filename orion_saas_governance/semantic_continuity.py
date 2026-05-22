"""Global semantic continuity engine — stabilize trajectories across pipeline."""

from __future__ import annotations

from typing import Any, Dict, Optional

from orion_saas_governance.config import SaaSGovernanceConfig


def _topic_from_lock(ontology_lock: Optional[Dict[str, Any]]) -> str:
    ol = ontology_lock or {}
    return str(ol.get("topic_excerpt") or ol.get("topic") or "").strip()


def global_semantic_continuity_engine(
    semantic_collapse: Dict[str, Any],
    *,
    ontology_lock: Optional[Dict[str, Any]] = None,
    memory_context: str = "",
    cfg: Optional[SaaSGovernanceConfig] = None,
) -> Dict[str, Any]:
    cfg = cfg or SaaSGovernanceConfig.from_env()
    ol = ontology_lock or {}
    topic = _topic_from_lock(ol)
    out: Dict[str, Any] = dict(semantic_collapse)

    try:
        from zero_flaw_governance import (
            global_semantic_continuity_engine as _gsc_zf,
            zero_flaw_enabled,
        )

        if zero_flaw_enabled():
            out = _gsc_zf(
                topic,
                ol,
                semantic_collapse,
                context_excerpt=memory_context[:4000] if memory_context else "",
            )
        else:
            raise ImportError("zero_flaw_disabled")
    except ImportError:
        try:
            from strong_scoring_governance import (
                deep_semantic_coherence_engine,
                strong_scoring_enabled,
            )

            if strong_scoring_enabled():
                out = deep_semantic_coherence_engine(
                    topic,
                    ol,
                    semantic_collapse,
                    context_excerpt=memory_context[:4000] if memory_context else "",
                )
            else:
                out = dict(semantic_collapse)
        except ImportError:
            out = dict(semantic_collapse)

    if memory_context:
        try:
            from precision_stabilization import semantic_coherence_enforcer

            drift = semantic_coherence_enforcer(
                topic,
                ol,
                semantic_collapse,
                context_excerpt=memory_context[:4000],
            )
            out["memory_drift_signals"] = drift.get("drift_signals", drift.get("signals", []))
            if drift.get("retrieval_leak_detected") or drift.get("ontology_switch_detected"):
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
