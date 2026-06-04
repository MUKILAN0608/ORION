"""
ORION X — Critical Domain Firewall Enforcement.

Before literature, methodologies, clusters, gap, deployment, benchmarks, and contributions:
1) Lock Primary / Subdomain / Application domain
2) Build domain vocabulary (allowed operational terms)
3) Build forbidden vocabulary (foreign ecosystems + infrastructure-as-physics)
4) Validate every generated sentence — reject cross-domain lines (no soft-match / blend)

Wrong-domain content is worse than missing content.
"""

from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

FIREWALL_VERSION = "critical_domain_firewall_v1"

_INFRASTRUCTURE_AS_PHYSICS: Tuple[str, ...] = (
    "kubernetes",
    "microservices",
    "telemetry pipeline",
    "middleware orchestration",
    "message broker",
    "orchestration layer",
    "distributed serving",
    "model serving",
    "inference serving",
    "stream processing",
    "packet synchronization",
    "scalability framework",
    "multi-agent orchestration",
)

_TITLE_FRAGMENT_METHOD_PATTERNS: Tuple[re.Pattern[str], ...] = tuple(
    re.compile(p, re.I)
    for p in (
        r"^customer\s+learn\b",
        r"^banking\s+industry\b",
        r"^churn\s+customers?\b",
        r"^[\w]+\s+industry\b",
        r"^[\w]+\s+customers?\b",
        r"^domain\s+ecosystem\b",
        r"^mission\s+systems?\b",
    )
)

_MEANINGFUL_STOP = frozenset(
    {
        "the",
        "and",
        "for",
        "with",
        "from",
        "using",
        "based",
        "study",
        "paper",
        "method",
        "model",
        "system",
        "systems",
        "approach",
        "analysis",
        "learning",
        "deep",
        "neural",
    }
)

_NARRATIVE_KEYS: Tuple[str, ...] = (
    "executive_summary",
    "gap_dossier",
    "gap",
    "plan",
    "deployment_realism_narrative",
    "dataset_benchmark_narrative",
    "literature_review_narrative",
    "novelty",
    "novelty_validation",
    "structured_synthesis",
    "final_report",
    "research_proposal_markdown",
    "stress_testing_narrative",
    "reproducibility_narrative",
)

try:
    from config.orion_x_universal_scientific_governance import _ONTOLOGY_AUDIT_KEYS as _ENTERPRISE_SECTION_KEYS
except ImportError:
    _ENTERPRISE_SECTION_KEYS: Tuple[str, ...] = (
        "executive_summary",
        "problem_definition",
        "domain_analysis",
        "existing_research_landscape",
        "literature_intelligence",
        "research_gap",
        "proposed_methodology",
        "benchmark_governance",
        "deployment_realism",
        "risk_assessment",
        "scientific_contribution",
        "future_scope",
        "final_summary",
        "reviewer_verdict",
    )


def critical_domain_firewall_enabled() -> bool:
    env = os.getenv("ORION_CRITICAL_DOMAIN_FIREWALL", "true").strip().lower()
    return env in {"1", "true", "yes", "on"}


def domain_confidence_floor() -> float:
    return float(os.getenv("ORION_DOMAIN_CONFIDENCE_REJECT", "0.42"))


def build_domain_lock_step1(domain: Dict[str, Any]) -> Dict[str, str]:
    """STEP 1 — only allowed domain identity fields."""
    try:
        from config.orion_x_final_governance_contract import sanitize_domain_dict

        cleaned = sanitize_domain_dict(domain)
    except ImportError:
        cleaned = dict(domain or {})
    lock = {
        "primary_domain": str(
            cleaned.get("primary_domain") or cleaned.get("scientific_domain") or ""
        ).strip(),
        "subdomain": str(cleaned.get("subdomain") or cleaned.get("subdomain_profile") or "").strip(),
        "application_domain": str(cleaned.get("application_domain") or "").strip(),
    }
    return {k: v for k, v in lock.items() if v}


