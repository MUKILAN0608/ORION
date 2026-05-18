"""Ontology-native literature engine — lineage over embedding overlap."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from orion_saas_governance.config import SaaSGovernanceConfig


def ontology_native_literature_engine(
    topic: str,
    refs: List[Dict[str, Any]],
    ontology_lock: Dict[str, Any],
    *,
    cfg: Optional[SaaSGovernanceConfig] = None,
) -> Dict[str, Any]:
    """
    Re-score and filter literature by ontology/benchmark/methodology lineage.
    Wraps stabilize_literature_corpus when available.
    """
    cfg = cfg or SaaSGovernanceConfig.from_env()
    try:
        from literature_intelligence_engine import stabilize_literature_corpus

        bundle = stabilize_literature_corpus(
            topic, refs, ontology_lock=ontology_lock, strict=True
        )
        ranked = bundle.get("ranked_refs") or []
    except ImportError:
        ranked = list(refs or [])[:30]
        bundle = {"ranked_refs": ranked}

    purity_scores = []
    for ref in ranked[:40]:
        try:
            from literature_intelligence_engine import score_paper_multidimensional

            s = score_paper_multidimensional(ref, topic, ontology_lock=ontology_lock)
            purity_scores.append(float(s.get("ontology_alignment_score", s.get("relevance_score", 0.5))))
        except ImportError:
            purity_scores.append(0.5)

    mean_purity = sum(purity_scores) / max(len(purity_scores), 1) if purity_scores else 0.0
    cred = sum(float(r.get("credibility_score", 0.5) or 0.5) for r in ranked[:20]) / max(
        min(20, len(ranked)), 1
    )

    return {
        "ranked_refs": ranked,
        "literature_purity_score": round(mean_purity, 4),
        "mean_credibility": round(cred, 4),
        "paper_count": len(ranked),
        "passed": mean_purity >= cfg.literature_purity_target * 0.8,
        "bundle": bundle,
        "engine": "ontology_native_literature_engine",
    }
