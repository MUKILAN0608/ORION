"""
ORION X — Deep LLM paper review (Gemini).

Independent reviewer-grade critique per paper + optional corpus synthesis.
Falls back to heuristic paper_review when API is unavailable or response invalid.
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any, Dict, List, Optional, Sequence, Tuple

logger = logging.getLogger("orion.deep_llm_review")

_REVIEW_JSON_KEYS = (
    "scientific_contribution",
    "core_methodology",
    "novelty",
    "strengths",
    "limitations",
    "deployment_weaknesses",
    "benchmark_weaknesses",
    "ood_weaknesses",
    "scalability_weaknesses",
    "reproducibility_risks",
    "future_extensions",
)

_LIST_KEYS = frozenset(
    {
        "strengths",
        "limitations",
        "deployment_weaknesses",
        "benchmark_weaknesses",
        "ood_weaknesses",
        "scalability_weaknesses",
        "reproducibility_risks",
        "future_extensions",
    }
)


def deep_llm_review_enabled() -> bool:
    if os.getenv("ORION_DEEP_LLM_REVIEW", "true").strip().lower() in {"0", "false", "no", "off"}:
        return False
    if not os.getenv("GEMINI_API_KEY", "").strip():
        return False
    try:
        from config.orion_x_power_tier_engine import power_tier_enabled

        return power_tier_enabled()
    except ImportError:
        return True


def deep_llm_max_papers() -> int:
    return max(1, min(32, int(os.getenv("ORION_DEEP_LLM_MAX_PAPERS", "16"))))


def deep_llm_max_workers() -> int:
    return max(1, min(8, int(os.getenv("ORION_DEEP_LLM_MAX_WORKERS", "4"))))


def deep_llm_model_name() -> str:
    return (
        os.getenv("ORION_DEEP_LLM_MODEL", "").strip()
        or os.getenv("GEMINI_DEEP_REVIEW_MODEL", "").strip()
        or os.getenv("GEMINI_MODEL", "gemini-2.0-flash").strip()
        or "gemini-2.0-flash"
    )


def deep_llm_corpus_synthesis_enabled() -> bool:
    return os.getenv("ORION_DEEP_LLM_CORPUS_SYNTHESIS", "true").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def _parse_json_object(raw: str) -> Dict[str, Any]:
    text = str(raw or "").strip()
    if not text or text.startswith("[ORION Gemini fallback"):
        return {}
    fence = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.S)
    if fence:
        text = fence.group(1)
    start = text.find("{")
    end = text.rfind("}")
    if start >= 0 and end > start:
        text = text[start : end + 1]
    try:
        payload = json.loads(text)
        return payload if isinstance(payload, dict) else {}
    except json.JSONDecodeError:
        return {}


def _abstract_text(ref: Dict[str, Any]) -> str:
    for key in ("abstract", "summary", "snippet", "literature_depth_summary", "description"):
        raw = str(ref.get(key) or "").strip()
        if len(raw) >= 40:
            return raw[:4000]
    return str(ref.get("title") or "")[:500]


def _list_field(raw: Any, *, limit: int = 3, max_len: int = 240) -> List[str]:
    if isinstance(raw, list):
        items = [re.sub(r"\s+", " ", str(x)).strip() for x in raw if str(x).strip()]
    elif isinstance(raw, str) and raw.strip():
        items = [re.sub(r"\s+", " ", raw).strip()]
    else:
        items = []
    out: List[str] = []
    for item in items[:limit]:
        if len(item) > max_len:
            item = item[: max_len - 3].rstrip() + "..."
        if item:
            out.append(item)
    return out


def _str_field(raw: Any, *, max_len: int = 280) -> str:
    text = re.sub(r"\s+", " ", str(raw or "")).strip()
    if len(text) > max_len:
        text = text[: max_len - 3].rstrip() + "..."
    return text


def _is_forbidden_review_text(text: str) -> bool:
    try:
        from orion_literature_cognition import is_forbidden_literature_text

        if is_forbidden_literature_text(text):
            return True
    except ImportError:
        pass
    try:
        from config.orion_x_final_governance_contract import is_forbidden_methodology_name

        return is_forbidden_methodology_name(text)
    except ImportError:
        return False


def normalize_llm_review_payload(
    parsed: Dict[str, Any],
    ref: Dict[str, Any],
    *,
    topic: str = "",
) -> Optional[Dict[str, Any]]:
    """Map Gemini JSON → Final Governance paper_review contract."""
    if not parsed:
        return None

    title = _str_field(ref.get("title") or parsed.get("title"), max_len=140)
    out: Dict[str, Any] = {"title": title or "Untitled"}

    for key in _REVIEW_JSON_KEYS:
        raw = parsed.get(key)
        if key in _LIST_KEYS:
            out[key] = _list_field(raw, limit=3)
        else:
            out[key] = _str_field(raw, max_len=300 if key == "scientific_contribution" else 240)

    if not out.get("core_methodology") or _is_forbidden_review_text(str(out.get("core_methodology"))):
        try:
            from orion_literature_cognition import extract_methodology_identity

            out["core_methodology"] = extract_methodology_identity(ref, topic)
        except ImportError:
            pass

    if not any(out.get(k) for k in ("scientific_contribution", "novelty", "limitations")):
        return None

    for key in _LIST_KEYS:
        out[key] = [x for x in out.get(key) or [] if x and not _is_forbidden_review_text(x)]

    out["review_source"] = "gemini_deep"
    out["review_confidence"] = round(
        min(
            1.0,
            0.35
            + 0.15 * bool(out.get("scientific_contribution"))
            + 0.15 * bool(out.get("core_methodology"))
            + 0.1 * bool(out.get("limitations"))
            + 0.1 * bool(out.get("benchmark_weaknesses"))
            + 0.15 * min(3, len(out.get("strengths") or [])),
        ),
        3,
    )
    return out


def _governance_prompt_block(bundle: Optional[Dict[str, Any]] = None) -> str:
    blocks: List[str] = []
    try:
        from config.orion_x_critical_domain_firewall import firewall_prompt_block

        blocks.append(firewall_prompt_block(bundle))
    except ImportError:
        pass
    try:
        from config.orion_x_final_governance_contract import governance_prompt_block

        blocks.append(governance_prompt_block())
    except ImportError:
        blocks.append(
            "Domain is absolute. Match operational ecosystem not AI architecture. "
            "No generic buzzwords (Operational Modeling, Forecasting Intelligence)."
        )
    return " ".join(blocks)


def _physics_block(physics: Optional[Dict[str, Any]]) -> str:
    if not physics:
        return ""
    lines = []
    for key in (
        "core_objects",
        "core_processes",
        "core_failures",
        "core_kpis",
        "core_deployment_environment",
    ):
        val = physics.get(key)
        if isinstance(val, list) and val:
            lines.append(f"{key}: {'; '.join(str(v) for v in val[:4])}")
        elif val:
            lines.append(f"{key}: {val}")
    return "\n".join(lines)


def build_single_paper_review_prompt(
    ref: Dict[str, Any],
    topic: str,
    *,
    profile: str = "",
    physics: Optional[Dict[str, Any]] = None,
) -> str:
    title = str(ref.get("title") or "Untitled")
    abstract = _abstract_text(ref)
    year = ref.get("year") or ref.get("published") or ""
    venue = ref.get("venue") or ref.get("journal") or ""
    metrics = ", ".join(str(m) for m in list(ref.get("reported_metrics") or [])[:6])

    fw_bundle = None
    try:
        from config.orion_x_critical_domain_firewall import build_firewall_bundle

        fw_bundle = build_firewall_bundle({"topic": topic, "domain_intelligence": {}, "domain_immutability_lock": {"immutability_profile": profile}})
        fw_bundle["topic"] = topic
    except ImportError:
        pass

    return f"""You are a senior domain-native peer reviewer. Analyze ONE paper independently.