def build_domain_vocabulary(
    topic: str,
    *,
    profile: str = "",
    family: str = "",
    physics: Optional[Dict[str, Any]] = None,
    domain_lock: Optional[Dict[str, str]] = None,
) -> Set[str]:
    """STEP 2 — allowed operational vocabulary for the locked domain."""
    vocab: Set[str] = set()
    blob = " ".join(
        [
            topic,
            profile,
            family,
            str((domain_lock or {}).get("primary_domain") or ""),
            str((domain_lock or {}).get("subdomain") or ""),
            str((domain_lock or {}).get("application_domain") or ""),
        ]
    ).lower()

    for token in re.findall(r"[a-z]{4,}", blob):
        if token not in _MEANINGFUL_STOP:
            vocab.add(token)

    physics = physics or {}
    for key in ("core_objects", "core_processes", "core_failures", "core_constraints", "core_kpis", "core_dynamics"):
        vals = physics.get(key)
        if isinstance(vals, list):
            for raw in vals:
                for token in re.findall(r"[a-z]{4,}", str(raw).lower()):
                    if token not in _MEANINGFUL_STOP:
                        vocab.add(token)

    try:
        from orion_domain_specialized_agents import agent_for_profile

        spec = agent_for_profile(profile or family or "general")
        for raw in list(spec.get("positive") or [])[:24]:
            for token in re.findall(r"[a-z]{4,}", str(raw).lower()):
                vocab.add(token)
    except ImportError:
        pass

    return vocab


def build_forbidden_vocabulary(
    topic: str,
    *,
    profile: str = "",
    family: str = "",
) -> Set[str]:
    """STEP 3 — foreign ecosystem + infrastructure terms that must trigger rejection."""
    forbidden: Set[str] = set(_INFRASTRUCTURE_AS_PHYSICS)

    try:
        from config.orion_x_final_governance_contract import FORBIDDEN_METHODOLOGY_PHRASES

        forbidden.update(p.lower() for p in FORBIDDEN_METHODOLOGY_PHRASES)
    except ImportError:
        pass

    try:
        from orion_domain_specialized_agents import foreign_contamination_terms

        for term in foreign_contamination_terms(profile, canonical_family=family)[:40]:
            t = re.sub(r"\s+", " ", str(term).lower()).strip()
            if len(t) >= 4:
                forbidden.add(t)
    except ImportError:
        pass

    try:
        from config.orion_x_absolute_domain_directive import cross_ecosystem_penalty

        # Seed cross-ecosystem foreign labels from directive table
        from config.orion_x_absolute_domain_directive import _CROSS_ECOSYSTEM_FIREWALL

        tl = topic.lower()
        for foreign, mission_req, _ctx in _CROSS_ECOSYSTEM_FIREWALL:
            if foreign and not any(r in tl for r in mission_req):
                forbidden.add(foreign)
    except ImportError:
        pass

    return forbidden


def build_firewall_bundle(result: Dict[str, Any]) -> Dict[str, Any]:
    """Complete firewall context attached to pipeline payload."""
    topic = str(result.get("topic") or "")
    di = result.get("domain_intelligence") if isinstance(result.get("domain_intelligence"), dict) else {}
    lock = build_domain_lock_step1(di)
    imm = result.get("domain_immutability_lock") if isinstance(result.get("domain_immutability_lock"), dict) else {}
    profile = str(imm.get("immutability_profile") or di.get("immutability_profile") or "general")
    family = str(imm.get("canonical_family") or di.get("canonical_family") or "")
    physics = result.get("domain_physics_contract") if isinstance(result.get("domain_physics_contract"), dict) else {}
    confidence = float(di.get("routing_confidence") or 0.0)

    allowed = build_domain_vocabulary(topic, profile=profile, family=family, physics=physics, domain_lock=lock)
    forbidden = build_forbidden_vocabulary(topic, profile=profile, family=family)

    return {
        "version": FIREWALL_VERSION,
        "domain_lock": lock,
        "domain_vocabulary": sorted(allowed)[:120],
        "forbidden_vocabulary": sorted(forbidden)[:80],
        "routing_confidence": round(confidence, 4),
        "confidence_passed": confidence >= domain_confidence_floor(),
        "profile": profile,
        "family": family,
    }


