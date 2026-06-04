"""
ORION X Power Tier — elevates Final Governance Contract enforcement and synthesis depth.

When enabled (default with final governance):
- Stricter domain-confidence reject floor
- Higher literature ecosystem alignment thresholds (no weak backfill in strict mode)
- Operational-ecosystem scoring and re-ranking of corpus
- Deep literature intelligence from per-paper reviewer records
- Phrase-family cluster deduplication
- Auto 6–8 methodology stages from domain physics + gap
- Enriched knowledge-graph contract (gaps, benchmarks, novelty links)
- Composite power score for run quality telemetry
"""

from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

POWER_TIER_VERSION = "orion_x_power_tier_v1"

_PHRASE_FAMILY_ROOTS: Tuple[str, ...] = (
    "forecast",
    "optim",
    "coordin",
    "operational",
    "intelligence",
    "framework",
    "analytics",
    "mission",
    "schedul",
    "modeling",
    "systems",
)


def power_tier_enabled() -> bool:
    env = os.getenv("ORION_POWER_TIER", "").strip().lower()
    if env in {"0", "false", "no", "off"}:
        return False
    if env in {"1", "true", "yes", "on"}:
        return True
    try:
        from config.orion_x_final_governance_contract import final_governance_enabled

        return final_governance_enabled()
    except ImportError:
        return True


def domain_confidence_reject_floor() -> float:
    """Rule #1: reject when routing confidence below this (no soft-match)."""
    return float(os.getenv("ORION_DOMAIN_CONFIDENCE_REJECT", "0.42" if power_tier_enabled() else "0.35"))


def literature_min_alignment_power() -> float:
    return float(os.getenv("ORION_LIT_ECOSYSTEM_MIN_ALIGNMENT", "0.38" if power_tier_enabled() else "0.22"))


def score_operational_ecosystem_paper(
    ref: Dict[str, Any],
    topic: str,
    *,
    profile: str = "",
    ontology_lock: Optional[Dict[str, Any]] = None,
    physics: Optional[Dict[str, Any]] = None,
) -> float:
    """Rule #2 composite: operational purpose + workflow + deployment + benchmarks."""
    try:
        from orion_domain_immutability_core import score_literature_ecosystem_alignment

        base, _violations = score_literature_ecosystem_alignment(
            ref,
            topic,
            profile=profile,
            ontology_lock=ontology_lock,
        )
    except ImportError:
        base = 0.3

    blob = " ".join(
        str(ref.get(k) or "")
        for k in ("title", "abstract", "summary", "snippet", "methodology_family")
    ).lower()
    bonus = 0.0
    review = ref.get("paper_review") if isinstance(ref.get("paper_review"), dict) else {}
    if review:
        filled = sum(1 for k in ("scientific_contribution", "core_methodology", "novelty", "limitations") if review.get(k))
        bonus += min(0.12, filled * 0.03)
    for axis, weight in (
        (r"\bworkflow|triage|dispatch|coordination|queue\b", 0.04),
        (r"\bdeploy|edge|field|site|runtime|latency\b", 0.04),
        (r"\bbenchmark|metric|holdout|evaluation|auc|f1|rmse\b", 0.03),
        (r"\bfailover|degraded|stress|robust|ood|shift\b", 0.03),
    ):
        if re.search(axis, blob):
            bonus += weight
    if physics:
        for key in ("core_objects", "core_processes", "core_failures"):
            terms = physics.get(key) or []
            if isinstance(terms, list):
                for term in terms[:4]:
                    t = str(term).lower()
                    if len(t) > 8 and t[:12] in blob:
                        bonus += 0.02
    return round(min(1.0, base + bonus), 4)


def rank_references_by_operational_ecosystem(
    refs: Sequence[Dict[str, Any]],
    topic: str,
    *,
    profile: str = "",
    ontology_lock: Optional[Dict[str, Any]] = None,
    physics: Optional[Dict[str, Any]] = None,
    min_score: Optional[float] = None,
) -> List[Dict[str, Any]]:
    """Re-rank and optionally drop weak ecosystem matches."""
    floor = float(min_score if min_score is not None else literature_min_alignment_power())
    scored: List[Tuple[float, Dict[str, Any]]] = []
    for ref in refs:
        if not isinstance(ref, dict):
            continue
        score = score_operational_ecosystem_paper(
            ref, topic, profile=profile, ontology_lock=ontology_lock, physics=physics
        )
        row = dict(ref)
        row["operational_ecosystem_score"] = score
        if score >= floor:
            scored.append((score, row))
    scored.sort(key=lambda x: -x[0])
    if not scored and refs:
        fallback = []
        for ref in refs:
            if isinstance(ref, dict):
                row = dict(ref)
                row["operational_ecosystem_score"] = 0.0
                fallback.append(row)
        return fallback[: max(12, min(len(fallback), 24))]
    return [r for _, r in scored]