{_governance_prompt_block(fw_bundle)}

MISSION TOPIC: {topic[:500]}
DOMAIN PROFILE: {profile or "general"}
DOMAIN PHYSICS:
{_physics_block(physics) or "(derive from topic operational context)"}

PAPER METADATA:
Title: {title}
Year: {year}
Venue: {venue}
Reported metrics: {metrics or "not listed"}

ABSTRACT / TEXT:
{abstract}

TASK:
Return ONLY valid JSON (no markdown prose) with these keys:
- scientific_contribution (string, what operational/scientific bottleneck this paper addresses)
- core_methodology (string, method name from abstract/methods — NOT title buzzwords; forbidden: Operational Modeling, Forecasting Intelligence, Coordination Framework)
- novelty (string, what is genuinely new vs prior work in THIS operational ecosystem)
- strengths (array of 1-3 strings, evidence-specific)
- limitations (array of 1-3 strings, unique to this paper — do NOT reuse phrasing from other papers)
- deployment_weaknesses (array of 1-2 strings)
- benchmark_weaknesses (array of 1-2 strings)
- ood_weaknesses (array of 1-2 strings, distribution shift / synthetic eval gaps)
- scalability_weaknesses (array of 1-2 strings)
- reproducibility_risks (array of 1-2 strings)
- future_extensions (array of 1-2 strings)

