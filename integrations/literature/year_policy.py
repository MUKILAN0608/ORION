from __future__ import annotations

import os
import re
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple


def literature_year_window() -> int:
    """Rolling window length in calendar years (inclusive floor: year >= current_year - window)."""
    return max(1, min(20, int(os.getenv("ORION_LITERATURE_YEAR_WINDOW", "5"))))


def current_publication_year() -> int:
    return int(datetime.utcnow().year)


def min_publication_year() -> int:
    """Publication year must be >= this value (per ORION policy: Current Year - window)."""
    return current_publication_year() - literature_year_window()


def max_publication_year() -> int:
    return current_publication_year()


def parse_publication_year(value: object) -> Optional[int]:
    if value is None:
        return None
    if isinstance(value, int):
        return value if 1000 <= value <= 9999 else None
    s = str(value).strip()
    if not s or s.lower() in {"not specified", "unknown", "n/a"}:
        return None
    m = re.match(r"^(\d{4})", s)
    if not m:
        return None
    y = int(m.group(1))
    return y if 1000 <= y <= 9999 else None


def entry_publication_year(entry: Dict[str, Any]) -> Optional[int]:
    y = parse_publication_year(entry.get("published"))
    if y is not None:
        return y
    return parse_publication_year(entry.get("year"))


def is_within_recency_window(entry: Dict[str, Any], *, min_year: Optional[int] = None) -> bool:
    floor = min_publication_year() if min_year is None else min_year
    y = entry_publication_year(entry)
    if y is None:
        # Unknown year: excluded from strict recent bundle (prevents silent old-paper leakage).
        return False
    return y >= floor and y <= max_publication_year()


def filter_entries_by_recency(
    entries: List[dict],
    *,
    min_year: Optional[int] = None,
    allow_unknown_year: bool = False,
    max_unknown_year_rows: int = 0,
) -> Tuple[List[dict], int]:
    """Returns (kept, dropped_count). When allow_unknown_year, rows with no parseable year may be kept (capped)."""
    floor = min_publication_year() if min_year is None else int(min_year)
    kept: List[dict] = []
    dropped = 0
    unknown_kept = 0
    cap_unknown = max(0, int(max_unknown_year_rows))
    for e in entries or []:
        if not isinstance(e, dict):
            continue
        y = entry_publication_year(e)
        if y is None:
            if allow_unknown_year and cap_unknown > 0 and unknown_kept < cap_unknown:
                kept.append(e)
                unknown_kept += 1
            else:
                dropped += 1
            continue
        if is_within_recency_window(e, min_year=floor):
            kept.append(e)
        else:
            dropped += 1
    return kept, dropped


def openalex_year_filter_param() -> str:
    """OpenAlex filter string for publication_year range."""
    lo = min_publication_year()
    hi = max_publication_year()
    return f"publication_year:{lo}-{hi}"
