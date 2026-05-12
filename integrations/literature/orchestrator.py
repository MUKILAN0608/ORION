from __future__ import annotations

import hashlib
import logging
import os
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any, Dict, List, Tuple

from integrations.literature.metrics import LiteratureMetrics, set_last_literature_metrics
from integrations.literature.paper_store import load_recent_for_topic, upsert_papers
from integrations.literature.providers_arxiv import fetch_arxiv_entries
from integrations.literature.providers_openalex import fetch_openalex_entries
from integrations.literature.providers_semantic_scholar import fetch_semantic_scholar_entries
from integrations.literature.providers_tier3 import fetch_tier3_all

logger = logging.getLogger("orion.literature.orchestrator")


def _title_dedupe_key(title: str) -> str:
    t = re.sub(r"\s+", " ", (title or "").strip().lower())
    return re.sub(r"[^a-z0-9]+", "", t)[:120]


def _merge_dedupe(lists: List[List[dict]]) -> List[dict]:
    seen: set[str] = set()
    merged: List[dict] = []
    for lst in lists:
        for entry in lst:
            key = _title_dedupe_key(str(entry.get("title") or ""))
            if not key:
                continue
            if key in seen:
                continue
            seen.add(key)
            merged.append(entry)
    return merged


def retrieve_evidence_bundle(topic: str, max_results: int = 8) -> Tuple[List[dict], Dict[str, Any]]:
    """
    Tiered retrieval: local SQLite cache -> OpenAlex -> arXiv + Semantic Scholar (parallel, S2 optional) -> tier3 -> persist.
    One provider failing never aborts the bundle.
    """
    metrics = LiteratureMetrics()
    topic = (topic or "").strip()
    th = hashlib.sha256(topic.encode("utf-8", errors="replace")).hexdigest()[:24]

    tier1: List[dict] = []
    if os.getenv("ORION_LITERATURE_TIER1", "true").strip().lower() in {"1", "true", "yes", "on"}:
        tier1 = load_recent_for_topic(th, limit=max(5, max_results * 3))

    oa: List[dict] = []
    try:
        oa = fetch_openalex_entries(topic, max(5, min(max_results + 8, 25)), metrics)
    except Exception as exc:
        logger.warning("openalex: %s", exc)
        metrics.provider_failures["openalex"] = metrics.provider_failures.get("openalex", 0) + 1

    ax_n = max(2, min(max_results + 2, 20))
    ss_n = max(3, min(max_results + 5, 20))

    ss: List[dict] = []
    ax: List[dict] = []

    def _job_ss() -> List[dict]:
        try:
            return fetch_semantic_scholar_entries(topic, ss_n, metrics)
        except Exception as exc:
            logger.warning("semantic_scholar worker: %s", exc)
            metrics.provider_failures["semantic_scholar"] = metrics.provider_failures.get("semantic_scholar", 0) + 1
            return []

    def _job_ax() -> List[dict]:
        try:
            return fetch_arxiv_entries(topic, ax_n, metrics)
        except Exception as exc:
            logger.warning("arxiv worker: %s", exc)
            metrics.provider_failures["arxiv"] = metrics.provider_failures.get("arxiv", 0) + 1
            return []

    max_workers = int(os.getenv("ORION_LITERATURE_MAX_PARALLEL", "2"))
    max_workers = max(1, min(max_workers, 2))
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        f_ss = pool.submit(_job_ss)
        f_ax = pool.submit(_job_ax)
        for fut in as_completed([f_ss, f_ax]):
            try:
                fut.result()
            except Exception as exc:
                logger.warning("literature parallel join: %s", exc)
        ss = f_ss.result()
        ax = f_ax.result()

    merged = _merge_dedupe([tier1, oa, ax, ss])

    min_fill = max(4, min(12, max_results + 2))
    if len(merged) < min_fill and os.getenv("ORION_LITERATURE_TIER3", "true").strip().lower() in {"1", "true", "yes", "on"}:
        t3 = fetch_tier3_all(topic, limit_each=6, metrics=metrics)
        if t3:
            metrics.tier3_used = True
            merged = _merge_dedupe([merged, t3])

    upsert_papers(th, merged)
    metrics.papers_returned = len(merged)
    set_last_literature_metrics(metrics)
    logger.info(
        "literature_bundle topic_hash=%s papers=%s cache_hits=%s tier3=%s",
        th,
        len(merged),
        metrics.cache_hits,
        metrics.tier3_used,
    )
    return merged, metrics.to_dict()