def _phrase_family_key(label: str) -> str:
    low = re.sub(r"[^a-z0-9]+", " ", str(label or "").lower()).strip()
    roots = [r for r in _PHRASE_FAMILY_ROOTS if r in low]
    tokens = [t for t in low.split() if len(t) > 3][:4]
    return "|".join(sorted(set(roots + tokens[:2])))


def dedupe_cluster_phrase_families(labels: Sequence[str]) -> List[str]:
    """Rule #5: suppress repeated phrase families across clusters."""
    out: List[str] = []
    seen_labels: Set[str] = set()
    seen_families: Set[str] = set()
    try:
        from config.orion_x_final_governance_contract import heal_methodology_label, is_forbidden_methodology_name
    except ImportError:
        heal_methodology_label = lambda t, **_: t  # type: ignore
        is_forbidden_methodology_name = lambda _: False  # type: ignore

    for raw in labels:
        label = heal_methodology_label(str(raw or "").strip())
        if not label or is_forbidden_methodology_name(label):
            continue
        fam = _phrase_family_key(label)
        norm = label.lower()
        if norm in seen_labels or fam in seen_families:
            continue
        seen_labels.add(norm)
        seen_families.add(fam)
        out.append(label)
    return out


def build_deep_literature_intelligence(
    result: Dict[str, Any],
    refs: Sequence[Dict[str, Any]],
    topic: str,
) -> Dict[str, Any]:
    """Corpus-level literature intelligence from independent paper reviews."""
    deep_syn = result.get("deep_literature_synthesis") if isinstance(result.get("deep_literature_synthesis"), dict) else {}
    if deep_syn.get("synthesis"):
        prior = result.get("literature_intelligence") if isinstance(result.get("literature_intelligence"), dict) else {}
        return {
            **prior,
            "power_tier": True,
            "deep_llm": True,
            "synthesis": deep_syn["synthesis"],
            "narrative": deep_syn["synthesis"],
            "cross_paper_gaps": list(deep_syn.get("cross_paper_gaps") or []),
            "dominant_method_families": list(deep_syn.get("dominant_method_families") or []),
            "reviewed_paper_count": sum(
                1 for r in refs if isinstance(r, dict) and (r.get("paper_review") or {}).get("review_source") == "gemini_deep"
            ),
        }
    reviews = [r.get("paper_review") for r in refs if isinstance(r.get("paper_review"), dict)]
    lines: List[str] = []
    top = sorted(
        refs,
        key=lambda r: -float((r or {}).get("operational_ecosystem_score") or r.get("relevance_score") or 0),
    )[:8]
    for ref in top:
        if not isinstance(ref, dict):
            continue
        pr = ref.get("paper_review") or {}
        title = str(pr.get("title") or ref.get("title") or "")[:100]
        if not title:
            continue
        contrib = str(pr.get("scientific_contribution") or ref.get("scientific_contribution") or "")[:200]
        method = str(pr.get("core_methodology") or ref.get("methodology_family") or "")[:120]
        lim = (pr.get("limitations") or ref.get("limitations") or [""])[0]
        lim_s = str(lim)[:180] if lim else ""
        score = ref.get("operational_ecosystem_score")
        score_s = f" (ecosystem {score:.2f})" if isinstance(score, (int, float)) else ""
        lines.append(f"• **{title}**{score_s}: {contrib} Method: {method}. Limit: {lim_s}")

    clusters = []
    bundle = result.get("methodology_bundle") or {}
    if isinstance(bundle, dict):
        for item in bundle.get("clusters") or bundle.get("group_labels") or []:
            clusters.append(str(item.get("label") if isinstance(item, dict) else item))
    clusters = dedupe_cluster_phrase_families(clusters)[:6]

    synthesis = "\n".join(lines) if lines else ""
    prior = result.get("literature_intelligence") if isinstance(result.get("literature_intelligence"), dict) else {}
    return {
        **prior,
        "power_tier": True,
        "synthesis": synthesis or prior.get("synthesis") or prior.get("narrative") or "",
        "narrative": synthesis or prior.get("narrative") or "",
        "dominant_clusters": clusters,
        "reviewed_paper_count": len(reviews),
        "operational_corpus_mean": round(
            sum(float(r.get("operational_ecosystem_score") or 0) for r in refs if isinstance(r, dict))
            / max(1, len(refs)),
            3,
        ),
        "key_findings": lines[:6],
    }