def meaningful_methodology_words(name: str) -> List[str]:
    return [
        w
        for w in re.findall(r"[A-Za-z]{3,}", str(name or ""))
        if w.lower() not in _MEANINGFUL_STOP
    ]


def validate_methodology_name_firewall(
    name: str,
    *,
    topic: str = "",
    abstract: str = "",
    from_title_only: bool = False,
) -> Tuple[bool, List[str]]:
    """
    METHODOLOGY RULE — ≥3 meaningful words; no title fragments / buzzwords.
    """
    violations: List[str] = []
    text = re.sub(r"\s+", " ", str(name or "").strip())
    if not text:
        return False, ["empty_methodology"]

    words = meaningful_methodology_words(text)
    if len(words) < 3:
        violations.append("methodology_fewer_than_three_meaningful_words")

    if from_title_only and not abstract:
        violations.append("methodology_from_title_fragment_forbidden")

    low = text.lower()
    for pat in _TITLE_FRAGMENT_METHOD_PATTERNS:
        if pat.search(low):
            violations.append(f"title_fragment_pattern:{pat.pattern[:40]}")
            break

    try:
        from config.orion_x_final_governance_contract import is_forbidden_methodology_name

        if is_forbidden_methodology_name(text):
            violations.append("forbidden_methodology_phrase")
    except ImportError:
        pass

    # Reject bare domain/topic noun phrases without algorithmic anchor
    algo_markers = (
        "detection",
        "segmentation",
        "prediction",
        "transformer",
        "graph",
        "neural",
        "lstm",
        "yolo",
        "unet",
        "ocr",
        "classification",
        "regression",
        "clustering",
        "representation",
        "inference",
        "forecast",
        "routing",
        "optimization",
    )
    if not any(m in low for m in algo_markers):
        topic_tokens = set(re.findall(r"[a-z]{5,}", topic.lower()))
        name_tokens = set(w.lower() for w in words)
        if name_tokens and name_tokens <= topic_tokens:
            violations.append("methodology_is_domain_noun_phrase_only")

    return not violations, violations


def _sentence_foreign_hit(sentence: str, forbidden: Set[str], topic: str) -> List[str]:
    low = sentence.lower()
    hits: List[str] = []
    for term in forbidden:
        if len(term) < 4:
            continue
        if term in low:
            # Allow if term is also part of mission topic vocabulary
            if term in topic.lower() and term not in _INFRASTRUCTURE_AS_PHYSICS:
                continue
            hits.append(term)
    try:
        from config.orion_x_absolute_domain_directive import cross_ecosystem_penalty

        if cross_ecosystem_penalty(sentence, topic) >= 0.45:
            hits.append("cross_ecosystem_penalty")
    except ImportError:
        pass
    return hits[:6]


def validate_sentence(
    sentence: str,
    *,
    allowed_vocab: Set[str],
    forbidden_vocab: Set[str],
    topic: str,
) -> Tuple[bool, List[str]]:
    """STEP 4 — reject sentences with foreign operational ecosystem terminology."""
    s = re.sub(r"\s+", " ", str(sentence or "").strip())
    if len(s) < 12:
        return True, []
    violations = _sentence_foreign_hit(s, forbidden_vocab, topic)
    if violations:
        return False, violations

    # Infrastructure must not masquerade as domain reasoning
    low = s.lower()
    infra_hits = [m for m in _INFRASTRUCTURE_AS_PHYSICS if m in low]
    if infra_hits:
        allowed_overlap = sum(1 for t in allowed_vocab if t in low)
        if allowed_overlap < 2:
            return False, [f"infrastructure_as_domain:{infra_hits[0]}"]
    return True, []


