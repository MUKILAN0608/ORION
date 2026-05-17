from __future__ import annotations

import logging
import os
from typing import Any, Dict, List

import httpx

from integrations.literature.query_util import clip_topic
from integrations.literature.year_policy import filter_entries_by_recency, min_publication_year, parse_publication_year

logger = logging.getLogger("orion.literature.springer")

_SPRINGER_OA_URL = "https://api.springernature.com/openaccess/json"


def _api_key() -> str:
    return (
        os.getenv("SPRINGER_NATURE_API_KEY", "").strip()
        or os.getenv("ORION_SPRINGER_API_KEY", "").strip()
    )


def _enabled() -> bool:
    if os.getenv("ORION_SPRINGER_ENABLED", "true").strip().lower() not in {"1", "true", "yes", "on"}:
        return False
    return bool(_api_key())


def _abstract_text(value: Any) -> str:
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, dict):
        parts: List[str] = []
        for key in ("p", "text", "content"):
            v = value.get(key)
            if isinstance(v, str) and v.strip():
                parts.append(v.strip())
            elif isinstance(v, list):
                for item in v:
                    if isinstance(item, str) and item.strip():
                        parts.append(item.strip())
        return " ".join(parts).strip()
    return ""


def _normalize(rec: dict) -> Dict[str, str] | None:
    if not isinstance(rec, dict):
        return None
    title = str(rec.get("title") or "").strip()
    if not title:
        return None
    pub_date = rec.get("publicationDate") or rec.get("printDate") or rec.get("onlineDate") or ""
    year = parse_publication_year(pub_date) or parse_publication_year(str(pub_date)[:4])
    published = str(year) if year else "Not specified"
    summary = _abstract_text(rec.get("abstract")) or "Springer Nature open-access metadata."
    doi = str(rec.get("doi") or "").strip()
    url = str(rec.get("url") or "").strip()
    if not url and doi:
        url = f"https://doi.org/{doi}"
    venue = str(rec.get("publicationName") or rec.get("publisherName") or "")
    return {
        "title": title,
        "summary": summary[:8000],
        "published": published,
        "authors": [],
        "source": "springer",
        "url": url,
        "venue": venue,
        "citations": "0",
        "doi": doi,
    }


def fetch_springer_entries(topic: str, max_results: int, metrics: Any = None) -> List[dict]:
    if not _enabled():
        return []
    q = clip_topic(topic, max_chars=280)
    per_page = max(1, min(int(max_results), 25))
    params = {
        "q": q,
        "p": str(per_page),
        "api_key": _api_key(),
        "sort": "relevance",
    }
    if os.getenv("ORION_SPRINGER_RECENCY_FILTER", "true").strip().lower() in {"1", "true", "yes", "on"}:
        params["datefrom"] = str(min_publication_year())
    if metrics:
        metrics.provider_calls["springer"] = metrics.provider_calls.get("springer", 0) + 1
    try:
        with httpx.Client(timeout=httpx.Timeout(25.0, connect=10.0), follow_redirects=True) as client:
            r = client.get(_SPRINGER_OA_URL, params=params)
            if r.status_code != 200:
                if metrics:
                    metrics.provider_failures["springer"] = metrics.provider_failures.get("springer", 0) + 1
                    metrics.bump_http_event(f"springer_{r.status_code}")
                logger.warning("Springer Nature HTTP %s", r.status_code)
                return []
            if metrics:
                metrics.notes.append("springer_api_key_used")
            payload = r.json()
            records = payload.get("records") if isinstance(payload, dict) else []
            out: List[dict] = []
            for rec in records or []:
                norm = _normalize(rec)
                if norm:
                    out.append(norm)
            filtered, dropped = filter_entries_by_recency(out)
            if dropped and metrics:
                metrics.notes.append(f"springer_year_filter_dropped={dropped}")
            return filtered
    except Exception as exc:
        logger.warning("Springer Nature failed: %s", exc)
        if metrics:
            metrics.provider_failures["springer"] = metrics.provider_failures.get("springer", 0) + 1
        return []
