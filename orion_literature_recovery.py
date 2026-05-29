"""Recover ranked literature when stabilization or ontology mis-routing under-fills the corpus."""

from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional

from integrations.literature.year_policy import filter_refs_by_recency


def _dedupe_key(title: str) -> str:
    t = re.sub(r"\s+", " ", (title or "").strip().lower())
    return re.sub(r"[^a-z0-9]+", "", t)[:120]


def _merge_ref_lists(*lists: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    seen: set[str] = set()
    merged: List[Dict[str, Any]] = []
    for refs in lists:
        for ref in refs or []:
            if not isinstance(ref, dict):
                continue
            key = _dedupe_key(str(ref.get("title") or ""))
            if not key or key in seen:
                continue
            seen.add(key)
            merged.append(dict(ref))
    return merged


def _ontology_lock_for_seed(topic: str, seed_family: str, existing: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    lock = dict(existing or {})
    if seed_family:
        lock["registry_key"] = seed_family
        try:
            from config.orion_x_domain_intelligence import resolve_domain_intelligence

            lock["domain_intelligence"] = resolve_domain_intelligence(topic, seed_family=seed_family)
        except Exception:
            pass
    return lock


def recover_ranked_literature(
    topic: str,
    *,
    refs_raw: Optional[List[Dict[str, Any]]] = None,
    ranked: Optional[List[Dict[str, Any]]] = None,
    ontology_lock: Optional[Dict[str, Any]] = None,
    seed_family: str = "",
    min_n: Optional[int] = None,
) -> List[Dict[str, Any]]:
    """
    Supplement retrieval and re-rank with relaxed gates when the pipeline returns too few papers.
  """
    target = min_n if min_n is not None else int(os.getenv("ORION_LITERATURE_MIN_RANKED", "12"))
    lock = _ontology_lock_for_seed(topic, seed_family, ontology_lock)
    base_raw = _merge_ref_lists(list(refs_raw or []), list(ranked or []))

    supplemental: List[Dict[str, Any]] = []
    try:
        from orion_vnext_system import _semantic_scholar_refs_bundle

        supplemental.extend(list(_semantic_scholar_refs_bundle(topic).get("references") or []))
    except Exception:
        pass

    try:
        from integrations.literature.orchestrator import retrieve_evidence_bundle

        bundle_k = max(48, int(os.getenv("ORION_LITERATURE_RECOVERY_BUNDLE_K", "64")))
        papers, _meta = retrieve_evidence_bundle(topic, bundle_k, ontology_lock=lock)
        from orion_vnext_system import _bundle_papers_to_refs

        supplemental.extend(_bundle_papers_to_refs(list(papers or [])))
    except Exception:
        pass

    merged_raw, _ = filter_refs_by_recency(_merge_ref_lists(base_raw, supplemental))
    if len(merged_raw) < target:
        try:
            from integrations.semantic_scholar_client import get_semantic_scholar_evidence

            fallback = get_semantic_scholar_evidence(topic=topic, limit=40)
            merged_raw, _ = filter_refs_by_recency(
                _merge_ref_lists(merged_raw, list(fallback.get("references") or []))
            )
        except Exception:
            pass

    ranked_out: List[Dict[str, Any]] = []
    try:
        from literature_intelligence_engine import stabilize_literature_corpus

        bundle = stabilize_literature_corpus(
            topic, merged_raw, ontology_lock=lock, strict=False
        )
        ranked_out = list(bundle.get("ranked_refs") or [])
    except Exception:
        ranked_out = list(ranked or [])

    if len(ranked_out) < target:
        from agents.scientific_intelligence import rank_literature_relevance

        ranked_out = rank_literature_relevance(
            topic, merged_raw, strict=False, ontology_lock=lock
        )

    from agents.scientific_intelligence import ensure_minimum_ranked_refs

    ranked_out = ensure_minimum_ranked_refs(topic, merged_raw, ranked_out, min_n=target)
    ranked_out, _ = filter_refs_by_recency(ranked_out)
    return ranked_out[: max(target, 20)]


def apply_literature_recovery_to_result(
    result: Dict[str, Any],
    *,
    seed_family: str = "",
    min_n: Optional[int] = None,
) -> Dict[str, Any]:
    """Patch a vNext result dict when ranked_references is thin."""
    topic = str(result.get("topic") or "")
    target = min_n if min_n is not None else int(os.getenv("ORION_LITERATURE_MIN_RANKED", "12"))
    current = list(result.get("ranked_references") or [])
    if len(current) >= target:
        return result

    refs_raw = _merge_ref_lists(
        list(result.get("literature_references") or []),
        list(result.get("ranked_references") or []),
    )
    recovered = recover_ranked_literature(
        topic,
        refs_raw=refs_raw,
        ranked=current,
        ontology_lock=result.get("ontology_lock"),
        seed_family=seed_family,
        min_n=target,
    )
    if len(recovered) > len(current):
        out = dict(result)
        out["ranked_references"] = recovered
        out["literature_references"] = _merge_ref_lists(
            list(out.get("literature_references") or []), recovered
        )
        warnings = list(out.get("research_pipeline_warnings") or [])
        warnings.append(
            f"literature_recovery: boosted ranked refs from {len(current)} to {len(recovered)}"
        )
        out["research_pipeline_warnings"] = warnings
        return out
    return result
