from __future__ import annotations

import logging
import os
import random
import threading
import time
from typing import Any, Dict, List, Optional

import httpx

from integrations.literature.cache_layer import cache_get, cache_set, cache_key
from integrations.literature.circuit_breaker import get_breaker
from integrations.literature.headers import build_semantic_scholar_headers, safe_headers
from integrations.literature.query_util import clip_topic, compress_literature_query
from integrations.literature.ratelimit import S2_GATE
from integrations.literature.year_policy import filter_entries_by_recency

logger = logging.getLogger("orion.literature.s2")

SEMANTIC_SCHOLAR_API_URL = "https://api.semanticscholar.org/graph/v1/paper/search"

_DEFAULT_S2_FIELDS = (
    "title,year,abstract,url,venue,authors,citationCount,influentialCitationCount,"
    "publicationTypes,externalIds,journal"
)
_FALLBACK_S2_FIELDS = "title,year,abstract,url,venue,authors,citationCount,externalIds,journal"

_LOCKS_GUARD = threading.Lock()
_INFLIGHT_LOCKS: Dict[str, threading.Lock] = {}


def s2_default_search_fields() -> str:
    return (os.getenv("ORION_S2_SEARCH_FIELDS", _DEFAULT_S2_FIELDS).strip() or _DEFAULT_S2_FIELDS).replace(" ", "")


def semantic_scholar_circuit_is_open() -> bool:
    return get_breaker("semantic_scholar").is_circuit_open()


def _retryable_status(code: int) -> bool:
    return code in (429, 500, 502, 503, 504)


def _httpx_client() -> httpx.Client:
    return httpx.Client(http2=False, timeout=httpx.Timeout(25.0, connect=10.0), follow_redirects=True)


def _inflight_lock(cache_fingerprint: str) -> threading.Lock:
    with _LOCKS_GUARD:
        lk = _INFLIGHT_LOCKS.get(cache_fingerprint)
        if lk is None:
            lk = threading.Lock()
            _INFLIGHT_LOCKS[cache_fingerprint] = lk
        return lk


def _s2_query(topic: str, query: Optional[str]) -> str:
    base = clip_topic(query if query is not None else topic)
    if os.getenv("ORION_S2_COMPRESS_QUERY", "true").strip().lower() in {"1", "true", "yes", "on"}:
        return compress_literature_query(base)
    return base


def _negative_cache_ttl() -> int:
    return max(60, int(os.getenv("ORION_S2_NEGATIVE_CACHE_TTL", "600")))


def _retry_after_seconds(response: httpx.Response, attempt: int, *, had_api_key: bool) -> float:
    header = str(response.headers.get("retry-after") or "").strip()
    if header.isdigit():
        return max(1.0, min(float(header), 120.0))
    base = 6.0 if had_api_key else 10.0
    return min(45.0, base * attempt + random.uniform(0.0, 3.0))


