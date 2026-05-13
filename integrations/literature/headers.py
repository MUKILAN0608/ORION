from __future__ import annotations

import os
import re
from typing import Dict, Mapping

_ASCII_CTRL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")


def safe_header(value: str, max_len: int = 512) -> str:
    """
    Sanitize a single HTTP header value for latin-1 safe transport.
    Strips non-ASCII, control chars, and truncates.
    """
    if value is None:
        return ""
    s = str(value).replace("\r", " ").replace("\n", " ")
    s = _ASCII_CTRL.sub("", s)
    s = s.encode("ascii", "replace").decode("ascii").strip()
    if len(s) > max_len:
        s = s[: max_len - 3] + "..."
    return s


def safe_headers(headers: Mapping[str, str]) -> Dict[str, str]:
    """Apply safe_header to all string values."""
    out: Dict[str, str] = {}
    for k, v in headers.items():
        if v is None:
            continue
        key = safe_header(str(k), max_len=128)
        if not key:
            continue
        out[key] = safe_header(str(v))
    return out


def build_semantic_scholar_headers(*, omit_api_key: bool = False) -> Dict[str, str]:
    """
    ASCII-only headers for Semantic Scholar (cloud / WAF safe).
    Prefer a real contact email in User-Agent when available.
    Include x-api-key when SEMANTIC_SCHOLAR_API_KEY is set unless omit_api_key=True
    (used when an invalid/revoked key yields HTTP 403 and the public tier should be tried).
    """
    api_key = os.getenv("SEMANTIC_SCHOLAR_API_KEY", "").strip()
    contact = (
        os.getenv("SEMANTIC_SCHOLAR_CONTACT", "").strip()
        or os.getenv("ORION_CONTACT_MAILTO", "").replace("mailto:", "").strip()
        or os.getenv("ORION_OPENALEX_MAILTO", "").replace("mailto:", "").strip()
        or os.getenv("ORION_S2_CONTACT_EMAIL", "").strip()
    )
    ua = os.getenv("ORION_HTTP_USER_AGENT", "").strip()
    if not ua:
        if contact and "@" in contact:
            ua = f"ORION-Research-Agent/1.0 (mailto:{contact})"
        else:
            ua = (
                "ORION-Research-Agent/1.0 "
                "(https://www.semanticscholar.org/product/api literature retrieval)"
            )
    ua = safe_header(ua, max_len=400)
    h: Dict[str, str] = {
        "User-Agent": ua,
        "Accept": "application/json",
        "Accept-Encoding": "gzip, deflate",
        "Connection": "keep-alive",
    }
    if api_key and not omit_api_key:
        h["x-api-key"] = safe_header(api_key, max_len=200)
    return safe_headers(h)