Rules:
- Trace claims to the abstract; if not evidenced, say "Not evidenced in abstract".
- Do NOT mention Kubernetes, telemetry orchestration, or generic multimodal fusion unless the paper does.
- Methodology name must sound like a real scientific method (e.g. "Graph Neural Traffic Prediction", "Vision Transformer Segmentation").
"""


def _generation_config() -> Dict[str, Any]:
    return {
        "temperature": float(os.getenv("ORION_DEEP_LLM_TEMPERATURE", "0.18")),
        "top_p": 0.85,
        "max_output_tokens": int(os.getenv("ORION_DEEP_LLM_MAX_OUTPUT_TOKENS", "1024")),
    }


def gemini_review_single_paper(
    ref: Dict[str, Any],
    topic: str,
    ctx: Optional[Dict[str, Any]] = None,
) -> Tuple[Dict[str, Any], Optional[Dict[str, Any]]]:
    """Returns (updated_ref, error_or_none)."""
    ctx = ctx or {}
    profile = str(ctx.get("profile") or "general")
    physics = ctx.get("physics") if isinstance(ctx.get("physics"), dict) else None

    cache: Dict[str, Dict[str, Any]] = ctx.setdefault("_deep_llm_cache", {})
    cache_key = hashlib.sha256(
        f"{topic}|{ref.get('title')}|{_abstract_text(ref)[:400]}".encode()
    ).hexdigest()[:24]
    if cache_key in cache:
        return {**ref, "paper_review": cache[cache_key]}, None

    try:
        from gemini_client import ask_gemini

        raw = ask_gemini(
            prompt=build_single_paper_review_prompt(ref, topic, profile=profile, physics=physics),
            generation_config=_generation_config(),
            model_name=deep_llm_model_name(),
        )
    except Exception as exc:
        logger.warning("deep_llm_review failed title=%s err=%s", str(ref.get("title"))[:60], exc)
        return ref, str(exc)[:200]

    parsed = _parse_json_object(raw)
    review = normalize_llm_review_payload(parsed, ref, topic=topic)
    if not review:
        return ref, "invalid_or_empty_review_json"

    cache[cache_key] = review
    out = dict(ref)
    out["paper_review"] = review
    out["paper_review_llm"] = True
    out["deep_review_source"] = "gemini_deep"
    if review.get("core_methodology"):
        out["methodology_family"] = review["core_methodology"]
    if review.get("scientific_contribution"):
        out["scientific_contribution"] = review["scientific_contribution"]
    if review.get("limitations"):
        out["limitations"] = review["limitations"]
    if review.get("novelty"):
        out["novelty_role"] = review["novelty"]
    return out, None


def _heuristic_review(ref: Dict[str, Any], topic: str, ctx: Dict[str, Any]) -> Dict[str, Any]:
    try:
        from orion_literature_cognition import build_paper_review_record

        return build_paper_review_record(
            ref,
            topic,
            ctx,
            cluster_names=list(ctx.get("cluster_names") or []),
        )
    except ImportError:
        return {}


def enrich_references_deep_llm(
    refs: Sequence[Dict[str, Any]],
    topic: str,
    ctx: Optional[Dict[str, Any]] = None,
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """
    Deep Gemini review for top-N papers by operational_ecosystem_score.
    Returns (enriched_refs, telemetry).
    """
    ctx = dict(ctx or {})
    if not deep_llm_review_enabled():
        return list(refs), {"enabled": False, "reason": "disabled_or_no_api_key"}

    rows = [dict(r) for r in refs if isinstance(r, dict)]
    ranked = sorted(
        rows,
        key=lambda r: -float(r.get("operational_ecosystem_score") or r.get("relevance_score") or 0),
    )
    max_n = deep_llm_max_papers()

    def _ref_key(ref: Dict[str, Any]) -> str:
        return hashlib.sha256(
            f"{ref.get('title')}|{ref.get('doi')}|{_abstract_text(ref)[:120]}".encode()
        ).hexdigest()[:20]

    target_keys = {_ref_key(r) for r in ranked[:max_n]}
    telemetry: Dict[str, Any] = {
        "enabled": True,
        "model": deep_llm_model_name(),
        "target_count": len(target_keys),
        "reviewed": 0,
        "failed": 0,
        "errors": [],
    }

    enriched_map: Dict[str, Dict[str, Any]] = {}
    errors: List[str] = []
    reviewed_n = 0
    failed_n = 0

    def _work(ref: Dict[str, Any]) -> Tuple[Dict[str, Any], Optional[str]]:
        updated, err = gemini_review_single_paper(ref, topic, ctx)
        if err:
            heuristic = _heuristic_review(ref, topic, ctx)
            if heuristic:
                updated = {**ref, "paper_review": heuristic, "deep_review_source": "heuristic_fallback"}
            return updated, err
        return updated, None

    workers = deep_llm_max_workers()
    target_refs = [ref for ref in refs if isinstance(ref, dict) and _ref_key(ref) in target_keys]
    if len(target_refs) <= 1:
        for ref in target_refs:
            updated, err = _work(ref)
            enriched_map[_ref_key(ref)] = updated
            if err:
                failed_n += 1
                errors.append(f"{str(ref.get('title') or '')[:50]}:{err}")
            else:
                reviewed_n += 1
    else:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures = {pool.submit(_work, ref): ref for ref in target_refs}
            for fut in as_completed(futures):
                ref = futures[fut]
                try:
                    updated, err = fut.result()
                    enriched_map[_ref_key(ref)] = updated
                    if err:
                        failed_n += 1
                        errors.append(f"{str(ref.get('title') or '')[:50]}:{err}")
                    else:
                        reviewed_n += 1
                except Exception as exc:
                    enriched_map[_ref_key(ref)] = dict(ref)
                    failed_n += 1
                    errors.append(f"{str(ref.get('title') or '')[:50]}:{exc}")

    out: List[Dict[str, Any]] = []
    for ref in refs:
        if not isinstance(ref, dict):
            continue
        key = _ref_key(ref)
        if key in enriched_map:
            out.append(enriched_map[key])
        else:
            row = dict(ref)
            if not row.get("paper_review"):
                row["paper_review"] = _heuristic_review(row, topic, ctx)
                row["deep_review_source"] = "heuristic_only"
            out.append(row)

    telemetry["reviewed"] = reviewed_n
    telemetry["failed"] = failed_n
    telemetry["errors"] = errors[:8]
    return out, telemetry


def build_corpus_synthesis_prompt(
    topic: str,
    reviews: Sequence[Dict[str, Any]],
    *,
    profile: str = "",
    physics: Optional[Dict[str, Any]] = None,
) -> str:
    blocks: List[str] = []
    for i, rev in enumerate(reviews[:10], 1):
        if not isinstance(rev, dict):
            continue
        blocks.append(
            f"Paper {i}: {rev.get('title', '')}\n"
            f"  Contribution: {rev.get('scientific_contribution', '')}\n"
            f"  Method: {rev.get('core_methodology', '')}\n"
            f"  Limits: {'; '.join(rev.get('limitations') or [])}\n"
            f"  Benchmark gaps: {'; '.join(rev.get('benchmark_weaknesses') or [])}"
        )
    corpus = "\n".join(blocks) or "(no reviews)"

    return f"""You are synthesizing literature intelligence for a domain-locked research mission.

