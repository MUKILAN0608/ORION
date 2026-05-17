from __future__ import annotations

import logging
import os
import time
from typing import Any, Dict, List

import httpx

from integrations.literature.headers import safe_header, safe_headers
from integrations.literature.query_util import clip_topic
from integrations.literature.year_policy import filter_entries_by_recency

logger = logging.getLogger("orion.literature.core")

_CORE_URL = "https://api.core.ac.uk/v3/search/works/"


def _api_key() -> str:
    return (
        os.getenv("CORE_API_KEY", "").strip()
        or os.getenv("ORION_CORE_API_KEY", "").strip()
    )


def _enabled() -> bool:
    if os.getenv("ORION_CORE_ENABLED", "true").strip().lower() not in {"1", "true", "yes", "on"}:
        return False
    return bool(_api_key())


def _client() -> httpx.Client:
    key = _api_key()
    headers = safe_headers(
        {
            "Authorization": f"Bearer {safe_header(key, max_len=200)}",
            "Accept": "application/json",
            "User-Agent": os.getenv(
                "ORION_CORE_USER_AGENT",
                "ORION-Literature/1.0 (CORE; https://core.ac.uk/services/api)",
            ),
        }
    )
    return httpx.Client(timeout=httpx.Timeout(25.0, connect=10.0), follow_redirects=True, headers=headers)


def _normalize(item: dict) -> Dict[str, str] | None:
    if not isinstance(item, dict):
        return None
    title = str(item.get("title") or "").strip()
    if not title:
        return None
    year = item.get("yearPublished") or item.get("publishedDate")
    published = "Not specified"
    if year is not None:
        published = str(year)[:4] if not isinstance(year, int) else str(year)
    abstract = str(item.get("abstract") or "").strip()
    summary = abstract[:8000] if abstract else "CORE metadata; abstract not available for this record."
    doi = str(item.get("doi") or "").strip()
    fulltext_urls = item.get("sourceFulltextUrls")
    fallback_url = ""
    if isinstance(fulltext_urls, list) and fulltext_urls:
        fallback_url = str(fulltext_urls[0] or "")
    url = str(item.get("downloadUrl") or fallback_url or "").strip()
    if not url and doi:
        url = f"https://doi.org/{doi}"
    cites = item.get("citationCount")
    cites_s = str(int(cites)) if isinstance(cites, int) else str(cites or "0")
    venue = ""
    journals = item.get("journals")
    if isinstance(journals, list) and journals:
        j0 = journals[0]
        if isinstance(j0, dict):
            venue = str(j0.get("title") or j0.get("name") or "")
        else:
            venue = str(j0)
    return {
        "title": title,
        "summary": summary,
        "published": published,
        "authors": [],
        "source": "core",
        "url": url,
        "venue": venue,
        "citations": cites_s,
        "doi": doi,
    }


def fetch_core_entries(topic: str, max_results: int, metrics: Any = None) -> List[dict]:
    if not _enabled():
        return []
    q = clip_topic(topic, max_chars=280)
    limit = max(1, min(int(max_results), 25))
    params = {"q": q, "limit": str(limit), "offset": "0"}
    if metrics:
        metrics.provider_calls["core"] = metrics.provider_calls.get("core", 0) + 1
    max_attempts = max(1, min(int(os.getenv("ORION_CORE_MAX_RETRIES", "3")), 5))
    last_code = 0
    try:
        with _client() as client:
            for attempt in range(1, max_attempts + 1):
                r = client.get(_CORE_URL, params=params)
                last_code = r.status_code
                if r.status_code == 200:
                    payload = r.json()
                    rows = payload.get("results") if isinstance(payload, dict) else []
                    out: List[dict] = []
                    for row in rows or []:
                        norm = _normalize(row)
                        if norm:
                            out.append(norm)
                    filtered, dropped = filter_entries_by_recency(out)
                    if dropped and metrics:
                        metrics.notes.append(f"core_year_filter_dropped={dropped}")
                    if out and not filtered and metrics:
                        metrics.notes.append("core_api_ok_all_outside_recency_window")
                    if metrics:
                        metrics.notes.append("core_api_key_used")
                    return filtered
                if r.status_code in (429, 500, 502, 503, 504) and attempt < max_attempts:
                    if metrics:
                        metrics.retries["core"] = metrics.retries.get("core", 0) + 1
                        metrics.bump_http_event(f"core_{r.status_code}")
                    time.sleep(min(12.0, (2**attempt) + 0.5))
                    continue
                break
        if metrics:
            metrics.provider_failures["core"] = metrics.provider_failures.get("core", 0) + 1
            metrics.bump_http_event(f"core_{last_code}")
        logger.warning("CORE HTTP %s after %s attempts", last_code, max_attempts)
        return []
    except Exception as exc:
        logger.warning("CORE failed: %s", exc)
        if metrics:
            metrics.provider_failures["core"] = metrics.provider_failures.get("core", 0) + 1
        return []
