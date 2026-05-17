from __future__ import annotations

import logging
import os
import re
from typing import Any, Dict, List

import httpx

from integrations.literature.query_util import clip_topic
from integrations.literature.year_policy import min_publication_year, parse_publication_year

logger = logging.getLogger("orion.literature.serp")

_SERP_URL = "https://serpapi.com/search.json"
_YEAR_IN_TEXT = re.compile(r"\b(19|20)\d{2}\b")


def _api_key() -> str:
    return (
        os.getenv("SERPAPI_API_KEY", "").strip()
        or os.getenv("SERP_API_KEY", "").strip()
        or os.getenv("ORION_SERPAPI_API_KEY", "").strip()
    )


def _enabled() -> bool:
    if os.getenv("ORION_SERPAPI_ENABLED", "true").strip().lower() not in {"1", "true", "yes", "on"}:
        return False
    return bool(_api_key())


def _year_from_result(item: dict) -> str:
    pub = item.get("publication_info")
    if isinstance(pub, dict):
        summary = str(pub.get("summary") or "")
        m = _YEAR_IN_TEXT.search(summary)
        if m:
            return m.group(0)
    snippet = str(item.get("snippet") or "")
    m = _YEAR_IN_TEXT.search(snippet)
    if m:
        return m.group(0)
    return "Not specified"


def _citations_from_result(item: dict) -> str:
    cited = item.get("cited_by")
    if isinstance(cited, dict):
        val = cited.get("value")
        if val is not None:
            return str(val)
    return "0"


def _normalize(item: dict) -> Dict[str, str] | None:
    if not isinstance(item, dict):
        return None
    title = str(item.get("title") or "").strip()
    if not title:
        return None
    published = _year_from_result(item)
    summary = str(item.get("snippet") or "").strip() or "Google Scholar snippet via SerpAPI."
    url = str(item.get("link") or "").strip()
    pub = item.get("publication_info")
    venue = ""
    if isinstance(pub, dict):
        venue = str(pub.get("summary") or "")[:240]
    return {
        "title": title,
        "summary": summary[:8000],
        "published": published,
        "authors": [],
        "source": "serpapi_scholar",
        "url": url,
        "venue": venue,
        "citations": _citations_from_result(item),
        "doi": "",
    }


def fetch_serp_scholar_entries(topic: str, max_results: int, metrics: Any = None) -> List[dict]:
    if not _enabled():
        return []
    q = clip_topic(topic, max_chars=280)
    num = max(1, min(int(max_results), 20))
    params: Dict[str, str] = {
        "engine": "google_scholar",
        "q": q,
        "api_key": _api_key(),
        "num": str(num),
        "as_ylo": str(min_publication_year()),
    }
    if metrics:
        metrics.provider_calls["serpapi"] = metrics.provider_calls.get("serpapi", 0) + 1
    try:
        with httpx.Client(timeout=httpx.Timeout(35.0, connect=12.0), follow_redirects=True) as client:
            r = client.get(_SERP_URL, params=params)
            if r.status_code != 200:
                if metrics:
                    metrics.provider_failures["serpapi"] = metrics.provider_failures.get("serpapi", 0) + 1
                    metrics.bump_http_event(f"serpapi_{r.status_code}")
                logger.warning("SerpAPI HTTP %s", r.status_code)
                return []
            if metrics:
                metrics.notes.append("serpapi_api_key_used")
            payload = r.json()
            organic = payload.get("organic_results") if isinstance(payload, dict) else []
            out: List[dict] = []
            for row in organic or []:
                norm = _normalize(row)
                if norm:
                    y = parse_publication_year(norm.get("published"))
                    if y and y < min_publication_year():
                        continue
                    out.append(norm)
            return out
    except Exception as exc:
        logger.warning("SerpAPI failed: %s", exc)
        if metrics:
            metrics.provider_failures["serpapi"] = metrics.provider_failures.get("serpapi", 0) + 1
        return []
