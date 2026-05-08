from __future__ import annotations

import os
import time
from typing import Dict, List
from datetime import datetime

import requests


SEMANTIC_SCHOLAR_API_URL = "https://api.semanticscholar.org/graph/v1/paper/search"


def search_semantic_scholar(topic: str, limit: int = 8, offset: int = 0) -> List[dict]:
    api_key = os.getenv("SEMANTIC_SCHOLAR_API_KEY", "").strip()
    headers = {}
    if api_key:
        headers["x-api-key"] = api_key

    params = {
        "query": topic,
        "limit": max(1, min(limit, 20)),
        "offset": max(0, int(offset)),
        "fields": "title,year,citationCount,venue,url,externalIds",
    }
    retries = 3
    last_exc: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            response = requests.get(SEMANTIC_SCHOLAR_API_URL, params=params, headers=headers, timeout=(5, 20))
            if response.status_code == 429:
                if attempt < retries:
                    time.sleep(1.25 * attempt)
                    continue
                response.raise_for_status()
            response.raise_for_status()
            payload = response.json() if response.text else {}
            data = payload.get("data", []) if isinstance(payload, dict) else []
            return data if isinstance(data, list) else []
        except requests.RequestException as exc:
            last_exc = exc
            if attempt < retries:
                time.sleep(1.25 * attempt)
                continue
            raise
    if last_exc:
        raise last_exc
    return []


def build_semantic_scholar_brief(topic: str, limit: int = 5) -> str:
    try:
        papers = search_semantic_scholar(topic=topic, limit=limit)
    except Exception as exc:
        return f"Semantic Scholar API fallback: {exc}"

    if not papers:
        return "Semantic Scholar API returned no papers for the query."

    lines = ["Semantic Scholar top papers:"]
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
) -> Dict[str, List[Dict[str, str]]]:
    target = max(40, min(target_count, 70))
    current_year = datetime.utcnow().year
    min_year = current_year - max(1, year_window) + 1
    collected: List[Dict[str, str]] = []
    seen_titles = set()
    offset = 0
    page_size = 20
    max_pages = 12

    for _ in range(max_pages):
        try:
            page = search_semantic_scholar(topic=topic, limit=page_size, offset=offset)
        except Exception:
            break
        if not page:
            break

        for paper in page:
            year_value = paper.get("year")
            try:
                year_int = int(year_value) if year_value is not None else 0
            except Exception:
                year_int = 0
            if year_int < min_year:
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

    return {"references": collected}
