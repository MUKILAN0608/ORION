"""Load project .env once so literature providers always see API keys."""

from __future__ import annotations

import os
from pathlib import Path

_LOADED = False


def load_literature_env() -> None:
    global _LOADED
    if _LOADED:
        return
    try:
        from dotenv import load_dotenv

        root = Path(__file__).resolve().parents[2]
        env_path = root / ".env"
        if env_path.is_file():
            load_dotenv(env_path, override=False)
        else:
            load_dotenv(override=False)
    except Exception:
        pass
    _LOADED = True


def _mask_key(value: str) -> str:
    v = (value or "").strip()
    if not v:
        return ""
    if len(v) <= 8:
        return "***"
    return f"{v[:4]}…{v[-4:]}"


def literature_provider_key_status() -> dict[str, dict[str, str]]:
    """Non-secret status for logs/UI — confirms which keys are loaded."""
    load_literature_env()
    specs = {
        "openalex": ("OPENALEX_API_KEY", "ORION_OPENALEX_API_KEY"),
        "core": ("CORE_API_KEY", "ORION_CORE_API_KEY"),
        "springer": ("SPRINGER_NATURE_API_KEY", "ORION_SPRINGER_API_KEY"),
        "serpapi": ("SERPAPI_API_KEY", "SERP_API_KEY", "ORION_SERPAPI_API_KEY"),
        "semantic_scholar": ("SEMANTIC_SCHOLAR_API_KEY",),
    }
    out: dict[str, dict[str, str]] = {}
    for name, env_names in specs.items():
        raw = ""
        for en in env_names:
            raw = os.getenv(en, "").strip()
            if raw:
                break
        out[name] = {
            "configured": bool(raw),
            "key_hint": _mask_key(raw) if raw else "",
            "env_var": next((e for e in env_names if os.getenv(e, "").strip()), env_names[0]),
        }
    out["arxiv"] = {"configured": True, "key_hint": "n/a", "env_var": "(public API, no key)"}
    return out