def build_methodology_stages_from_physics(
    topic: str,
    *,
    gap: str = "",
    plan: str = "",
    physics: Optional[Dict[str, Any]] = None,
) -> List[Dict[str, Any]]:
    """Rule #10: 6–8 publication-ready stages anchored on domain physics."""
    physics = physics or {}
    objects = list(physics.get("core_objects") or [])[:2]
    processes = list(physics.get("core_processes") or [])[:2]
    failures = list(physics.get("core_failures") or [])[:2]
    deploy = str(physics.get("core_deployment_environment") or "field-native deployment")
    gap_snip = re.sub(r"\s+", " ", gap)[:220] if gap else f"Unresolved bottleneck in {topic[:80]}"

    stage_templates: List[Tuple[str, str, str, str, str]] = [
        (
            "Problem formalization",
            topic[:120],
            "Mission constraints, ontology lock, domain physics",
            f"Operational state + KPI envelopes for: {gap_snip[:100]}",
            "Anchors all downstream reasoning to the locked primary domain",
        ),
        (
            "Evidence acquisition",
            "Ranked on-domain literature corpus",
            "Ecosystem firewall + per-paper reviewer extraction",
            "Methodology clusters and benchmark families",
            "Retains only operationally co-native papers",
        ),
        (
            "Core representation",
            ", ".join(objects) or "Domain-native entities",
            "Telemetry, graph, or field observations → physics-informed features",
            "Structured state aligned to core objects and processes",
            "Prevents generic AI-architecture abstraction",
        ),
        (
            "Operational inference",
            ", ".join(processes) or "Workflow-native processing",
            "Representations + deployment constraints → domain-native stack",
            "Predictions under workflow latency budgets",
            "Maps methods-section evidence to field workflows",
        ),
        (
            "Stress and OOD validation",
            ", ".join(failures) or "Degraded-mode stress suite",
            "Inference outputs → shift/failover/saturation holdouts",
            "Stress metrics co-primary with headline accuracy",
            "Surfaces weaknesses identified in paper reviews",
        ),
        (
            "Benchmark governance",
            "Stress validation artifacts",
            "Locked benchmark family from domain intelligence",
            "Operational KPI scorecard (no fusion/generic baselines)",
            "Rejects template benchmark language",
        ),
        (
            "Deployment integration",
            deploy,
            "Validated model artifacts → rollout with operator checkpoints",
            "Deployment realism narrative and runtime SLO evidence",
            "Closes lab-to-field gap",
        ),
        (
            "Scientific closure",
            "Full evaluation trace",
            "Gap + benchmark + risk synthesis",
            "Publication-grade enterprise report + reviewer verdict",
            "Delivers reviewer-grade deliverable",
        ),
    ]
    try:
        from config.orion_x_final_governance_contract import trim_methodology_stages

        stages = trim_methodology_stages(
            [
                {
                    "purpose": p,
                    "input": i,
                    "processing": proc,
                    "output": o,
                    "why_it_solves_the_gap": w,
                }
                for p, i, proc, o, w in stage_templates
            ]
        )
        return stages
    except ImportError:
        return [
            {"purpose": p, "input": i, "processing": pr, "output": o, "why_it_solves_the_gap": w}
            for p, i, pr, o, w in stage_templates[:8]
        ]


