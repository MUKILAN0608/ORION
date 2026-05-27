from __future__ import annotations

import logging
import os
import random
import threading
import time
from typing import Any, Dict, List, Optional

import httpx

from integrations.literature.headers import safe_header, safe_headers
from integrations.literature.query_util import clip_topic, compress_literature_query
from integrations.literature.year_policy import max_publication_year, min_publication_year

logger = logging.getLogger("orion.literature.openalex")

_OPENALEX_URL = "https://api.openalex.org/works"
_OA_GATE_LOCK = threading.Lock()
_OA_LAST = 0.0
_OPENALEX_SELECT_FIELDS = (
    "id,display_name,publication_year,cited_by_count,doi,abstract_inverted_index,"
    "type,ids,primary_location,authorships"
)
_OPENALEX_SELECT_FIELDS_FALLBACK = "id,display_name,publication_year,cited_by_count,doi,type,ids,primary_location"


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


def _git_user_email() -> str:
    if os.getenv("ORION_OPENALEX_TRY_GIT_EMAIL", "true").strip().lower() not in {"1", "true", "yes", "on"}:
        return ""
    try:
        import subprocess

        for args in (
            ["git", "config", "user.email"],
            ["git", "config", "--global", "user.email"],
        ):
            proc = subprocess.run(
                args,
                capture_output=True,
                text=True,
                timeout=2.0,
                cwd=os.getcwd(),
            )
            if proc.returncode == 0 and proc.stdout:
                line = proc.stdout.strip()
                if "@" in line:
                    return line
    except Exception:
        return ""
    return ""


def _mailto() -> str:
    return (
        os.getenv("ORION_OPENALEX_MAILTO", "").replace("mailto:", "").strip()
        or os.getenv("ORION_CONTACT_MAILTO", "").replace("mailto:", "").strip()
        or os.getenv("SEMANTIC_SCHOLAR_CONTACT", "").strip()
        or os.getenv("ORION_DEFAULT_CONTACT_EMAIL", "").strip()
        or os.getenv("GIT_AUTHOR_EMAIL", "").strip()
        or os.getenv("EMAIL", "").strip()
        or _git_user_email()
    )


def _valid_contact_email(value: str) -> bool:
    contact = (value or "").strip()
    if "@" not in contact:
        return False
    domain = contact.rsplit("@", 1)[-1]
    return "." in domain and not domain.startswith(".") and not domain.endswith(".")


def openalex_search_queries(topic: str) -> List[str]:
    """Alternate queries to improve recall when the compressed query under-fetches."""
    raw = (topic or "").strip()
    queries: List[str] = []
    for candidate in (
        compress_literature_query(raw),
        clip_topic(raw, 280),
        clip_topic(raw, 120),
    ):
        c = (candidate or "").strip()
        if c and c not in queries:
            queries.append(c)
    return queries[:4]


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
    venue = ""
    primary = w.get("primary_location") or {}
    if isinstance(primary, dict):
        source = primary.get("source") or {}
        if isinstance(source, dict):
            venue = str(source.get("display_name") or source.get("host_organization_name") or "").strip()
    if not venue:
        host = w.get("host_venue") or {}
        if isinstance(host, dict):
            venue = str(host.get("display_name") or "").strip()
    authors = []
    for author_row in list(w.get("authorships") or [])[:12]:
        author = (author_row or {}).get("author") or {}
        name = str(author.get("display_name") or "").strip()
        if name:
            authors.append({"name": name})
    external_ids = dict(w.get("ids") or {}) if isinstance(w.get("ids"), dict) else {}
    return {
        "title": title,
        "summary": summary[:8000],
        "published": published,
        "authors": authors,
        "source": "openalex",
        "url": url,
        "citations": cites_s,
        "doi": doi,
        "venue": venue,
        "journal": venue,
        "publication_type": str(w.get("type") or ""),
        "external_ids": external_ids,
    }


