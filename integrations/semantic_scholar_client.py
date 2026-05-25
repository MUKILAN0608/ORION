from __future__ import annotations

import logging
import os
import time
from datetime import datetime
from typing import Dict, List, Optional

from integrations.literature.providers_semantic_scholar import (
    search_semantic_scholar_http,
    semantic_scholar_circuit_is_open,
    s2_default_search_fields,
)
from integrations.literature.year_policy import min_publication_year, strict_literature_recency

logger = logging.getLogger("orion.semantic_scholar")


def _year_int(paper: dict) -> int:
    try:
        return int(paper.get("year")) if paper.get("year") is not None else 0
    except Exception:
        return 0


def _filter_papers_recency(papers: List[dict]) -> List[dict]:
    floor = min_publication_year()
    out: List[dict] = []
    for p in papers or []:
        if not isinstance(p, dict):
            continue
        y = _year_int(p)
        if y <= 0:
            if strict_literature_recency():
                continue
        elif y < floor:
            continue
        out.append(p)
    return out


def search_semantic_scholar(
    topic: str,
    limit: int = 8,
    offset: int = 0,
    *,
    fields: Optional[str] = None,
    query: Optional[str] = None,
) -> List[dict]:
    """Semantic Scholar paper search (httpx, HTTP/1.1, cached, globally throttled)."""
    f = fields or s2_default_search_fields()
    return search_semantic_scholar_http(topic, limit=limit, offset=offset, fields=f, query=query, metrics=None)


def search_semantic_scholar_for_literature(topic: str, limit: int = 10, offset: int = 0) -> List[dict]:
    """Single minimal-field search; no duplicate field fan-out."""
    return search_semantic_scholar_http(
        topic, limit=limit, offset=offset, fields=s2_default_search_fields(), metrics=None
    )


def build_semantic_scholar_brief(topic: str, limit: int = 5) -> str:
    try:
        fetch_n = max(limit + 6, 12)
        papers = search_semantic_scholar(topic=topic, limit=min(fetch_n, 20))
        papers = _filter_papers_recency(papers)
    except Exception as exc:
        return f"Semantic Scholar API fallback: {exc}"

    if not papers:
        return (
            "Semantic Scholar returned no papers within the configured recency window "
            f"(year >= {min_publication_year()}). Try broadening the query or increasing ORION_LITERATURE_YEAR_WINDOW."
        )

    lines = ["Semantic Scholar top papers (recency-filtered):"]
    for paper in papers[:limit]:
        title = str(paper.get("title", "Unknown"))
        year = str(paper.get("year", "Unknown"))
        cites = str(paper.get("citationCount", "0"))
        venue = str(paper.get("venue", "Unknown venue"))
        lines.append(f"- {title} ({year}) | citations: {cites} | venue: {venue}")
    return "\n".join(lines)


def get_semantic_scholar_evidence(topic: str, limit: int = 8) -> Dict[str, List[Dict[str, str]]]:
    try:
        papers = search_semantic_scholar(topic=topic, limit=limit)
    except Exception:
        return {"references": []}
    papers = _filter_papers_recency(papers)
    refs: List[Dict[str, str]] = []
    for paper in papers:
        refs.append(
            {
                "title": str(paper.get("title", "Unknown")),
                "year": str(paper.get("year", "Unknown")),
                "venue": str(paper.get("venue", "Unknown venue")),
                "citations": str(paper.get("citationCount", "0")),
                "url": str(paper.get("url", "")),
            }
        )
    return {"references": refs}


def get_recent_semantic_scholar_evidence(
    topic: str,
    target_count: int = 50,
    year_window: int = 5,
    *,
    start_offset: int = 0,
) -> Dict[str, List[Dict[str, str]]]:
    target = max(5, min(int(target_count), 70))
    current_year = datetime.utcnow().year
    window = max(1, int(os.getenv("ORION_LITERATURE_YEAR_WINDOW", str(year_window))))
    min_year = current_year - window
    collected: List[Dict[str, str]] = []
    seen_titles = set()
    offset = max(0, int(start_offset))
    page_size = 20
    try:
        from config.pipeline_performance import (
            semantic_scholar_max_pages,
            semantic_scholar_page_gap_seconds,
        )

        max_pages = semantic_scholar_max_pages()
        page_gap = semantic_scholar_page_gap_seconds()
    except ImportError:
        max_pages = max(1, min(int(os.getenv("ORION_S2_MAX_PAGES", "4")), 12))
        page_gap = float(os.getenv("ORION_S2_PAGE_GAP_SECONDS", "0.6"))

    for _ in range(max_pages):
        try:
            page = search_semantic_scholar(topic=topic, limit=page_size, offset=offset)
        except Exception:
            break
        if not page:
            if semantic_scholar_circuit_is_open():
                break
            break

        for paper in page:
            year_value = paper.get("year")
            try:
                year_int = int(year_value) if year_value is not None else 0
            except Exception:
                year_int = 0
            if year_int <= 0 and strict_literature_recency():
                continue
            if year_int > 0 and year_int < min_year:
                continue
            title = str(paper.get("title", "Unknown")).strip()
            if not title or title in seen_titles:
                continue
            seen_titles.add(title)
            collected.append(
                {
                    "title": title,
                    "year": str(year_int if year_int > 0 else "Unknown"),
                    "venue": str(paper.get("venue", "Unknown venue")),
                    "citations": str(paper.get("citationCount", "0")),
                    "url": str(paper.get("url", "")),
                }
            )
            if len(collected) >= target:
                break
        if len(collected) >= target:
            break
        offset += page_size
        if page_gap > 0:
            time.sleep(max(0.05, page_gap))

    if len(collected) < 5 and not semantic_scholar_circuit_is_open():
        relaxed = get_semantic_scholar_evidence(topic=topic, limit=min(25, target))
        for ref in relaxed.get("references", []):
            title = str(ref.get("title", "Unknown")).strip()
            if not title or title in seen_titles:
                continue
            try:
                yi = int(str(ref.get("year", "0") or "0"))
            except Exception:
                yi = 0
            if yi <= 0 and strict_literature_recency():
                continue
            if yi > 0 and yi < min_year:
                continue
            seen_titles.add(title)
            collected.append(ref)
            if len(collected) >= target:
                break

    return {"references": collected}
