from __future__ import annotations

import logging
import os
import random
import time
from typing import Any, List, Optional

from integrations.literature.circuit_breaker import CircuitOpenError, get_breaker
from integrations.literature.year_policy import filter_entries_by_recency

logger = logging.getLogger("orion.literature.arxiv")


def resolve_arxiv_relevance_sort():
    """arxiv 2.x uses SortCriterion; older wheels used Sort. Never crash if neither exists."""
    try:
        import arxiv  # type: ignore
    except Exception:
        return None, None
    sc = getattr(arxiv, "SortCriterion", None) or getattr(arxiv, "Sort", None)
    if sc is None:
        return None, None
    rel = getattr(sc, "Relevance", None)
    return arxiv, rel


def fetch_arxiv_entries(topic: str, max_results: int, metrics: Any = None) -> List[dict]:
    mod, sort_rel = resolve_arxiv_relevance_sort()
    if mod is None:
        from integrations.literature.providers_arxiv_http import fetch_arxiv_entries_http

        if metrics:
            metrics.provider_calls["arxiv"] = metrics.provider_calls.get("arxiv", 0) + 1
        return fetch_arxiv_entries_http(topic, max_results, metrics)

    per = max(1, min(max_results, 25))
    try:
        from config.pipeline_performance import pipeline_power_execution

        power_mode = pipeline_power_execution()
    except ImportError:
        power_mode = False
    delay = max(3.0, float(os.getenv("ORION_ARXIV_DELAY_SECONDS", "3.1")))
    if power_mode:
        delay = max(0.4, float(os.getenv("ORION_POWER_ARXIV_DELAY_SECONDS", "0.8")))
    delay += random.uniform(0.0, min(0.75, delay * 0.15))
    retries = max(5, int(os.getenv("ORION_ARXIV_NUM_RETRIES", "5")))
    if power_mode:
        retries = max(1, int(os.getenv("ORION_POWER_ARXIV_NUM_RETRIES", "1")))
    page_size = max(5, min(per, 25))

    def _run() -> List[dict]:
        if metrics:
            metrics.provider_calls["arxiv"] = metrics.provider_calls.get("arxiv", 0) + 1
        t0 = time.perf_counter()
        try:
            client = mod.Client(page_size=page_size, delay_seconds=delay, num_retries=retries)
        except Exception as exc:
            logger.warning("arxiv.Client init failed: %s", exc)
            return []
        kw = {"query": (topic or "").strip(), "max_results": per}
        if sort_rel is not None:
            kw["sort_by"] = sort_rel
        search = mod.Search(**kw)
        out: List[dict] = []
        try:
            for result in client.results(search):
                title = str(getattr(result, "title", "") or "").replace("\n", " ").strip()
                summary = str(getattr(result, "summary", "") or "").replace("\n", " ").strip()
                published = "Not specified"
                try:
                    if getattr(result, "published", None):
                        published = str(result.published.date())
                except Exception:
                    pass
                authors = []
                for a in getattr(result, "authors", []) or []:
                    name = getattr(a, "name", None)
                    if name:
                        authors.append({"name": str(name)})
                doi = ""
                try:
                    dj = getattr(result, "doi", None)
                    if dj:
                        doi = str(dj).replace("https://doi.org/", "").strip()
                except Exception:
                    pass
                out.append(
                    {
                        "title": title or "Not specified",
                        "summary": summary[:4000] if summary else "Not specified",
                        "published": published,
                        "authors": authors,
                        "source": "arxiv",
                        "url": str(getattr(result, "entry_id", "") or ""),
                        "citations": "0",
                        "doi": doi,
                    }
                )
                if len(out) >= per:
                    break
        except Exception as exc:
            logger.warning("arXiv client retrieval failed: %s", exc)
            if metrics:
                metrics.provider_failures["arxiv"] = metrics.provider_failures.get("arxiv", 0) + 1
            from integrations.literature.providers_arxiv_http import fetch_arxiv_entries_http

            return fetch_arxiv_entries_http(topic, per, metrics)
        if metrics:
            metrics.provider_latencies_ms["arxiv"] = round((time.perf_counter() - t0) * 1000, 2)
        filtered, dropped = filter_entries_by_recency(out)
        if dropped and metrics is not None:
            metrics.notes.append(f"arxiv_year_filter_dropped={dropped}")
        return filtered

    brk = get_breaker("arxiv")
    try:
        return brk.call(_run, on_open_return=[])
    except CircuitOpenError:
        if metrics:
            metrics.circuit_opens["arxiv"] = metrics.circuit_opens.get("arxiv", 0) + 1
        return []
    except Exception as exc:
        logger.warning("arXiv circuit call failed: %s", exc)
        from integrations.literature.providers_arxiv_http import fetch_arxiv_entries_http

        return fetch_arxiv_entries_http(topic, max_results, metrics)