{_governance_prompt_block()}

TOPIC: {topic[:400]}
PROFILE: {profile}
PHYSICS:
{_physics_block(physics)}

PER-PAPER REVIEWS:
{corpus}

Return ONLY JSON:
{{
  "synthesis": "3-6 bullet markdown lines summarizing operational consensus",
  "cross_paper_gaps": ["gap1", "gap2", "gap3"],
  "dominant_method_families": ["family1", "family2"],
  "benchmark_governance_notes": ["note1", "note2"],
  "deployment_realism_notes": ["note1", "note2"]
}}
"""


def gemini_corpus_literature_synthesis(
    topic: str,
    refs: Sequence[Dict[str, Any]],
    *,
    profile: str = "",
    physics: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    if not deep_llm_corpus_synthesis_enabled() or not deep_llm_review_enabled():
        return {}

    reviews = []
    for ref in refs:
        if not isinstance(ref, dict):
            continue
        pr = ref.get("paper_review")
        if isinstance(pr, dict) and pr.get("review_source") == "gemini_deep":
            reviews.append(pr)
    if len(reviews) < 2:
        return {}

    try:
        from gemini_client import ask_gemini

        raw = ask_gemini(
            prompt=build_corpus_synthesis_prompt(topic, reviews, profile=profile, physics=physics),
            generation_config={
                "temperature": 0.22,
                "max_output_tokens": int(os.getenv("ORION_DEEP_LLM_CORPUS_MAX_TOKENS", "900")),
            },
            model_name=deep_llm_model_name(),
        )
    except Exception as exc:
        logger.warning("corpus synthesis failed: %s", exc)
        return {"error": str(exc)[:180]}

    parsed = _parse_json_object(raw)
    if not parsed:
        return {}

    return {
        "deep_llm_synthesis": True,
        "synthesis": _str_field(parsed.get("synthesis"), max_len=6000),
        "cross_paper_gaps": _list_field(parsed.get("cross_paper_gaps"), limit=5, max_len=300),
        "dominant_method_families": _list_field(parsed.get("dominant_method_families"), limit=6, max_len=120),
        "benchmark_governance_notes": _list_field(parsed.get("benchmark_governance_notes"), limit=5),
        "deployment_realism_notes": _list_field(parsed.get("deployment_realism_notes"), limit=5),
    }


def apply_deep_llm_review_to_result(result: Dict[str, Any]) -> Dict[str, Any]:
    """Full deep LLM pass on a pipeline payload."""
    if not isinstance(result, dict) or not deep_llm_review_enabled():
        return result

    out = dict(result)
    topic = str(out.get("topic") or "")
    lock = out.get("domain_immutability_lock") if isinstance(out.get("domain_immutability_lock"), dict) else {}
    profile = str(lock.get("immutability_profile") or "general")
    physics = out.get("domain_physics_contract") if isinstance(out.get("domain_physics_contract"), dict) else {}

    ctx: Dict[str, Any] = {
        "profile": profile,
        "physics": physics,
        "cluster_names": [],
    }
    try:
        from config.orion_x_power_tier_engine import frozen_cluster_labels_from_result

        ctx["cluster_names"] = frozen_cluster_labels_from_result(out)
    except ImportError:
        pass

    refs = list(out.get("ranked_references") or [])
    if not refs:
        return out

    enriched, telemetry = enrich_references_deep_llm(refs, topic, ctx)
    out["ranked_references"] = enriched
    out["deep_llm_review_telemetry"] = telemetry

    corpus = gemini_corpus_literature_synthesis(topic, enriched, profile=profile, physics=physics)
    if corpus:
        out["deep_literature_synthesis"] = corpus

    warnings = list(out.get("research_pipeline_warnings") or [])
    if isinstance(warnings, list):
        warnings.append(
            f"deep_llm_review:reviewed={telemetry.get('reviewed', 0)}:"
            f"failed={telemetry.get('failed', 0)}:model={telemetry.get('model', '')}"
        )
        out["research_pipeline_warnings"] = warnings

    return out
