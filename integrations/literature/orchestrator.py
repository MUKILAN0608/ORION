from __future__ import annotations

import hashlib
import logging
import math
import os
import random
import re
import secrets
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any, Dict, List, Tuple

from integrations.literature.metrics import LiteratureMetrics, set_last_literature_metrics
from integrations.literature.paper_store import load_recent_for_topic, upsert_papers
from integrations.literature.providers_arxiv import fetch_arxiv_entries
from integrations.literature.providers_openalex import fetch_openalex_entries
from integrations.literature.providers_semantic_scholar import fetch_semantic_scholar_entries
from integrations.literature.providers_tier3 import fetch_tier3_all
from integrations.literature.year_policy import (
    entry_publication_year,
    filter_entries_by_recency,
    min_publication_year,
)

logger = logging.getLogger("orion.literature.orchestrator")


def _title_dedupe_key(title: str) -> str:
    t = re.sub(r"\s+", " ", (title or "").strip().lower())
    return re.sub(r"[^a-z0-9]+", "", t)[:120]


def _topic_tokens(topic: str) -> set[str]:
    return set(re.findall(r"[a-zA-Z]{3,}", (topic or "").lower()))


def _venue_tier_score(source: str, venue: str) -> float:
    blob = f"{source} {venue}".lower()
    tier1_markers = (
        "nature", "science", "cell", "lancet", "nejm", "jama", "pnas", "ieee", "acm",
        "cvpr", "iccv", "eccv", "neurips", "icml", "iclr", "acl", "emnlp", "aaai", "ijcai",
        "sigkdd", "www", "sigir", "osdi", "sosp", "nsdi", "usenix", "sigmod", "vldb",
    )
    if any(m in blob for m in tier1_markers):
        return 0.12
    if "arxiv" in blob:
        return 0.02
    return 0.05


def _composite_evidence_score(topic: str, entry: dict) -> float:
    tks = _topic_tokens(topic)
    title = str(entry.get("title") or "")
    summary = str(entry.get("summary") or "")
    text = f"{title} {summary}".lower()
    overlap = len(tks.intersection(set(re.findall(r"[a-zA-Z]{3,}", text))))
    try:
        cites = float(str(entry.get("citations") or "0"))
    except Exception:
        cites = 0.0
    cite_score = min(1.0, math.log10(max(1.0, cites + 1.0)) / 3.0)
    y = entry_publication_year(entry) or 0
    recency = 0.0
    if y > 0:
        span = max(1, min(12, int(os.getenv("ORION_LITERATURE_YEAR_WINDOW", "5")) + 2))
        recency = max(0.0, min(1.0, (y - (min_publication_year() - 1)) / float(span)))
    venue = str(entry.get("venue") or entry.get("journal") or "")
    src = str(entry.get("source") or "")
    return 0.45 * min(1.0, overlap / 6.0) + 0.28 * cite_score + 0.15 * recency + _venue_tier_score(src, venue)


def _rank_and_jitter(topic: str, entries: List[dict]) -> List[dict]:
    scored: List[Tuple[float, float, dict]] = []
    stochastic = os.getenv("ORION_STOCHASTIC_RETRIEVAL", "false").strip().lower() in {"1", "true", "yes", "on"}
    for e in entries:
        base = _composite_evidence_score(topic, e)
        jitter = (secrets.randbelow(1000) / 1_000_000.0) if stochastic else 0.0
        noise = random.uniform(0.0, 0.0008) if stochastic else 0.0
        scored.append((base + jitter + noise, secrets.randbelow(1 << 20) / 1_000_000.0, e))
    scored.sort(key=lambda item: (item[0], item[1]), reverse=True)
    return [item[2] for item in scored]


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
    Tiered retrieval: local SQLite cache + OpenAlex + arXiv + Semantic Scholar (parallel) + optional tier3,
    then strict 5-year client filter with bounded fallbacks. One provider failing never aborts the bundle.
    """
    metrics = LiteratureMetrics()
    topic = (topic or "").strip()
    th = hashlib.sha256(topic.encode("utf-8", errors="replace")).hexdigest()[:24]

    tier1: List[dict] = []
    if os.getenv("ORION_LITERATURE_TIER1", "true").strip().lower() in {"1", "true", "yes", "on"}:
        tier1 = load_recent_for_topic(th, limit=max(5, max_results * 3))

    want_oa = max(12, min(max_results + 20, 50))
    ax_n = max(6, min(max_results + 8, 25))
    ss_n = max(8, min(max_results + 10, 25))

    oa: List[dict] = []
    ss: List[dict] = []
    ax: List[dict] = []

    def _job_oa() -> List[dict]:
        try:
            primary = fetch_openalex_entries(topic, want_oa, metrics, apply_year_filter=True)
            if len(primary) < max(4, want_oa // 3):
                metrics.notes.append("openalex_client_year_refetch")
                secondary = fetch_openalex_entries(topic, want_oa, metrics, apply_year_filter=False)
                merged_oa: List[dict] = []
                seen_k: set[str] = set()
                for row in list(primary) + list(secondary):
                    k = _title_dedupe_key(str(row.get("title") or ""))
                    if not k or k in seen_k:
                        continue
                    seen_k.add(k)
                    merged_oa.append(row)
                return merged_oa
            return primary
        except Exception as exc:
            logger.warning("openalex: %s", exc)
            metrics.provider_failures["openalex"] = metrics.provider_failures.get("openalex", 0) + 1
            return []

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

    max_workers = int(os.getenv("ORION_LITERATURE_MAX_PARALLEL", "3"))
    max_workers = max(1, min(max_workers, 3))
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        f_oa = pool.submit(_job_oa)
        f_ss = pool.submit(_job_ss)
        f_ax = pool.submit(_job_ax)
        for fut in as_completed([f_oa, f_ss, f_ax]):
            try:
                fut.result()
            except Exception as exc:
                logger.warning("literature parallel join: %s", exc)
        oa = f_oa.result()
        ss = f_ss.result()
        ax = f_ax.result()

    merged = _merge_dedupe([tier1, oa, ax, ss])

    min_fill = max(8, min(20, max_results + 6))
    if len(merged) < min_fill and os.getenv("ORION_LITERATURE_TIER3", "true").strip().lower() in {"1", "true", "yes", "on"}:
        t3 = fetch_tier3_all(topic, limit_each=10, metrics=metrics)
        if t3:
            metrics.tier3_used = True
            merged = _merge_dedupe([merged, t3])

    pre_year = list(merged)
    merged, dropped = filter_entries_by_recency(pre_year)
    if dropped:
        metrics.notes.append(f"year_filter_dropped={dropped}")

    relax_years = int(os.getenv("ORION_LITERATURE_RECENCY_RELAX_YEARS", "0"))
    min_after = int(os.getenv("ORION_LITERATURE_MIN_AFTER_RECENCY", "5"))
    if len(merged) < min_after and relax_years > 0:
        floor = min_publication_year() - relax_years
        merged, dropped2 = filter_entries_by_recency(pre_year, min_year=floor)
        metrics.notes.append(f"year_filter_relaxed_by_{relax_years}_dropped_was={dropped2}")

    unknown_cap = int(os.getenv("ORION_LITERATURE_UNKNOWN_YEAR_CAP", "0"))
    if len(merged) < min_after and unknown_cap > 0:
        merged, _u = filter_entries_by_recency(
            pre_year,
            allow_unknown_year=True,
            max_unknown_year_rows=unknown_cap,
        )
        metrics.notes.append("year_filter_unknown_year_cap")

    merged = _rank_and_jitter(topic, merged)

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
