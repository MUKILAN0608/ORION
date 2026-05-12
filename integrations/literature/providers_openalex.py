from __future__ import annotations

import logging
import os
import random
import threading
import time
from typing import Any, Dict, List, Optional

import httpx

from integrations.literature.headers import safe_header, safe_headers
from integrations.literature.query_util import compress_literature_query

logger = logging.getLogger("orion.literature.openalex")

_OPENALEX_URL = "https://api.openalex.org/works"
_OA_GATE_LOCK = threading.Lock()
_OA_LAST = 0.0


def _openalex_min_interval() -> float:
    return max(0.9, float(os.getenv("ORION_OPENALEX_MIN_INTERVAL_SECONDS", "1.1")))


def _openalex_acquire() -> None:
    global _OA_LAST
    with _OA_GATE_LOCK:
        now = time.monotonic()
        gap = now - _OA_LAST
        need = _openalex_min_interval() - gap
        if need > 0:
            need += random.uniform(0.0, min(0.35, _openalex_min_interval() * 0.2))
            time.sleep(need)
        _OA_LAST = time.monotonic()


def _mailto() -> str:
    return (
        os.getenv("ORION_OPENALEX_MAILTO", "").replace("mailto:", "").strip()
        or os.getenv("ORION_CONTACT_MAILTO", "").replace("mailto:", "").strip()
        or os.getenv("SEMANTIC_SCHOLAR_CONTACT", "").strip()
    )


def _httpx_client() -> httpx.Client:
    return httpx.Client(http2=False, timeout=httpx.Timeout(30.0, connect=12.0), follow_redirects=True)


def _decode_abstract(inv: Any) -> str:
    if not isinstance(inv, dict) or not inv:
        return ""
    parts: List[tuple[int, str]] = []
    for word, positions in inv.items():
        if not isinstance(word, str):
            continue
        if isinstance(positions, list):
            for p in positions:
                try:
                    parts.append((int(p), word))
                except (TypeError, ValueError):
                    continue
    parts.sort(key=lambda x: x[0])
    return " ".join(w for _, w in parts)[:6000]


def _normalize_work(w: dict) -> Optional[dict]:
    if not isinstance(w, dict):
        return None
    title = w.get("display_name") or w.get("title") or ""
    title = str(title).strip()
    if not title:
        return None
    year = w.get("publication_year")
    published = str(year) if year not in (None, "") else "Not specified"
    cites = w.get("cited_by_count")
    cites_s = str(int(cites)) if isinstance(cites, int) else str(cites or "0")
    doi = ""
    if isinstance(w.get("doi"), str):
        doi = w["doi"].replace("https://doi.org/", "").strip()
    abstract = _decode_abstract(w.get("abstract_inverted_index"))
    summary = abstract.strip() if abstract else "OpenAlex returned no abstract for this record."
    wid = str(w.get("id") or "").strip()
    url = wid if wid.startswith("http") else (f"https://openalex.org/{wid.split('/')[-1]}" if wid else "")
    return {
        "title": title,
        "summary": summary[:8000],
        "published": published,
        "authors": [],
        "source": "openalex",
        "url": url,
        "citations": cites_s,
        "doi": doi,
    }


def fetch_openalex_entries(topic: str, max_results: int, metrics: Any = None) -> List[dict]:
    """
    OpenAlex works search (HTTP/1.1 only). Optional; failures return [].
    """
    if os.getenv("ORION_OPENALEX_ENABLED", "true").strip().lower() not in {"1", "true", "yes", "on"}:
        return []
    mailto = _mailto()
    if not mailto or "@" not in mailto:
        logger.warning(
            "OpenAlex disabled: set ORION_OPENALEX_MAILTO or ORION_CONTACT_MAILTO (mailto) for polite pool access."
        )
        return []

    q = compress_literature_query(topic)
    if not q:
        return []
    per = max(3, min(int(max_results), 25))
    params = {
        "search": q,
        "per_page": str(per),
        "mailto": safe_header(mailto, max_len=200),
        "select": "id,display_name,publication_year,cited_by_count,doi,abstract_inverted_index",
    }
    headers = safe_headers(
        {
            "User-Agent": safe_header(
                os.getenv("ORION_OPENALEX_USER_AGENT", "").strip()
                or f"ORION-Research-Agent/1.0 (mailto:{mailto})",
                max_len=400,
            ),
            "Accept": "application/json",
            "Connection": "keep-alive",
        }
    )

    if metrics:
        metrics.provider_calls["openalex"] = metrics.provider_calls.get("openalex", 0) + 1

    t0 = time.perf_counter()
    max_attempts = max(1, min(int(os.getenv("ORION_OPENALEX_MAX_RETRIES", "3")), 6))
    last_code = 0
    for attempt in range(1, max_attempts + 1):
        try:
            _openalex_acquire()
            with _httpx_client() as client:
                r = client.get(_OPENALEX_URL, params=params, headers=headers)
            last_code = r.status_code
            if last_code == 429:
                if metrics:
                    metrics.retries["openalex"] = metrics.retries.get("openalex", 0) + 1
                    metrics.bump_http_event("openalex_429")
                if attempt < max_attempts:
                    time.sleep(min(25.0, (2**attempt) + random.uniform(0, 1.5)))
                    continue
                return []
            if last_code in (500, 502, 503, 504):
                if metrics:
                    metrics.retries["openalex"] = metrics.retries.get("openalex", 0) + 1
                if attempt < max_attempts:
                    time.sleep(min(20.0, (2**attempt) + random.uniform(0, 1.0)))
                    continue
                return []
            if last_code in (401, 403, 404):
                if metrics:
                    metrics.provider_failures["openalex"] = metrics.provider_failures.get("openalex", 0) + 1
                    metrics.bump_http_event(f"openalex_{last_code}")
                logger.warning("OpenAlex non-retryable HTTP %s", last_code)
                return []
            r.raise_for_status()
            payload = r.json()
            results = payload.get("results", []) if isinstance(payload, dict) else []
            out: List[dict] = []
            for item in results:
                norm = _normalize_work(item)
                if norm:
                    out.append(norm)
            if metrics:
                metrics.provider_latencies_ms["openalex"] = round((time.perf_counter() - t0) * 1000, 2)
            return out
        except httpx.TransportError as exc:
            logger.warning("OpenAlex transport error: %s", exc)
            if metrics:
                metrics.retries["openalex"] = metrics.retries.get("openalex", 0) + 1
            if attempt >= max_attempts:
                if metrics:
                    metrics.provider_failures["openalex"] = metrics.provider_failures.get("openalex", 0) + 1
                return []
            time.sleep(min(12.0, (2**attempt) + random.uniform(0, 0.75)))
        except Exception as exc:
            logger.warning("OpenAlex failed: %s", exc)
            if metrics:
                metrics.provider_failures["openalex"] = metrics.provider_failures.get("openalex", 0) + 1
            return []
    return []