def split_sentences(text: str) -> List[str]:
    raw = str(text or "").strip()
    if not raw:
        return []
    parts = re.split(r"(?<=[.!?])\s+|\n+", raw)
    return [p.strip() for p in parts if len(p.strip()) >= 12]


def sanitize_text_block(
    text: str,
    bundle: Dict[str, Any],
    *,
    require_physics_anchor: bool = False,
    physics: Optional[Dict[str, Any]] = None,
) -> Tuple[str, List[str]]:
    """Drop sentences that fail firewall; optionally require physics token overlap."""
    if not str(text or "").strip():
        return "", []

    allowed = set(bundle.get("domain_vocabulary") or [])
    forbidden = set(bundle.get("forbidden_vocabulary") or [])
    topic = str(bundle.get("topic") or "")

    kept: List[str] = []
    dropped: List[str] = []
    physics_tokens: Set[str] = set()
    if require_physics_anchor and physics:
        for key in ("core_objects", "core_processes", "core_failures", "core_constraints", "core_kpis"):
            for raw in physics.get(key) or []:
                physics_tokens.update(re.findall(r"[a-z]{4,}", str(raw).lower()))

    for sentence in split_sentences(text):
        ok, viol = validate_sentence(
            sentence,
            allowed_vocab=allowed,
            forbidden_vocab=forbidden,
            topic=topic,
        )
        if not ok:
            dropped.append(f"{sentence[:80]}:{','.join(viol)}")
            continue
        if require_physics_anchor and physics_tokens:
            slow = sentence.lower()
            if not any(t in slow for t in physics_tokens) and any(m in slow for m in _INFRASTRUCTURE_AS_PHYSICS):
                dropped.append(f"{sentence[:80]}:physics_anchor_missing")
                continue
        kept.append(sentence)

    if not kept and dropped:
        return "", dropped
    return " ".join(kept), dropped


def _norm_phrase_key(text: str) -> str:
    return "|".join(sorted(set(re.findall(r"[a-z]{5,}", str(text).lower()))))[:100]