def enhance_literature_graph_power(result: Dict[str, Any]) -> Dict[str, Any]:
    """Rule #12: add gap/benchmark nodes and paper operational scores."""
    try:
        from research_contracts import build_literature_graph_contract

        graph = build_literature_graph_contract(result)
    except ImportError:
        return result.get("literature_graph") or {}

    nodes = list(graph.get("nodes") or [])
    edges = list(graph.get("edges") or [])
    seen = {str(n.get("id")) for n in nodes if isinstance(n, dict)}

    gap_text = str(result.get("gap_dossier") or result.get("gap") or "")[:90]
    if gap_text and "gap-root" not in seen:
        nodes.append({"id": "gap-root", "type": "research_gap", "label": gap_text})
        edges.append({"source": "mission", "target": "gap-root", "type": "gap-link"})
        seen.add("gap-root")

    bench = result.get("benchmark_intelligence") or {}
    if isinstance(bench, dict):
        for i, baseline in enumerate(list(bench.get("mandatory_baselines") or [])[:4]):
            bid = f"benchmark-{i+1}"
            if bid in seen:
                continue
            nodes.append({"id": bid, "type": "benchmark", "label": str(baseline)[:80]})
            edges.append({"source": "mission", "target": bid, "type": "benchmark-governance"})
            seen.add(bid)

    for node in nodes:
        if not isinstance(node, dict) or node.get("type") != "paper":
            continue
        pid = str(node.get("id") or "")
        for ref in result.get("ranked_references") or []:
            if not isinstance(ref, dict):
                continue
            if pid and pid.replace("paper-", "").isdigit():
                idx = int(pid.replace("paper-", "")) - 1
                refs = result.get("ranked_references") or []
                if 0 <= idx < len(refs) and refs[idx] is ref:
                    node["operational_ecosystem_score"] = ref.get("operational_ecosystem_score")
                    pr = ref.get("paper_review")
                    if isinstance(pr, dict):
                        node["novelty_contribution"] = str(pr.get("novelty") or node.get("novelty_contribution") or "")[:200]
                    break

    if "gap-root" in seen:
        for node in nodes:
            if node.get("type") == "paper" and float(node.get("operational_ecosystem_score") or 0) >= 0.45:
                edges.append({"source": node["id"], "target": "gap-root", "type": "novelty-link"})
                break

    graph["nodes"] = nodes
    graph["edges"] = edges
    graph["power_tier"] = True
    graph["layout_hints"] = {
        **(graph.get("layout_hints") or {}),
        "avoid_overlap": True,
        "show_citation_influence": True,
        "show_methodology_evolution": True,
    }
    return graph


def compute_power_metrics(result: Dict[str, Any]) -> Dict[str, Any]:
    """Composite run power score 0–100 for telemetry and UI."""
    refs = list(result.get("ranked_references") or [])
    di = result.get("domain_intelligence") or {}
    gate = result.get("strict_domain_gate") or {}
    audit = (result.get("_domain_immutability_audit") or {}).get("domain") or {}

    domain_conf = float(di.get("routing_confidence") or 0)
    op_mean = 0.0
    if refs:
        op_mean = sum(float(r.get("operational_ecosystem_score") or 0) for r in refs if isinstance(r, dict)) / len(refs)
    reviews = sum(1 for r in refs if isinstance(r, dict) and isinstance(r.get("paper_review"), dict))
    review_cov = reviews / max(1, len(refs))
    deep_llm_n = sum(
        1
        for r in refs
        if isinstance(r, dict) and (r.get("paper_review") or {}).get("review_source") == "gemini_deep"
    )
    deep_llm_cov = deep_llm_n / max(1, len(refs))
    tel = result.get("deep_llm_review_telemetry") if isinstance(result.get("deep_llm_review_telemetry"), dict) else {}
    cluster_ok = 1.0 if (result.get("methodology_bundle") or {}).get("clusters") else 0.5
    physics_ok = 1.0 if result.get("domain_physics_contract") else 0.0
    report_ok = 1.0 if result.get("enterprise_report_contract") else 0.0
    gate_ok = 1.0 if gate.get("passed", True) and audit.get("passed", True) else 0.0

    score = (
        18 * min(1.0, domain_conf / 0.85)
        + 20 * min(1.0, op_mean / 0.55)
        + 14 * review_cov
        + 14 * deep_llm_cov
        + 10 * cluster_ok
        + 8 * physics_ok
        + 8 * report_ok
        + 8 * gate_ok
    )
    score = round(min(100.0, score), 1)
    tier = "elite" if score >= 82 else "strong" if score >= 68 else "developing" if score >= 50 else "weak"
    return {
        "version": POWER_TIER_VERSION,
        "power_score": score,
        "power_tier": tier,
        "domain_confidence": round(domain_conf, 3),
        "operational_corpus_mean": round(op_mean, 3),
        "paper_review_coverage": round(review_cov, 3),
        "deep_llm_review_coverage": round(deep_llm_cov, 3),
        "deep_llm_reviewed_count": int(tel.get("reviewed", deep_llm_n)),
        "deep_llm_model": tel.get("model") or "",
        "reference_count": len(refs),
    }


