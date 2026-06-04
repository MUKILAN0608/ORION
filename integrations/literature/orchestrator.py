from __future__ import annotations

import hashlib
import logging
import math
import os
import random
import re
import secrets
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any, Dict, List, Optional, Tuple

from integrations.literature.metrics import LiteratureMetrics, set_last_literature_metrics
from integrations.literature.paper_store import load_recent_for_topic, upsert_papers
from integrations.literature.providers_arxiv import fetch_arxiv_entries
from integrations.literature.providers_core import fetch_core_entries
from integrations.literature.providers_openalex import fetch_openalex_entries
from integrations.literature.query_util import build_authority_aware_queries
from integrations.literature.providers_semantic_scholar import fetch_semantic_scholar_entries
from integrations.literature.providers_serp import fetch_serp_scholar_entries
from integrations.literature.providers_springer import fetch_springer_entries
from integrations.literature.providers_tier3 import fetch_tier3_all
from integrations.literature.year_policy import (
    entry_publication_year,
    filter_entries_by_recency,
    literature_year_window,
    min_publication_year,
    strict_literature_recency,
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


def _literature_citation_boost() -> float:
    try:
        from config.orion_x_reviewer_authenticity import literature_citation_boost_weight

        return literature_citation_boost_weight()
    except ImportError:
        return 1.0


def _composite_evidence_score(
    topic: str,
    entry: dict,
    ontology_lock: Optional[Dict[str, Any]] = None,
) -> float:
    tks = _topic_tokens(topic)
    title = str(entry.get("title") or "")
    summary = str(entry.get("summary") or "")
    text = f"{title} {summary}".lower()
    overlap = len(tks.intersection(set(re.findall(r"[a-zA-Z]{3,}", text))))
    semantic = min(1.0, overlap / 6.0)
    try:
        cites = float(str(entry.get("citations") or "0"))
    except Exception:
        cites = 0.0
    from literature_governance import literature_use_citation_rules, score_paper_credibility

    cite_score = min(1.0, math.log10(max(1.0, cites + 1.0)) / 3.0) if literature_use_citation_rules() else 0.0
    y = entry_publication_year(entry) or 0
    recency = 0.0
    if y > 0:
        span = max(1, min(12, int(os.getenv("ORION_LITERATURE_YEAR_WINDOW", "5")) + 2))
        recency = max(0.0, min(1.0, (y - (min_publication_year() - 1)) / float(span)))
    venue = str(entry.get("venue") or entry.get("journal") or "")
    src = str(entry.get("source") or "")
    venue_score = _venue_tier_score(src, venue)

    ont_score = 0.0
    ontology_first = False
    ecosystem_firewall = False
    try:
        from config.orion_x_ontology_first_execution import ontology_first_execution_enabled
        from integrations.literature.ontology_native_filter import score_ontology_native_entry

        ontology_first = ontology_first_execution_enabled()
        try:
            from orion_domain_immutability_core import literature_ecosystem_firewall_enabled

            ecosystem_firewall = literature_ecosystem_firewall_enabled()
        except ImportError:
            pass
        if ontology_first or ontology_lock or ecosystem_firewall:
            ont_score = score_ontology_native_entry(entry, topic, ontology_lock)
    except ImportError:
        pass
    authority_score = float((score_paper_credibility(entry) or {}).get("credibility_score", 0) or 0)

    if ontology_first or ecosystem_firewall:
        # Semantic similarity explicitly last — ontology + venue + citations dominate.
        cite_w = 0.24 * _literature_citation_boost()
        if literature_use_citation_rules():
            return (
                0.30 * ont_score
                + 0.20 * authority_score
                + 0.16 * recency
                + cite_w * cite_score
                + 0.08 * venue_score
                + 0.06 * semantic
            )
        return 0.36 * ont_score + 0.24 * authority_score + 0.18 * recency + 0.08 * venue_score + 0.08 * semantic

    cite_w = 0.32 * _literature_citation_boost()
    if literature_use_citation_rules():
        return 0.26 * semantic + cite_w * cite_score + 0.18 * recency + 0.20 * authority_score + 0.10 * venue_score
    return 0.34 * semantic + 0.24 * recency + 0.28 * authority_score + 0.14 * venue_score


def _rank_and_jitter(
    topic: str,
    entries: List[dict],
    ontology_lock: Optional[Dict[str, Any]] = None,
) -> List[dict]:
    scored: List[Tuple[float, float, dict]] = []
    stochastic = os.getenv("ORION_STOCHASTIC_RETRIEVAL", "false").strip().lower() in {"1", "true", "yes", "on"}
    for e in entries:
        base = _composite_evidence_score(topic, e, ontology_lock)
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


def retrieve_evidence_bundle(
    topic: str,
    max_results: int = 8,
    *,
    ontology_lock: Optional[Dict[str, Any]] = None,
) -> Tuple[List[dict], Dict[str, Any]]:
    """
    Tiered retrieval: local SQLite cache + OpenAlex + arXiv + Semantic Scholar + CORE + Springer + SerpAPI
    (parallel where configured) + optional tier3,
    then strict 5-year client filter with bounded fallbacks. One provider failing never aborts the bundle.
    """
    from integrations.literature.env_bootstrap import literature_provider_key_status, load_literature_env

    load_literature_env()
    metrics = LiteratureMetrics()
    key_status = literature_provider_key_status()
    active_keys = [name for name, st in key_status.items() if st.get("configured")]
    metrics.notes.append(f"providers_keys_active={','.join(active_keys) or 'none'}")
    for name, st in key_status.items():
        if name == "arxiv":
            continue
        if not st.get("configured"):
            metrics.notes.append(f"provider_key_missing:{name}")
            logger.warning(
                "Literature provider %s has no API key (%s)",
                name,
                st.get("env_var"),
            )
    topic = (topic or "").strip()
    th = hashlib.sha256(topic.encode("utf-8", errors="replace")).hexdigest()[:24]
    query_variants = build_authority_aware_queries(
        topic,
        ontology_lock=ontology_lock,
        benchmark_card=(ontology_lock or {}).get("benchmark_card") if ontology_lock else None,
    )
    primary_query = query_variants[0] if query_variants else topic
    secondary_query = query_variants[1] if len(query_variants) > 1 else None

    tier1: List[dict] = []
    if os.getenv("ORION_LITERATURE_TIER1", "true").strip().lower() in {"1", "true", "yes", "on"}:
        tier1 = load_recent_for_topic(th, limit=max(5, max_results * 3))

    want_oa = max(12, min(max_results + 20, 50))
    ax_n = max(6, min(max_results + 8, 25))
    ss_n = max(8, min(max_results + 10, 25))
    try:
        from config.pipeline_performance import literature_orchestrator_caps

        caps = literature_orchestrator_caps(max_results)
        want_oa = caps["openalex"]
        ax_n = caps["arxiv"]
        ss_n = caps["semantic_scholar"]
    except ImportError:
        pass

    oa: List[dict] = []
    ss: List[dict] = []
    ax: List[dict] = []
    core: List[dict] = []
    springer: List[dict] = []
    serp: List[dict] = []

    def _job_oa() -> List[dict]:
        try:
            primary = fetch_openalex_entries(
                topic,
                want_oa,
                metrics,
                query_override=primary_query,
                apply_year_filter=True,
            )
            if (
                len(primary) < max(4, want_oa // 3)
                and not strict_literature_recency()
                and os.getenv("ORION_OPENALEX_ALLOW_UNFILTERED_REFETCH", "false").strip().lower()
                in {"1", "true", "yes", "on"}
            ):
                metrics.notes.append("openalex_client_year_refetch")
                secondary = fetch_openalex_entries(
                    topic,
                    want_oa,
                    metrics,
                    query_override=secondary_query or primary_query,
                    apply_year_filter=False,
                )
                merged_oa: List[dict] = []
                seen_k: set[str] = set()
                for row in list(primary) + list(secondary):
                    k = _title_dedupe_key(str(row.get("title") or ""))
                    if not k or k in seen_k:
                        continue
                    seen_k.add(k)
                    merged_oa.append(row)
                filtered, _ = filter_entries_by_recency(merged_oa)
                return filtered
            return primary
        except Exception as exc:
            logger.warning("openalex: %s", exc)
            metrics.provider_failures["openalex"] = metrics.provider_failures.get("openalex", 0) + 1
            return []

    def _job_ss() -> List[dict]:
        try:
            return fetch_semantic_scholar_entries(topic, ss_n, metrics, query_override=primary_query)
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

    def _job_core() -> List[dict]:
        try:
            return fetch_core_entries(topic, ss_n, metrics)
        except Exception as exc:
            logger.warning("core worker: %s", exc)
            metrics.provider_failures["core"] = metrics.provider_failures.get("core", 0) + 1
            return []

    def _job_springer() -> List[dict]:
        try:
            return fetch_springer_entries(topic, ss_n, metrics)
        except Exception as exc:
            logger.warning("springer worker: %s", exc)
            metrics.provider_failures["springer"] = metrics.provider_failures.get("springer", 0) + 1
            return []

    def _job_serp() -> List[dict]:
        try:
            return fetch_serp_scholar_entries(topic, max(6, min(ss_n, 12)), metrics)
        except Exception as exc:
            logger.warning("serpapi worker: %s", exc)
            metrics.provider_failures["serpapi"] = metrics.provider_failures.get("serpapi", 0) + 1
            return []

    jobs = [
        ("oa", _job_oa),
        ("ss", _job_ss),
        ("ax", _job_ax),
        ("core", _job_core),
        ("springer", _job_springer),
        ("serp", _job_serp),
    ]
    try:
        from config.pipeline_performance import (
            pipeline_literature_balanced_providers,
            pipeline_literature_minimal_providers,
        )

        if pipeline_literature_minimal_providers():
            jobs = [("ss", _job_ss), ("ax", _job_ax)]
            metrics.notes.append("literature_minimal_providers=ss,arxiv")
        elif pipeline_literature_balanced_providers():
            jobs = [("ss", _job_ss), ("ax", _job_ax), ("oa", _job_oa)]
            metrics.notes.append("literature_balanced_providers=ss,arxiv,openalex")
    except ImportError:
        pass
    max_workers = int(os.getenv("ORION_LITERATURE_MAX_PARALLEL", "6"))
    max_workers = max(1, min(max_workers, len(jobs)))
    futures = {}
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        for name, fn in jobs:
            futures[name] = pool.submit(fn)
        for fut in as_completed(futures.values()):
            try:
                fut.result()
            except Exception as exc:
                logger.warning("literature parallel join: %s", exc)
        oa = futures["oa"].result() if "oa" in futures else []
        ss = futures["ss"].result() if "ss" in futures else []
        ax = futures["ax"].result() if "ax" in futures else []
        core = futures["core"].result() if "core" in futures else []
        springer = futures["springer"].result() if "springer" in futures else []
        serp = futures["serp"].result() if "serp" in futures else []

    merged = _merge_dedupe([tier1, oa, ax, ss, core, springer, serp])

    min_fill = max(8, min(20, max_results + 6))
    tier3_on = os.getenv("ORION_LITERATURE_TIER3", "true").strip().lower() in {"1", "true", "yes", "on"}
    try:
        from config.pipeline_performance import pipeline_literature_minimal_providers

        if pipeline_literature_minimal_providers():
            tier3_on = False
    except ImportError:
        pass
    if len(merged) < min_fill and tier3_on:
        t3 = fetch_tier3_all(topic, limit_each=10, metrics=metrics)
        if t3:
            metrics.tier3_used = True
            merged = _merge_dedupe([merged, t3])

    pre_year = list(merged)
    merged, dropped = filter_entries_by_recency(pre_year)
    if dropped:
        metrics.notes.append(f"year_filter_dropped={dropped}")

    relax_years = 0 if strict_literature_recency() else int(os.getenv("ORION_LITERATURE_RECENCY_RELAX_YEARS", "0"))
    min_after = int(os.getenv("ORION_LITERATURE_MIN_AFTER_RECENCY", "5"))
    if len(merged) < min_after and relax_years > 0:
        floor = min_publication_year() - relax_years
        merged, dropped2 = filter_entries_by_recency(pre_year, min_year=floor)
        metrics.notes.append(f"year_filter_relaxed_by_{relax_years}_dropped_was={dropped2}")

    unknown_cap = 0 if strict_literature_recency() else int(os.getenv("ORION_LITERATURE_UNKNOWN_YEAR_CAP", "0"))
    if len(merged) < min_after and unknown_cap > 0:
        merged, _u = filter_entries_by_recency(
            pre_year,
            allow_unknown_year=True,
            max_unknown_year_rows=unknown_cap,
        )
        metrics.notes.append("year_filter_unknown_year_cap")
    if strict_literature_recency():
        metrics.notes.append(
            f"strict_recency_window={literature_year_window()}y min_year={min_publication_year()}"
        )

    try:
        from integrations.literature.ontology_native_filter import (
            filter_entries_ontology_native,
            ontology_native_literature_enabled,
        )

        if ontology_native_literature_enabled() or ontology_lock:
            merged, ont_dropped = filter_entries_ontology_native(
                merged, topic, ontology_lock
            )
            if ont_dropped:
                metrics.notes.append(f"ontology_native_dropped={len(ont_dropped)}")
    except ImportError:
        pass

    merged = _rank_and_jitter(topic, merged, ontology_lock)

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
