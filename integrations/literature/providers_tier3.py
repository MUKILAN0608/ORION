from __future__ import annotations

import logging
import os
from typing import Any, Dict, List

import httpx

from integrations.literature.headers import safe_headers
from integrations.literature.query_util import clip_topic
from integrations.literature.year_policy import filter_entries_by_recency

logger = logging.getLogger("orion.literature.tier3")

_UA = safe_headers(
    {
        "User-Agent": os.getenv("ORION_TIER3_HTTP_USER_AGENT", "ORION-Literature/1.0 (tier3; mailto:orion@local)"),
        "Accept": "application/json",
    }
)


def _client() -> httpx.Client:
    return httpx.Client(timeout=httpx.Timeout(20.0, connect=8.0), follow_redirects=True, headers=_UA)


def fetch_crossref(topic: str, limit: int, metrics: Any) -> List[dict]:
    q = clip_topic(topic, max_chars=200)
    url = "https://api.crossref.org/works"
    params = {"query": q, "rows": max(1, min(limit, 10))}
    if metrics:
        metrics.provider_calls["crossref"] = metrics.provider_calls.get("crossref", 0) + 1
    try:
        with _client() as c:
            r = c.get(url, params=params)
            if r.status_code != 200:
                return []
            data = r.json()
            items = (data.get("message") or {}).get("items") or []
            out: List[dict] = []
            for it in items:
                if not isinstance(it, dict):
                    continue
                title_list = it.get("title") or []
                title = title_list[0] if title_list else "Not specified"
                issued = it.get("issued", {}).get("date-parts", [[]])[0]
                year = str(issued[0]) if issued and issued[0] else "Not specified"
                doi = str(it.get("DOI") or "").strip()
                out.append(
                    {
                        "title": str(title),
                        "summary": "Crossref metadata-only; open DOI for abstract when available.",
                        "published": year,
                        "authors": [],
                        "source": "crossref",
                        "url": f"https://doi.org/{doi}" if doi else "",
                        "citations": "0",
                        "doi": doi,
                    }
                )
            return out
    except Exception as exc:
        logger.debug("crossref: %s", exc)
        return []


def fetch_europepmc(topic: str, limit: int, metrics: Any) -> List[dict]:
    q = clip_topic(topic, max_chars=200)
    url = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
    params = {"query": q, "format": "json", "pageSize": max(1, min(limit, 10)), "resultType": "core"}
    if metrics:
        metrics.provider_calls["europepmc"] = metrics.provider_calls.get("europepmc", 0) + 1
    try:
        with _client() as c:
            r = c.get(url, params=params)
            if r.status_code != 200:
                return []
            payload = r.json()
            hits = (payload.get("resultList") or {}).get("result") or []
            out: List[dict] = []
            for h in hits:
                if not isinstance(h, dict):
                    continue
                title = str(h.get("title") or "Not specified")
                year = str(h.get("pubYear") or "Not specified")
                doi = str(h.get("doi") or "").strip()
                abstract = (h.get("abstractText") or "").strip()[:4000] or "Not specified"
                out.append(
                    {
                        "title": title,
                        "summary": abstract,
                        "published": year,
                        "authors": [],
                        "source": "europepmc",
                        "url": str(h.get("pmcid") or h.get("doi") or ""),
                        "citations": "0",
                        "doi": doi,
                    }
                )
            return out
    except Exception as exc:
        logger.debug("europepmc: %s", exc)
        return []


def fetch_pubmed(topic: str, limit: int, metrics: Any) -> List[dict]:
    email = os.getenv("ORION_PUBMED_EMAIL", os.getenv("SEMANTIC_SCHOLAR_CONTACT", "")).strip()
    if not email or "@" not in email:
        return []
    q = clip_topic(topic, max_chars=200)
    base = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
    if metrics:
        metrics.provider_calls["pubmed"] = metrics.provider_calls.get("pubmed", 0) + 1
    try:
        with _client() as c:
            es = c.get(
                f"{base}/esearch.fcgi",
                params={"db": "pubmed", "term": q, "retmax": max(1, min(limit, 10)), "retmode": "json", "email": email},
            )
            if es.status_code != 200:
                return []
            id_list = es.json().get("esearchresult", {}).get("idlist") or []
            if not id_list:
                return []
            sm = c.get(
                f"{base}/esummary.fcgi",
                params={"db": "pubmed", "id": ",".join(id_list), "retmode": "json", "email": email},
            )
            if sm.status_code != 200:
                return []
            result = sm.json().get("result") or {}
            out: List[dict] = []
            for pmid in id_list:
                rec = result.get(pmid) or {}
                title = str(rec.get("title") or "Not specified")
                year = str(rec.get("pubdate", "Not specified"))[:4] if rec.get("pubdate") else "Not specified"
                out.append(
                    {
                        "title": title,
                        "summary": "PubMed esummary metadata; fetch PMID page for abstract.",
                        "published": year,
                        "authors": [],
                        "source": "pubmed",
                        "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
                        "citations": "0",
                        "doi": "",
                    }
                )
            return out
    except Exception as exc:
        logger.debug("pubmed: %s", exc)
        return []


def fetch_tier3_all(topic: str, limit_each: int, metrics: Any) -> List[dict]:
    merged: List[dict] = []
    merged.extend(fetch_crossref(topic, limit_each, metrics))
    merged.extend(fetch_europepmc(topic, limit_each, metrics))
    merged.extend(fetch_pubmed(topic, limit_each, metrics))
    filtered, dropped = filter_entries_by_recency(merged)
    if dropped and metrics:
        metrics.notes.append(f"tier3_year_filter_dropped={dropped}")
    return filtered
