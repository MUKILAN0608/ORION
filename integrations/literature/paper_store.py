from __future__ import annotations

import json
import logging
import os
import sqlite3
import threading
import time
from typing import Any, Dict, List, Optional

from integrations.literature.year_policy import is_within_recency_window, parse_publication_year

logger = logging.getLogger("orion.literature.store")

_LOCK = threading.Lock()
_CONN: Optional[sqlite3.Connection] = None


def _db_path() -> str:
    base = os.getenv("ORION_LITERATURE_CACHE_DIR", "").strip()
    if not base:
        base = os.path.join(os.path.expanduser("~"), ".cache", "orion", "literature")
    os.makedirs(base, exist_ok=True)
    return os.path.join(base, "papers.db")


def _conn() -> sqlite3.Connection:
    global _CONN
    with _LOCK:
        if _CONN is None:
            _CONN = sqlite3.connect(_db_path(), check_same_thread=False)
            _CONN.execute(
                """
                CREATE TABLE IF NOT EXISTS papers (
                    dedupe_key TEXT PRIMARY KEY,
                    topic_hash TEXT,
                    title TEXT,
                    abstract TEXT,
                    doi TEXT,
                    source TEXT,
                    authors_json TEXT,
                    citation_count TEXT,
                    venue TEXT,
                    publication_type TEXT,
                    external_ids_json TEXT,
                    url TEXT,
                    retrieved REAL
                )
                """
            )
            _CONN.execute("CREATE INDEX IF NOT EXISTS idx_papers_topic ON papers(topic_hash)")
            _migrate_schema(_CONN)
            _CONN.commit()
        return _CONN


def _migrate_schema(conn: sqlite3.Connection) -> None:
    cur = conn.execute("PRAGMA table_info(papers)")
    cols = {row[1] for row in cur.fetchall()}
    if "publication_year" not in cols:
        conn.execute("ALTER TABLE papers ADD COLUMN publication_year TEXT")
    if "venue" not in cols:
        conn.execute("ALTER TABLE papers ADD COLUMN venue TEXT")
    if "publication_type" not in cols:
        conn.execute("ALTER TABLE papers ADD COLUMN publication_type TEXT")
    if "external_ids_json" not in cols:
        conn.execute("ALTER TABLE papers ADD COLUMN external_ids_json TEXT")


def upsert_papers(topic_hash: str, papers: List[Dict[str, Any]]) -> None:
    if not papers:
        return
    try:
        c = _conn()
        now = time.time()
        for p in papers:
            title = (p.get("title") or "")[:2000]
            dk = _dedupe_key(p)
            if not dk:
                continue
            pub_year = parse_publication_year(p.get("published"))
            pub_year_s = str(pub_year) if pub_year is not None else ""
            c.execute(
                """
                INSERT OR REPLACE INTO papers
                (dedupe_key, topic_hash, title, abstract, doi, source, authors_json, citation_count, venue, publication_type, external_ids_json, url, retrieved, publication_year)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    dk,
                    topic_hash,
                    title,
                    (p.get("summary") or "")[:12000],
                    (p.get("doi") or "")[:256],
                    (p.get("source") or "")[:64],
                    json.dumps(p.get("authors") or []),
                    str(p.get("citations") or ""),
                    (p.get("venue") or p.get("journal") or "")[:400],
                    (p.get("publication_type") or "")[:120],
                    json.dumps(p.get("external_ids") or {}),
                    (p.get("url") or "")[:1024],
                    now,
                    pub_year_s,
                ),
            )
        c.commit()
    except Exception as exc:
        logger.warning("paper_store upsert failed: %s", exc)


def _dedupe_key(p: Dict[str, Any]) -> str:
    doi = (p.get("doi") or "").strip().lower()
    if doi:
        return f"doi:{doi}"
    t = "".join(c for c in (p.get("title") or "").lower() if c.isalnum())[:120]
    return f"title:{t}"


def load_recent_for_topic(topic_hash: str, limit: int = 30) -> List[Dict[str, Any]]:
    try:
        c = _conn()
        cur = c.execute(
            "SELECT title, abstract, doi, source, authors_json, citation_count, venue, publication_type, external_ids_json, url, publication_year FROM papers WHERE topic_hash = ? ORDER BY retrieved DESC LIMIT ?",
            (topic_hash, limit),
        )
        rows = cur.fetchall()
        out: List[Dict[str, Any]] = []
        for title, abstract, doi, source, authors_json, cites, venue, publication_type, external_ids_json, url, publication_year in rows:
            try:
                authors = json.loads(authors_json or "[]")
            except Exception:
                authors = []
            try:
                external_ids = json.loads(external_ids_json or "{}")
            except Exception:
                external_ids = {}
            pub = str(publication_year or "").strip() or "Not specified"
            row = {
                "title": title or "Not specified",
                "summary": abstract or "Not specified",
                "published": pub,
                "authors": authors if isinstance(authors, list) else [],
                "source": source or "local_store",
                "venue": venue or "",
                "journal": venue or "",
                "publication_type": publication_type or "",
                "external_ids": external_ids if isinstance(external_ids, dict) else {},
                "url": url or "",
                "citations": cites or "0",
                "doi": doi or "",
            }
            if is_within_recency_window(row):
                out.append(row)
        return out
    except Exception as exc:
        logger.debug("paper_store load failed: %s", exc)
        return []
