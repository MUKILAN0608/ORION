"""
IEEE-style REFERENCES section from ranked literature (no hallucinated papers).
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional


def _authors_ieee(ref: Dict[str, Any]) -> str:
    authors = ref.get("authors") or []
    if isinstance(authors, str):
        return authors.strip() or "Unknown"
    names: List[str] = []
    for a in authors[:6]:
        if isinstance(a, dict):
            n = a.get("name") or ""
        else:
            n = str(a)
        if n:
            names.append(str(n).strip())
    if not names:
        return "Unknown"
    if len(names) > 3:
        return ", ".join(names[:3]) + ", et al."
    return ", ".join(names)


def _year(ref: Dict[str, Any]) -> str:
    for key in ("year", "published", "publication_year"):
        val = ref.get(key)
        if val:
            m = re.search(r"(19|20)\d{2}", str(val))
            if m:
                return m.group(0)
    return "n.d."


def _venue(ref: Dict[str, Any]) -> str:
    for key in ("venue", "journal", "source", "publisher"):
        v = str(ref.get(key) or "").strip()
        if v and v.lower() not in {"unknown", "not specified"}:
            return v
    return ""


def _link(ref: Dict[str, Any]) -> str:
    for key in ("doi", "url", "arxiv_id", "external_ids"):
        val = ref.get(key)
        if isinstance(val, str) and val.strip():
            if val.startswith("http"):
                return val.strip()
            if "arxiv" in val.lower() or re.match(r"^\d+\.\d+", val):
                return f"https://arxiv.org/abs/{val.replace('arXiv:', '').strip()}"
            if not val.startswith("10."):
                continue
            return f"https://doi.org/{val.strip()}"
        if isinstance(val, dict):
            doi = val.get("DOI") or val.get("doi")
            if doi:
                return f"https://doi.org/{doi}"
    url = ref.get("url")
    return str(url).strip() if url else ""


def _benchmark_note(ref: Dict[str, Any]) -> str:
    metrics = ref.get("reported_metrics") or ref.get("cluster_metrics") or []
    datasets = ref.get("mentioned_datasets") or ref.get("cluster_datasets") or []
    parts: List[str] = []
    if datasets:
        parts.append(f"datasets: {', '.join(str(d) for d in datasets[:3])}")
    if metrics:
        parts.append(f"metrics: {', '.join(str(m) for m in metrics[:4])}")
    meth = ref.get("methodology_family") or ref.get("methodology")
    if meth:
        parts.append(f"methodology: {str(meth)[:60]}")
    return "; ".join(parts)


def build_ieee_references_section(
    ranked_refs: Optional[List[Dict[str, Any]]],
    *,
    max_refs: int = 60,
    title: str = "REFERENCES",
) -> str:
    refs = list(ranked_refs or [])[: max(1, max_refs)]
    if not refs:
        return f"\n\n# {title}\n\n_No ranked references available for this run._\n"
    lines = [f"\n\n# {title}\n"]
    for i, ref in enumerate(refs, start=1):
        if not isinstance(ref, dict):
            continue
        auth = _authors_ieee(ref)
        t = str(ref.get("title") or "Untitled").strip().rstrip(".")
        venue = _venue(ref)
        year = _year(ref)
        link = _link(ref)
        bench = _benchmark_note(ref)
        cite = f"[{i}] {auth}, \"{t},\""
        if venue:
            cite += f" *{venue}*,"
        cite += f" {year}."
        if link:
            cite += f" [{link}]({link})"
        if bench:
            cite += f" — _{bench}_"
        lines.append(cite)
    lines.append("")
    return "\n".join(lines)


def append_references_if_missing(
    report_text: str,
    ranked_refs: Optional[List[Dict[str, Any]]],
) -> str:
    body = (report_text or "").strip()
    upper = body.upper()
    if "# REFERENCES" in upper or "## REFERENCES" in upper:
        return body
    return body + build_ieee_references_section(ranked_refs)