def audit_corpus_field_uniqueness(refs: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """LITERATURE RULE — no reused limitation/novelty/strengths across papers."""
    fields = (
        "novelty",
        "strengths",
        "limitations",
        "deployment_weaknesses",
        "benchmark_weaknesses",
    )
    duplicates: List[Dict[str, Any]] = []
    for field in fields:
        seen: Dict[str, str] = {}
        for ref in refs:
            if not isinstance(ref, dict):
                continue
            pr = ref.get("paper_review") if isinstance(ref.get("paper_review"), dict) else ref
            if field in ("strengths", "limitations", "deployment_weaknesses", "benchmark_weaknesses"):
                vals = pr.get(field) if isinstance(pr.get(field), list) else ref.get(field if field != "deployment_weaknesses" else "limitations")
                if field == "novelty":
                    vals = [str(pr.get("novelty") or ref.get("novelty_role") or "")]
                if not isinstance(vals, list):
                    vals = [str(vals)] if vals else []
            else:
                vals = [str(pr.get("novelty") or ref.get("novelty_role") or "")]
            for val in vals:
                line = re.sub(r"\s+", " ", str(val or "")).strip()
                if len(line) < 24:
                    continue
                key = _norm_phrase_key(line)
                if not key:
                    continue
                title = str(ref.get("title") or "")[:60]
                if key in seen and seen[key] != title:
                    duplicates.append({"field": field, "paper": title, "reused_with": seen[key]})
                else:
                    seen[key] = title

    return {
        "passed": len(duplicates) == 0,
        "duplicate_count": len(duplicates),
        "duplicates": duplicates[:20],
    }


def _diversify_paper_review_duplicates(refs: List[Dict[str, Any]], topic: str, profile: str) -> List[Dict[str, Any]]:
    """Regenerate duplicate review lines via per-paper heuristic pass (no cross-paper reuse)."""
    try:
        from orion_literature_cognition import build_paper_review_record
    except ImportError:
        return refs

    ctx: Dict[str, Any] = {
        "profile": profile,
        "_used_limitation_keys": set(),
        "_used_limitation_families": set(),
        "_used_novelty_keys": set(),
        "_used_strength_keys": set(),
    }
    out: List[Dict[str, Any]] = []
    for ref in refs:
        if not isinstance(ref, dict):
            continue
        row = dict(ref)
        review = build_paper_review_record(row, topic, ctx)
        row["paper_review"] = review
        if review.get("core_methodology"):
            ok, _ = validate_methodology_name_firewall(
                str(review["core_methodology"]),
                topic=topic,
                abstract=_abstract_snip(row),
            )
            if ok:
                row["methodology_family"] = review["core_methodology"]
        ctx.setdefault("_used_novelty_keys", set()).add(_norm_phrase_key(str(review.get("novelty") or "")))
        out.append(row)
    return out


def _abstract_snip(ref: Dict[str, Any]) -> str:
    for key in ("abstract", "summary", "snippet"):
        v = str(ref.get(key) or "")
        if len(v) > 40:
            return v
    return ""


def apply_confidence_retrenchment(result: Dict[str, Any], bundle: Dict[str, Any]) -> Dict[str, Any]:
    """Low confidence → fewer results; never hallucinate domain fill."""
    out = dict(result)
    if bundle.get("confidence_passed"):
        return out

    conf = float(bundle.get("routing_confidence") or 0.0)
    refs = list(out.get("ranked_references") or [])
    max_keep = max(6, int(len(refs) * max(0.25, conf)))
    if len(refs) > max_keep:
        ranked = sorted(
            refs,
            key=lambda r: -float((r or {}).get("operational_ecosystem_score") or (r or {}).get("relevance_score") or 0),
        )
        out["ranked_references"] = ranked[:max_keep]

    for key in _NARRATIVE_KEYS:
        text = str(out.get(key) or "")
        if text and conf < domain_confidence_floor() * 0.85:
            sanitized, _ = sanitize_text_block(text[:2000], {**bundle, "topic": out.get("topic")})
            out[key] = sanitized or ""

    out.setdefault("research_pipeline_warnings", [])
    if isinstance(out["research_pipeline_warnings"], list):
        out["research_pipeline_warnings"].append(
            f"critical_domain_firewall:confidence_retrenchment:{conf:.3f}"
        )
    out["execution_gate_halted"] = True
    return out


def apply_critical_domain_firewall(result: Dict[str, Any]) -> Dict[str, Any]:
    """
    Full critical firewall pass on completed payload.
    Run before downstream display and after domain lock exists.
    """
    if not critical_domain_firewall_enabled() or not isinstance(result, dict):
        return result

    out = dict(result)
    topic = str(out.get("topic") or "")
    bundle = build_firewall_bundle(out)
    bundle["topic"] = topic
    out["critical_domain_firewall"] = {
        "version": FIREWALL_VERSION,
        "domain_lock": bundle["domain_lock"],
        "vocabulary_size": len(bundle.get("domain_vocabulary") or []),
        "forbidden_size": len(bundle.get("forbidden_vocabulary") or []),
        "confidence_passed": bundle.get("confidence_passed"),
    }

    di = out.get("domain_intelligence")
    if isinstance(di, dict):
        di = {**di, **bundle["domain_lock"]}
        for forbidden_key in ("secondary_domain", "hybrid_domain", "composite_domain"):
            di.pop(forbidden_key, None)
        out["domain_intelligence"] = di

    physics = out.get("domain_physics_contract") if isinstance(out.get("domain_physics_contract"), dict) else {}
    profile = str(bundle.get("profile") or "general")

    all_dropped: List[str] = []
    for key in _NARRATIVE_KEYS:
        raw = str(out.get(key) or "")
        if not raw:
            continue
        require_physics = key in {
            "gap_dossier",
            "gap",
            "plan",
            "deployment_realism_narrative",
            "dataset_benchmark_narrative",
            "novelty",
            "novelty_validation",
        }
        cleaned, dropped = sanitize_text_block(
            raw,
            bundle,
            require_physics_anchor=require_physics,
            physics=physics,
        )
        all_dropped.extend(dropped)
        out[key] = cleaned

    erc = out.get("enterprise_report_contract")
    if isinstance(erc, dict):
        new_erc = dict(erc)
        for sec in _ENTERPRISE_SECTION_KEYS:
            raw = str(new_erc.get(sec) or "")
            if not raw:
                continue
            require_physics = sec in {
                "research_gap",
                "proposed_methodology",
                "benchmark_governance",
                "deployment_realism",
                "scientific_contribution",
            }
            cleaned, dropped = sanitize_text_block(raw, bundle, require_physics_anchor=require_physics, physics=physics)
            all_dropped.extend(dropped)
            new_erc[sec] = cleaned
        out["enterprise_report_contract"] = new_erc

    refs = list(out.get("ranked_references") or [])
    healed_refs: List[Dict[str, Any]] = []
    for ref in refs:
        if not isinstance(ref, dict):
            continue
        row = dict(ref)
        method = str(row.get("methodology_family") or row.get("methodology") or "")
        pr = row.get("paper_review") if isinstance(row.get("paper_review"), dict) else {}
        if pr.get("core_methodology"):
            method = str(pr["core_methodology"])
        ok, viol = validate_methodology_name_firewall(
            method,
            topic=topic,
            abstract=_abstract_snip(row),
            from_title_only=not _abstract_snip(row),
        )
        if not ok:
            try:
                from orion_literature_cognition import extract_methods_evidence_line, extract_methodology_identity

                row["methodology_family"] = extract_methodology_identity(row, topic)
                ok2, _ = validate_methodology_name_firewall(
                    row["methodology_family"],
                    topic=topic,
                    abstract=_abstract_snip(row),
                )
                if not ok2:
                    row["methodology_family"] = ""
            except ImportError:
                row["methodology_family"] = ""
            row.setdefault("_methodology_firewall_violations", viol)
        healed_refs.append(row)

    uniq = audit_corpus_field_uniqueness(healed_refs)
    if not uniq.get("passed"):
        healed_refs = _diversify_paper_review_duplicates(healed_refs, topic, profile)
        uniq = audit_corpus_field_uniqueness(healed_refs)
    out["ranked_references"] = healed_refs
    out["critical_domain_firewall"]["corpus_uniqueness"] = uniq

    bundle_obj = out.get("methodology_bundle")
    if isinstance(bundle_obj, dict):
        for key in ("clusters", "group_labels"):
            vals = bundle_obj.get(key)
            if not isinstance(vals, list):
                continue
            filtered = []
            for item in vals:
                label = str(item.get("label") if isinstance(item, dict) else item or "")
                ok, _ = validate_methodology_name_firewall(label, topic=topic)
                if ok:
                    filtered.append(item)
            bundle_obj[key] = filtered

    out = apply_confidence_retrenchment(out, bundle)

    if all_dropped:
        out.setdefault("research_pipeline_warnings", [])
        if isinstance(out["research_pipeline_warnings"], list):
            out["research_pipeline_warnings"].append(
                f"critical_domain_firewall:dropped_sentences:{len(all_dropped)}"
            )

    return out


def firewall_prompt_block(bundle: Optional[Dict[str, Any]] = None) -> str:
    lock = (bundle or {}).get("domain_lock") or {}
    return (
        "CRITICAL DOMAIN FIREWALL: Locked domain — "
        f"Primary={lock.get('primary_domain', 'unset')}; "
        f"Subdomain={lock.get('subdomain', 'unset')}; "
        f"Application={lock.get('application_domain', 'unset')}. "
        "Reject any sentence with foreign operational ecosystem terms. "
        "No soft-match, blend, or cross-domain inference. "
        "Methodology names from abstract/methods only (≥3 meaningful words). "
        "Gap, deployment, benchmark, contribution must use domain physics only — never infrastructure as physics. "
        "Each paper: unique novelty, strengths, limitations, deployment and benchmark weaknesses."
    )
