"""JSON-safe API payload trimming for vNext responses."""

from __future__ import annotations

import json
import math
import os
import re
from typing import Any, Dict, Iterable, List


def json_default(value: Any) -> Any:
    if isinstance(value, float):
        if not math.isfinite(value):
            return 0.0
    return str(value)


def json_safe(obj: Any) -> Any:
    return json.loads(json.dumps(obj, default=json_default, ensure_ascii=True, allow_nan=False))


_FORBIDDEN_REPORT_TERMS = (
    "governance",
    "suppression",
    "rollback",
    "middleware",
    "orchestration diagnostics",
    "validator trace",
    "execution halted",
    "synthesis blocked",
)

_DOMAIN_IMMUTABILITY_STRIP_KEYS = frozenset(
    {
        "secondary_domain",
        "hybrid_domain",
        "hybrid_domains",
        "multi_domain",
        "multi_domain_blend",
        "blended_domains",
        "infrastructure_domain",
        "model_family_route",
        "ai_model_family",
        "orchestration_domain",
        "telemetry_domain",
    }
)

_DOMAIN_IMMUTABILITY_ALLOWED = frozenset(
    {
        "canonical_family",
        "primary_domain",
        "scientific_domain",
        "subdomain",
        "subdomain_profile",
        "application_domain",
        "routing_confidence",
        "routing_rationale",
        "ambiguity_flag",
        "ambiguity_reason",
        "exact_keyword_hits",
        "blocked_families",
        "query_variants",
        "top_family_candidates",
    }
)


def _strip_keys(obj: Dict[str, Any], keys: Iterable[str]) -> Dict[str, Any]:
    out = dict(obj)
    for key in keys:
        out.pop(key, None)
    return out


def sanitize_domain_immutability_payload(result: Dict[str, Any]) -> Dict[str, Any]:
    """Remove hybrid/secondary/multi-domain fields from API responses."""
    if not result:
        return result
    out = dict(result)

    for key in ("domain_intelligence", "domain_intelligence_lock", "domain_testing_contract"):
        block = out.get(key)
        if not isinstance(block, dict):
            continue
        cleaned = _strip_keys(block, _DOMAIN_IMMUTABILITY_STRIP_KEYS)
        if key == "domain_intelligence":
            extra = {k: v for k, v in cleaned.items() if k in _DOMAIN_IMMUTABILITY_ALLOWED}
            if "primary_domain" not in extra and cleaned.get("scientific_domain"):
                extra["primary_domain"] = cleaned.get("scientific_domain")
            if "subdomain" not in extra and cleaned.get("subdomain_profile"):
                extra["subdomain"] = cleaned.get("subdomain_profile")
            out[key] = extra
        else:
            out[key] = _strip_keys(cleaned, _DOMAIN_IMMUTABILITY_STRIP_KEYS)

    lock = out.get("domain_immutability_lock")
    if isinstance(lock, dict):
        out["domain_immutability_lock"] = _strip_keys(lock, _DOMAIN_IMMUTABILITY_STRIP_KEYS)

    routed = out.get("routed_domain_agents")
    if isinstance(routed, list) and len(routed) > 1:
        out["routed_domain_agents"] = routed[:1]

    selected = out.get("selected_domains")
    if isinstance(selected, list) and len(selected) > 1:
        out["selected_domains"] = selected[:1]

    return out


def scrub_visible_orchestration_leakage(result: Dict[str, Any]) -> Dict[str, Any]:
    """Strip validator/governance leakage from user-visible narrative fields."""
    if not result:
        return result
    out = dict(result)
    try:
        from report.publication_style import apply_publication_naturalization
    except Exception:
        apply_publication_naturalization = None  # type: ignore
    topic = str(out.get("topic") or "")
    for key in ("final_report", "research_proposal_markdown", "formatted_report", "structured_synthesis"):
        text = str(out.get(key) or "").strip()
        if not text:
            continue
        cleaned = text
        if apply_publication_naturalization is not None:
            try:
                cleaned = apply_publication_naturalization(cleaned, topic)
            except Exception:
                pass
        lines: List[str] = []
        for line in cleaned.splitlines():
            ll = line.lower()
            if any(term in ll for term in _FORBIDDEN_REPORT_TERMS):
                continue
            lines.append(line)
        cleaned = re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()
        out[key] = cleaned
    warns = list(out.get("research_pipeline_warnings") or [])
    if warns:
        out["research_pipeline_warnings"] = [
            str(w)
            for w in warns
            if not any(term in str(w).lower() for term in _FORBIDDEN_REPORT_TERMS)
        ][:24]
    return out


def trim_api_payload(result: Dict[str, Any]) -> Dict[str, Any]:
    if not result or os.getenv("ORION_API_TRIM_RESPONSE", "true").lower() not in {
        "1",
        "true",
        "yes",
        "on",
    }:
        return result
    out = dict(result)
    max_refs = int(os.getenv("ORION_API_MAX_RANKED_REFS", "60"))
    refs = list(out.get("ranked_references") or out.get("literature_references") or [])
    if max_refs > 0 and len(refs) > max_refs:
        out["ranked_references"] = refs[:max_refs]
        out["literature_references"] = refs[:max_refs]
    max_chars = int(os.getenv("ORION_API_MAX_FIELD_CHARS", "80000"))
    for key, val in list(out.items()):
        if isinstance(val, str) and len(val) > max_chars:
            out[key] = val[: max_chars - 40] + "\n\n...(truncated for API response)..."
    return out