def _openalex_single_search(
    q: str,
    mailto: str,
    per: int,
    metrics: Any,
    *,
    apply_year_filter: bool,
) -> List[dict]:
    lo = min_publication_year()
    hi = max_publication_year()
    params: Dict[str, str] = {
        "search": q,
        "per_page": str(per),
        "select": _OPENALEX_SELECT_FIELDS,
    }
    if _valid_contact_email(mailto):
        params["mailto"] = safe_header(mailto, max_len=200)
    if apply_year_filter:
        params["filter"] = f"publication_year:{lo}-{hi}"
    api_key = os.getenv("OPENALEX_API_KEY", "").strip() or os.getenv("ORION_OPENALEX_API_KEY", "").strip()
    if api_key:
        params["api_key"] = safe_header(api_key, max_len=200)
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
    compat_select_fallback_used = False
    for attempt in range(1, max_attempts + 1):
        try:
            _openalex_acquire()
            with _httpx_client() as client:
                r = client.get(_OPENALEX_URL, params=params, headers=headers)
            last_code = r.status_code
            if last_code == 400 and not compat_select_fallback_used:
                body = (r.text or "").lower()
                if "not a valid select field" in body or "invalid query parameters" in body:
                    compat_select_fallback_used = True
                    params["select"] = _OPENALEX_SELECT_FIELDS_FALLBACK
                    params.pop("mailto", None)
                    if metrics:
                        metrics.retries["openalex"] = metrics.retries.get("openalex", 0) + 1
                        metrics.notes.append("openalex_select_compat_fallback")
                    logger.warning("OpenAlex 400 compatibility fallback triggered for query=%r", q[:120])
                    continue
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
                if api_key:
                    metrics.notes.append("openalex_api_key_used")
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


def fetch_openalex_entries(
    topic: str,
    max_results: int,
    metrics: Any = None,
    *,
    query_override: Optional[str] = None,
    apply_year_filter: bool = True,
) -> List[dict]:
    """
    OpenAlex works search: tries multiple query compressions for recall.
    Requires a mailto-style contact (or ORION_OPENALEX_ALLOW_NO_MAILTO with placeholder — not recommended).
    """
    if os.getenv("ORION_OPENALEX_ENABLED", "true").strip().lower() not in {"1", "true", "yes", "on"}:
        return []
    api_key = os.getenv("OPENALEX_API_KEY", "").strip() or os.getenv("ORION_OPENALEX_API_KEY", "").strip()
    mailto = _mailto()
    if not _valid_contact_email(mailto):
        mailto = ""
    if (not mailto or "@" not in mailto) and os.getenv(
        "ORION_OPENALEX_ALLOW_NO_MAILTO", "false"
    ).strip().lower() in {"1", "true", "yes", "on"}:
        mailto = "openalex-api-user@local"
        logger.warning("OpenAlex: ORION_OPENALEX_ALLOW_NO_MAILTO set; using placeholder mailto (set a real address).")
    if not mailto or "@" not in mailto:
        if not api_key:
            logger.warning(
                "OpenAlex disabled: set OPENALEX_API_KEY and/or ORION_OPENALEX_MAILTO, ORION_CONTACT_MAILTO, "
                "SEMANTIC_SCHOLAR_CONTACT, ORION_DEFAULT_CONTACT_EMAIL, GIT_AUTHOR_EMAIL, or EMAIL."
            )
            return []
        mailto = "orion-openalex@local"

    want = max(5, min(int(max_results), 50))
    per = min(25, max(8, want))
    queries: List[str] = []
    if query_override and str(query_override).strip():
        queries.append(str(query_override).strip())
    for candidate in openalex_search_queries(topic):
        if candidate and candidate not in queries:
            queries.append(candidate)
    if not queries:
        return []

    merged: List[dict] = []
    seen: set[str] = set()
    for q in queries:
        if len(merged) >= want:
            break
        part = _openalex_single_search(q, mailto, per, metrics, apply_year_filter=apply_year_filter)
        for row in part:
            tid = str(row.get("title") or "").strip().lower()[:220]
            if not tid or tid in seen:
                continue
            seen.add(tid)
            merged.append(row)
            if len(merged) >= want:
                break
    return merged