def should_reject_domain_confidence(routing_confidence: Optional[float], *, strict: bool = True) -> bool:
    if not power_tier_enabled() or not strict:
        return False
    if routing_confidence is None:
        return True
    return float(routing_confidence) < domain_confidence_reject_floor()


def apply_power_tier_enhancements(result: Dict[str, Any]) -> Dict[str, Any]:
    """Apply all power-tier upgrades to a completed pipeline payload."""
    if not power_tier_enabled() or not isinstance(result, dict):
        return result

    out = dict(result)
    topic = str(out.get("topic") or "")
    lock = out.get("domain_immutability_lock") if isinstance(out.get("domain_immutability_lock"), dict) else {}
    profile = str(lock.get("immutability_profile") or "general")
    physics = out.get("domain_physics_contract") if isinstance(out.get("domain_physics_contract"), dict) else {}
    ol = out.get("ontology_lock") if isinstance(out.get("ontology_lock"), dict) else {}

    refs = list(out.get("ranked_references") or [])
    if refs:
        out["ranked_references"] = rank_references_by_operational_ecosystem(
            refs,
            topic,
            profile=profile,
            ontology_lock=ol,
            physics=physics,
        )

    try:
        from orion_deep_llm_review import apply_deep_llm_review_to_result

        out = apply_deep_llm_review_to_result(out)
    except ImportError:
        pass

    out["literature_intelligence"] = build_deep_literature_intelligence(out, out.get("ranked_references") or [], topic)

    bundle = dict(out.get("methodology_bundle") or {}) if isinstance(out.get("methodology_bundle"), dict) else {}
    labels: List[str] = []
    for key in ("clusters", "group_labels"):
        vals = bundle.get(key)
        if isinstance(vals, list):
            for item in vals:
                labels.append(str(item.get("label") if isinstance(item, dict) else item))
    if labels:
        deduped = dedupe_cluster_phrase_families(labels)
        if isinstance(bundle.get("clusters"), list):
            healed_clusters = []
            for i, item in enumerate(bundle["clusters"]):
                if isinstance(item, dict) and i < len(deduped):
                    healed_clusters.append({**item, "label": deduped[i]})
                elif i < len(deduped):
                    healed_clusters.append({"label": deduped[i], "count": 0})
            bundle["clusters"] = healed_clusters
        bundle["group_labels"] = deduped

    if not bundle.get("stages") and not bundle.get("methodology_stages"):
        bundle["stages"] = build_methodology_stages_from_physics(
            topic,
            gap=str(out.get("gap_dossier") or out.get("gap") or ""),
            plan=str(out.get("plan") or ""),
            physics=physics,
        )
    out["methodology_bundle"] = bundle

    out["literature_graph"] = enhance_literature_graph_power(out)
    try:
        from config.orion_x_final_governance_contract import build_enterprise_report_contract

        out["enterprise_report_contract"] = build_enterprise_report_contract(out, topic)
        lit = out.get("literature_intelligence") or {}
        if isinstance(lit, dict) and lit.get("synthesis"):
            erc = dict(out["enterprise_report_contract"])
            erc["literature_intelligence"] = str(lit.get("synthesis") or "")
            out["enterprise_report_contract"] = erc
    except ImportError:
        pass

    metrics = compute_power_metrics(out)
    out["power_tier_metrics"] = metrics
    out.setdefault("research_pipeline_warnings", [])
    if isinstance(out["research_pipeline_warnings"], list):
        out["research_pipeline_warnings"].append(f"power_tier:{metrics.get('power_tier')}:{metrics.get('power_score')}")

    conf = float((out.get("domain_intelligence") or {}).get("routing_confidence") or 0)
    if should_reject_domain_confidence(conf, strict=True):
        out["execution_gate_halted"] = True
        if isinstance(out["research_pipeline_warnings"], list):
            out["research_pipeline_warnings"].append(
                f"power_tier:domain_confidence_reject:{conf:.3f}<{domain_confidence_reject_floor():.3f}"
            )

    return out
