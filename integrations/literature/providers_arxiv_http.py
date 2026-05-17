"""arXiv Atom API fallback when the arxiv Python client fails."""

from __future__ import annotations

import logging
import xml.etree.ElementTree as ET
from typing import Any, List

import httpx

from integrations.literature.query_util import clip_topic
from integrations.literature.year_policy import filter_entries_by_recency

logger = logging.getLogger("orion.literature.arxiv_http")

_ATOM_NS = {"atom": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}
_ARXIV_API = "https://export.arxiv.org/api/query"


def fetch_arxiv_entries_http(topic: str, max_results: int, metrics: Any = None) -> List[dict]:
    q = clip_topic(topic, max_chars=280).replace('"', "")
    per = max(1, min(int(max_results), 25))
    params = {
        "search_query": f"all:{q}",
        "start": "0",
        "max_results": str(per),
        "sortBy": "relevance",
        "sortOrder": "descending",
    }
    if metrics:
        metrics.provider_calls["arxiv_http"] = metrics.provider_calls.get("arxiv_http", 0) + 1
    try:
        with httpx.Client(timeout=httpx.Timeout(45.0, connect=15.0), follow_redirects=True) as client:
            r = client.get(_ARXIV_API, params=params)
        if r.status_code != 200:
            if metrics:
                metrics.provider_failures["arxiv"] = metrics.provider_failures.get("arxiv", 0) + 1
                metrics.bump_http_event(f"arxiv_http_{r.status_code}")
            return []
        root = ET.fromstring(r.text)
        out: List[dict] = []
        for entry in root.findall("atom:entry", _ATOM_NS):
            title_el = entry.find("atom:title", _ATOM_NS)
            summary_el = entry.find("atom:summary", _ATOM_NS)
            published_el = entry.find("atom:published", _ATOM_NS)
            id_el = entry.find("atom:id", _ATOM_NS)
            title = (title_el.text or "").strip().replace("\n", " ") if title_el is not None else ""
            summary = (summary_el.text or "").strip().replace("\n", " ") if summary_el is not None else ""
            published = "Not specified"
            if published_el is not None and published_el.text:
                published = published_el.text.strip()[:10]
            url = (id_el.text or "").strip() if id_el is not None else ""
            doi = ""
            for link in entry.findall("atom:link", _ATOM_NS):
                href = link.get("href") or ""
                if "doi.org" in href:
                    doi = href.split("doi.org/")[-1].strip()
            authors = []
            for author in entry.findall("atom:author", _ATOM_NS):
                name_el = author.find("atom:name", _ATOM_NS)
                if name_el is not None and name_el.text:
                    authors.append({"name": name_el.text.strip()})
            if not title:
                continue
            out.append(
                {
                    "title": title,
                    "summary": summary[:4000] if summary else "Not specified",
                    "published": published,
                    "authors": authors,
                    "source": "arxiv",
                    "url": url,
                    "citations": "0",
                    "doi": doi,
                }
            )
            if len(out) >= per:
                break
        filtered, dropped = filter_entries_by_recency(out)
        if dropped and metrics:
            metrics.notes.append(f"arxiv_http_year_filter_dropped={dropped}")
        if metrics and filtered:
            metrics.notes.append("arxiv_http_fallback_used")
        return filtered
    except Exception as exc:
        logger.warning("arXiv HTTP fallback failed: %s", exc)
        if metrics:
            metrics.provider_failures["arxiv"] = metrics.provider_failures.get("arxiv", 0) + 1
        return []