def search_semantic_scholar_http(
    topic: str,
    limit: int = 10,
    offset: int = 0,
    *,
    fields: Optional[str] = None,
    query: Optional[str] = None,
    metrics: Any = None,
) -> List[dict]:
    """
    Semantic Scholar paper search: HTTP/1.1 only, global spacing, diskcache, in-flight dedupe,
    no retries on 401/403/404, circuit force-open on 403/401, soft failures on transport exhaustion.
    """
    if os.getenv("ORION_LITERATURE_S2_ENABLED", "true").strip().lower() not in {"1", "true", "yes", "on"}:
        return []

    q = _s2_query(topic, query)
    field_list = (fields or s2_default_search_fields()).replace(" ", "")
    lim = max(1, min(limit, 20))
    off = max(0, int(offset))

    fp = cache_key("s2", q, field_list, lim, off)

    cached = cache_get("s2", q, field_list, lim, off)
    if cached is not None:
        if metrics:
            metrics.cache_hits += 1
        return cached

    brk = get_breaker("semantic_scholar")
    if brk.is_circuit_open():
        logger.info("semantic_scholar skipped circuit_open")
        if metrics:
            metrics.bump_http_event("semantic_scholar_skipped_open")
            metrics.cache_misses += 1
        return []

    if metrics:
        metrics.cache_misses += 1

    params = {"query": q, "limit": lim, "offset": off, "fields": field_list}
    headers_auth = safe_headers(build_semantic_scholar_headers(omit_api_key=False))
    headers_plain = safe_headers(build_semantic_scholar_headers(omit_api_key=True))
    max_attempts = max(1, min(int(os.getenv("SEMANTIC_SCHOLAR_MAX_RETRIES", "3")), 6))
    had_api_key = bool(os.getenv("SEMANTIC_SCHOLAR_API_KEY", "").strip())
    retry_403_plain = os.getenv("ORION_S2_RETRY_403_WITHOUT_KEY", "true").strip().lower() in {"1", "true", "yes", "on"}
    cooldown_auth_error = float(
        os.getenv("ORION_S2_AUTH_ERROR_COOLDOWN_SECONDS", os.getenv("ORION_S2_403_COOLDOWN_SECONDS", "120"))
    )

    def _parse_ok_response(r: httpx.Response) -> List[dict]:
        payload = r.json()
        data = payload.get("data", []) if isinstance(payload, dict) else []
        return data if isinstance(data, list) else []

    def _execute_http() -> List[dict]:
        if metrics:
            metrics.provider_calls["semantic_scholar"] = metrics.provider_calls.get("semantic_scholar", 0) + 1
        t0 = time.perf_counter()
        neg_ttl = _negative_cache_ttl()

        for attempt in range(1, max_attempts + 1):
            try:
                S2_GATE.acquire()
                with _httpx_client() as client:
                    r = client.get(SEMANTIC_SCHOLAR_API_URL, params=params, headers=headers_auth)
            except httpx.TransportError as exc:
                logger.warning("Semantic Scholar transport error: %s", exc)
                if metrics:
                    metrics.retries["semantic_scholar"] = metrics.retries.get("semantic_scholar", 0) + 1
                if attempt >= max_attempts:
                    if brk.note_soft_failure():
                        if metrics:
                            metrics.circuit_opens["semantic_scholar"] = (
                                metrics.circuit_opens.get("semantic_scholar", 0) + 1
                            )
                    if metrics:
                        metrics.provider_failures["semantic_scholar"] = (
                            metrics.provider_failures.get("semantic_scholar", 0) + 1
                        )
                    return []
                time.sleep(min(15.0, (2**attempt) + random.uniform(0, 1.0)))
                continue

            code = r.status_code
            if code == 403:
                if metrics:
                    metrics.bump_http_event("semantic_scholar_403")
                snippet = (r.text or "")[:240].replace("\n", " ")
                snippet = snippet.encode("ascii", "replace").decode("ascii")
                recovered: Optional[List[dict]] = None
                if had_api_key and retry_403_plain and headers_auth != headers_plain:
                    try:
                        S2_GATE.acquire()
                        with _httpx_client() as client:
                            r2 = client.get(SEMANTIC_SCHOLAR_API_URL, params=params, headers=headers_plain)
                        if r2.status_code == 200:
                            recovered = _parse_ok_response(r2)
                    except httpx.TransportError as exc2:
                        logger.warning("Semantic Scholar 403 fallback transport error: %s", exc2)
                if recovered is not None:
                    logger.warning(
                        "Semantic Scholar: HTTP 403 with x-api-key (key may be invalid or not entitled to this "
                        "endpoint). Public request without key succeeded. Remove or fix SEMANTIC_SCHOLAR_API_KEY. "
                        "body=%r count=%s",
                        snippet,
                        len(recovered),
                    )
                    if metrics:
                        metrics.bump_http_event("semantic_scholar_403_recovered_unauthenticated")
                        metrics.notes.append("semantic_scholar_403_fallback_unauthenticated")
                    cache_set("s2", q, field_list, lim, off, recovered)
                    brk.reset()
                    if metrics:
                        metrics.provider_latencies_ms["semantic_scholar"] = round((time.perf_counter() - t0) * 1000, 2)
                    return recovered

                if metrics:
                    metrics.provider_failures["semantic_scholar"] = (
                        metrics.provider_failures.get("semantic_scholar", 0) + 1
                    )
                logger.error(
                    "Semantic Scholar HTTP 403 has_api_key=%s body=%r — set SEMANTIC_SCHOLAR_CONTACT in User-Agent, "
                    "verify API key at https://www.semanticscholar.org/product/api , or unset SEMANTIC_SCHOLAR_API_KEY "
                    "to use the public tier (rate-limited).",
                    had_api_key,
                    snippet,
                )
                brk.force_open(reason="http_403", cooldown_seconds=cooldown_auth_error)
                cache_set("s2", q, field_list, lim, off, [], expire_seconds=neg_ttl)
                return []

            if code == 401:
                if metrics:
                    metrics.bump_http_event("semantic_scholar_401")
                    metrics.provider_failures["semantic_scholar"] = (
                        metrics.provider_failures.get("semantic_scholar", 0) + 1
                    )
                brk.force_open(reason="http_401", cooldown_seconds=cooldown_auth_error)
                cache_set("s2", q, field_list, lim, off, [], expire_seconds=neg_ttl)
                return []

            if code == 404:
                if metrics:
                    metrics.bump_http_event("semantic_scholar_404")
                cache_set("s2", q, field_list, lim, off, [], expire_seconds=min(neg_ttl, 300))
                return []

            if _retryable_status(code):
                if metrics:
                    metrics.retries["semantic_scholar"] = metrics.retries.get("semantic_scholar", 0) + 1
                    if code == 429:
                        metrics.bump_http_event("semantic_scholar_429")
                        if field_list != _FALLBACK_S2_FIELDS:
                            metrics.notes.append("semantic_scholar_429_field_fallback")
                logger.warning("Semantic Scholar HTTP %s attempt %s/%s", code, attempt, max_attempts)
                if attempt >= max_attempts:
                    if brk.note_soft_failure():
                        if metrics:
                            metrics.circuit_opens["semantic_scholar"] = (
                                metrics.circuit_opens.get("semantic_scholar", 0) + 1
                            )
                    if metrics:
                        metrics.provider_failures["semantic_scholar"] = (
                            metrics.provider_failures.get("semantic_scholar", 0) + 1
                        )
                    return []
                if code == 429:
                    current_limit = max(1, int(params.get("limit") or lim))
                    params["limit"] = max(5, current_limit // 2)
                    params["fields"] = _FALLBACK_S2_FIELDS
                    time.sleep(_retry_after_seconds(r, attempt, had_api_key=had_api_key))
                else:
                    time.sleep(min(28.0, (2**attempt) + random.uniform(0, 2.0)))
                continue

            try:
                r.raise_for_status()
            except httpx.HTTPStatusError:
                if metrics:
                    metrics.provider_failures["semantic_scholar"] = (
                        metrics.provider_failures.get("semantic_scholar", 0) + 1
                    )
                return []

            papers = _parse_ok_response(r)
            cache_set("s2", q, field_list, lim, off, papers)
            brk.reset()
            if metrics:
                metrics.provider_latencies_ms["semantic_scholar"] = round((time.perf_counter() - t0) * 1000, 2)
            return papers

        return []

    lk = _inflight_lock(fp)
    with lk:
        cached2 = cache_get("s2", q, field_list, lim, off)
        if cached2 is not None:
            if metrics:
                metrics.cache_hits += 1
            return cached2
        if brk.is_circuit_open():
            return []
        return _execute_http()


def normalize_s2_paper(paper: dict) -> dict:
    authors_raw = paper.get("authors") or []
    authors = []
    for a in authors_raw:
        if isinstance(a, dict) and a.get("name"):
            authors.append({"name": str(a["name"])})
    year = paper.get("year")
    published = str(year) if year not in (None, "") else "Not specified"
    abstract = (paper.get("abstract") or "").strip()
    if abstract:
        summary = abstract[:8000]
    else:
        summary = (
            "Semantic Scholar returned no abstract for this record. "
            "Do not infer methods or results from the title alone."
        )
    ext = paper.get("externalIds") or {}
    doi = ""
    if isinstance(ext, dict):
        doi = str(ext.get("DOI") or ext.get("doi") or "").strip()
    venue = str(paper.get("venue") or "")[:240].strip()
    if not venue and isinstance(paper.get("journal"), dict):
        venue = str((paper.get("journal") or {}).get("name") or "").strip()
    cc = paper.get("citationCount")
    if cc is None:
        cc = 0
    influential = paper.get("influentialCitationCount")
    pub_types = list(paper.get("publicationTypes") or [])
    return {
        "title": str(paper.get("title") or "Not specified"),
        "summary": summary,
        "published": published,
        "authors": authors,
        "source": "semantic_scholar",
        "url": str(paper.get("url") or ""),
        "citations": str(cc),
        "influential_citations": str(influential or "0"),
        "doi": doi,
        "venue": venue,
        "journal": venue,
        "publication_type": ", ".join(str(x) for x in pub_types[:3]),
        "external_ids": ext if isinstance(ext, dict) else {},
    }


def sdk_semantic_scholar_raw(topic: str, limit: int, metrics: Any = None) -> List[dict]:
    """At most one optional SDK attempt (no internal SDK retry storm). Disabled by default."""
    try:
        from semanticscholar import SemanticScholar
    except Exception:
        return []

    brk = get_breaker("semantic_scholar")
    if brk.is_circuit_open():
        return []

    key = os.getenv("SEMANTIC_SCHOLAR_API_KEY", "").strip() or None
    q = _s2_query(topic, None)
    try:
        if metrics:
            metrics.notes.append("semantic_scholar_sdk_single_attempt")
        try:
            sch = SemanticScholar(timeout=25, api_key=key, retry=False)
        except TypeError:
            sch = SemanticScholar(timeout=25, api_key=key)
        res = sch.search_paper(
            query=q,
            limit=min(limit, 20),
            fields=[
                "title",
                "year",
                "abstract",
                "url",
                "venue",
                "authors",
                "citationCount",
                "influentialCitationCount",
                "publicationTypes",
                "externalIds",
                "journal",
            ],
        )
        out: List[dict] = []
        for paper in res or []:
            raw = getattr(paper, "raw_data", None)
            if isinstance(raw, dict):
                out.append(raw)
            elif isinstance(paper, dict):
                out.append(paper)
            if len(out) >= limit:
                break
        return out
    except Exception as exc:
        logger.warning("semanticscholar SDK single attempt failed: %s", exc)
        return []


def fetch_semantic_scholar_entries(
    topic: str,
    max_results: int,
    metrics: Any = None,
    *,
    query_override: Optional[str] = None,
) -> List[dict]:
    """Single HTTP retrieval path plus optional one SDK attempt (ORION_S2_SDK_FALLBACK)."""
    if os.getenv("ORION_LITERATURE_S2_ENABLED", "true").strip().lower() not in {"1", "true", "yes", "on"}:
        return []
    lim = max(1, min(max_results + 4, 20))
    query_candidates: List[Optional[str]] = []
    if query_override and str(query_override).strip():
        query_candidates.append(str(query_override).strip())
    query_candidates.append(None)
    deduped_candidates: List[Optional[str]] = []
    seen_queries = set()
    for candidate in query_candidates:
        normalized = _s2_query(topic, candidate)
        if not normalized or normalized in seen_queries:
            continue
        seen_queries.add(normalized)
        deduped_candidates.append(candidate)
    fields = s2_default_search_fields()
    papers: List[dict] = []
    for candidate in deduped_candidates:
        papers = search_semantic_scholar_http(topic, limit=lim, fields=fields, query=candidate, metrics=metrics)
        if papers:
            break
    if (
        not papers
        and os.getenv("ORION_S2_SDK_FALLBACK", "false").strip().lower() in {"1", "true", "yes", "on"}
        and not get_breaker("semantic_scholar").is_circuit_open()
    ):
        papers = sdk_semantic_scholar_raw(query_override or topic, lim, metrics)
    normalized = [normalize_s2_paper(p) for p in papers if isinstance(p, dict)]
    filtered, dropped = filter_entries_by_recency(normalized)
    if dropped and metrics:
        metrics.notes.append(f"s2_year_filter_dropped={dropped}")
    if metrics and os.getenv("SEMANTIC_SCHOLAR_API_KEY", "").strip():
        metrics.notes.append("semantic_scholar_api_key_used")
    return filtered
