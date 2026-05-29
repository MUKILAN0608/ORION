"""
ORION vNext — publication-grade scientific report scaffold.

Builds a visible report from pipeline outputs while suppressing orchestration,
validator, and runtime narration. The visible artifact should read like a
scientific document rather than middleware state.
"""

from __future__ import annotations

from collections import Counter
import re
from typing import Any, Dict, List

from report.publication_style import apply_publication_naturalization, infer_publication_profile


_FORBIDDEN_VISIBLE_PATTERNS = (
    r"^\[ORION.*$",
    r"^\[EXECUTION_GATE.*$",
    r"^\[SCIENTIFIC CONSTRAINTS.*$",
    r"^\[SYSTEMS REALISM.*$",
    r"^ORION vNext Mission.*$",
    r"^\s*Governor failures:.*$",
    r"^\s*Critical failures:.*$",
    r"^\s*PLAN SYNTHESIS BLOCKED.*$",
    r"^\d+\)\s+Gap Dossier.*$",
    r"^\d+\)\s+Research Identity.*$",
    r"^\s*execution halted.*$",
    r"^\s*rollback incompatible modules.*$",
    r"^\s*reload mission ontology.*$",
    r"^\s*re-run constrained generation.*$",
    r"^\s*pipeline_power:.*$",
    r"^\s*governance_advisory:.*$",
    r"^\s*trust_gate:.*$",
    r"^\s*validator_authority:.*$",
    r"^\s*benchmark_firewall:.*$",
    r"^\s*governance_replan:.*$",
    r"^\s*vstrict_.*$",
    r"^\s*phase[_ -]?\d+.*$",
)

_FORBIDDEN_INLINE_TERMS = (
    "validator-first",
    "execution gate",
    "trust gate",
    "governance advisory",
    "pipeline warning",
    "orion x",
    "orion vultimate",
    "orion vnext mission",
    "ontology_native_clustering",
    "methodology_backend",
    "gap_pending_from_literature",
    "rollback incompatible modules",
    "reload mission ontology",
)


def _as_scientific_text(value: Any) -> str:
    if isinstance(value, dict):
        preferred = (
            "statement",
            "summary",
            "primary_label",
            "scientific_domain",
            "environment",
            "deployment_family",
            "methodology_family",
            "family",
            "allowed_metrics",
            "constraints",
            "mandatory_baselines",
        )
        parts: List[str] = []
        for key in preferred:
            if key not in value:
                continue
            item = value.get(key)
            if isinstance(item, list):
                joined = ", ".join(str(x) for x in item if str(x).strip())
                if joined:
                    parts.append(joined)
            elif isinstance(item, dict):
                nested = _as_scientific_text(item)
                if nested:
                    parts.append(nested)
            elif str(item).strip():
                parts.append(str(item).strip())
        return ". ".join(parts) if parts else ""
    if isinstance(value, list):
        return "\n".join(str(v) for v in value if str(v).strip())
    return str(value or "")


def _trim(s: str, n: int) -> str:
    v = (s or "").strip()
    if len(v) <= n:
        return v
    return v[: max(1, n - 3)] + "..."


def _clean_visible_text(text: Any, *, gap_fallback: str = "") -> str:
    raw = _as_scientific_text(text).strip()
    if not raw:
        return ""
    kept: List[str] = []
    for line in raw.splitlines():
        stripped = line.strip()
        if any(re.search(pattern, stripped, flags=re.IGNORECASE) for pattern in _FORBIDDEN_VISIBLE_PATTERNS):
            continue
        lowered = stripped.lower()
        if any(term in lowered for term in _FORBIDDEN_INLINE_TERMS):
            continue
        cleaned = line.replace("gap_pending_from_literature", gap_fallback or "scientific gap derived from the reviewed literature")
        kept.append(cleaned)
    out = "\n".join(kept)
    out = re.sub(r"\n{3,}", "\n\n", out).strip()
    return out


def _first_paragraph(*values: Any, limit: int = 900, gap_fallback: str = "") -> str:
    for value in values:
        cleaned = _clean_visible_text(value, gap_fallback=gap_fallback)
        if cleaned:
            return _trim(cleaned, limit)
    return ""


def _paragraph_key(text: Any) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(text or "").lower()).strip()


def _texts_overlap(left: Any, right: Any) -> bool:
    left_key = _paragraph_key(left)
    right_key = _paragraph_key(right)
    if not left_key or not right_key:
        return False
    if left_key == right_key:
        return True
    shortest = min(len(left_key), len(right_key))
    if shortest < 48:
        return False
    return left_key in right_key or right_key in left_key


def _first_distinct_paragraph(*values: Any, limit: int = 900, gap_fallback: str = "", exclude: List[Any] | None = None) -> str:
    blocked = [
        _clean_visible_text(item, gap_fallback=gap_fallback)
        for item in (exclude or [])
        if _clean_visible_text(item, gap_fallback=gap_fallback)
    ]
    for value in values:
        cleaned = _clean_visible_text(value, gap_fallback=gap_fallback)
        if not cleaned:
            continue
        if any(_texts_overlap(cleaned, item) for item in blocked):
            continue
        return _trim(cleaned, limit)
    return ""


def _bullets_from_value(value: Any, *, limit: int = 8, gap_fallback: str = "") -> List[str]:
    items: List[str] = []
    if isinstance(value, dict):
        for key, val in value.items():
            if val in (None, "", [], {}, False):
                continue
            items.append(f"{str(key).replace('_', ' ').capitalize()}: {_trim(_clean_visible_text(val, gap_fallback=gap_fallback), 220)}")
    elif isinstance(value, list):
        for item in value:
            cleaned = _clean_visible_text(item, gap_fallback=gap_fallback)
            if cleaned:
                items.append(_trim(cleaned, 220))
    else:
        for line in _clean_visible_text(value, gap_fallback=gap_fallback).splitlines():
            stripped = line.strip(" -*0123456789.)")
            if stripped:
                items.append(_trim(stripped, 220))
    deduped: List[str] = []
    seen = set()
    for item in items:
        key = re.sub(r"\s+", " ", item.lower()).strip()
        if key and key not in seen:
            seen.add(key)
            deduped.append(item)
    return deduped[:limit]


def _format_bullets(items: List[str], *, empty: str) -> str:
    return "\n".join(f"- {item}" for item in items) if items else empty


def _refs_compact(refs: List[Dict[str, Any]], limit: int = 18) -> str:
    lines: List[str] = []
    for i, r in enumerate((refs or [])[:limit], start=1):
        title = _trim(str(r.get("title", "")), 140)
        year = str(r.get("year", r.get("published", "")) or "n.d.")
        venue = _trim(str(r.get("venue", "")), 80)
        cites = str(r.get("citations", "") or "0")
        lines.append(f"{i}. {title}. {venue} ({year}). Citations: {cites}.")
    return "\n".join(lines) if lines else "_No ranked references available._"


def _literature_review_text(
    refs: List[Dict[str, Any]],
    lit_intel: Dict[str, Any],
    *,
    dedicated: str = "",
) -> str:
    if dedicated.strip():
        return _clean_visible_text(dedicated)
    venues = [str(r.get("venue", "")).strip() for r in refs if str(r.get("venue", "")).strip()]
    methods = [str(r.get("methodology_family", r.get("methodology", ""))).strip() for r in refs if str(r.get("methodology_family", r.get("methodology", ""))).strip()]
    benchmarks = [str(r.get("dominant_benchmark_family", "")).strip() for r in refs if str(r.get("dominant_benchmark_family", "")).strip()]
    parts: List[str] = []
    if venues:
        parts.append("The literature base is anchored in " + ", ".join(list(dict.fromkeys(venues))[:6]) + ".")
    if methods:
        visible_methods = [
            m
            for m in methods
            if "mission-derived benchmark family" not in m.lower()
            and "explicit dataset required" not in m.lower()
        ]
        if visible_methods:
            parts.append("Methodological coverage spans " + ", ".join(list(dict.fromkeys(visible_methods))[:6]) + ".")
    if benchmarks:
        parts.append("Benchmark lineage is concentrated around " + ", ".join(list(dict.fromkeys(benchmarks))[:5]) + ".")
    anchors = _bullets_from_value((lit_intel or {}).get("credible_anchors") or [], limit=5)
    if anchors:
        parts.append("The strongest evidence anchors focus on " + "; ".join(anchors) + ".")
    return " ".join(parts).strip() or "The literature review emphasizes benchmark-grounded, deployment-relevant studies aligned with the mission ontology."


def _limitations(result: Dict[str, Any]) -> List[str]:
    gap_intelligence = result.get("gap_intelligence") or {}
    governance = result.get("governance_artifacts") or {}
    bench = result.get("benchmark_intelligence") or {}
    limitations: List[str] = []
    limitations.extend(_bullets_from_value((gap_intelligence or {}).get("summary_markdown") or "", limit=6))
    limitations.extend(_bullets_from_value((bench or {}).get("benchmark_risks") or [], limit=6))
    for artifact in governance.values():
        publication_safe = (artifact or {}).get("publication_safe") or {}
        limitations.extend(_bullets_from_value(publication_safe.get("scientific_limitations") or [], limit=6))
    deduped: List[str] = []
    seen = set()
    for item in limitations:
        key = re.sub(r"\s+", " ", item.lower()).strip()
        if key and key not in seen:
            seen.add(key)
            deduped.append(item)
    return deduped[:10]


def _section(title: str, body: str) -> str:
    return f"## {title}\n{body.strip()}\n"


def _numbered_section(index: int, title: str, body: str) -> str:
    return f"## {index}. {title}\n{body.strip()}\n"


def _profile_preface_text(profile: str) -> str:
    return ""


def _safe_int(value: Any) -> int:
    try:
        return int(float(str(value or "0").strip()))
    except Exception:
        return 0


def _safe_float(value: Any) -> float:
    try:
        return float(str(value or "0").strip())
    except Exception:
        return 0.0


def _word_tokens(text: str) -> List[str]:
    return [w for w in re.findall(r"[a-z]{4,}", (text or "").lower())]


def _ordered_unique(items: List[str]) -> List[str]:
    out: List[str] = []
    seen = set()
    for item in items:
        norm = re.sub(r"\s+", " ", (item or "").strip().lower())
        if not norm or norm in seen:
            continue
        seen.add(norm)
        out.append((item or "").strip())
    return out


def _topic_alignment_score(text: str, topic: str) -> float:
    topic_tokens = set(_word_tokens(topic)) - {"with", "using", "based", "study", "research", "system", "framework"}
    if not topic_tokens:
        return 0.0
    text_tokens = set(_word_tokens(text))
    return round(len(topic_tokens & text_tokens) / max(len(topic_tokens), 1), 3)


def _compose_section(paragraph: str = "", bullets: List[str] | None = None, *, fallback: str) -> str:
    parts: List[str] = []
    cleaned = (paragraph or "").strip()
    if cleaned:
        parts.append(cleaned)
    if bullets:
        filtered_bullets = [
            b
            for b in bullets
            if str(b).strip() and not (cleaned and _texts_overlap(cleaned, b))
        ]
        bullet_block = _format_bullets(filtered_bullets, empty="")
        if bullet_block:
            parts.append(bullet_block)
    return "\n\n".join(parts).strip() or fallback


def _cluster_bullets(refs: List[Dict[str, Any]], topic: str, *, limit: int = 6) -> List[str]:
    grouped: Dict[str, Dict[str, Any]] = {}
    for ref in refs:
        label = _clean_visible_text(
            ref.get("methodology_family")
            or ref.get("methodology")
            or ref.get("dominant_benchmark_family")
            or ""
        )
        if not label:
            continue
        title = _trim(str(ref.get("title") or ""), 90)
        entry = grouped.setdefault(label, {"count": 0, "alignment": [], "titles": []})
        entry["count"] += 1
        entry["alignment"].append(
            _topic_alignment_score(
                f"{ref.get('title', '')} {ref.get('summary', '')} {label}",
                topic,
            )
        )
        if title and len(entry["titles"]) < 2:
            entry["titles"].append(title)
    ranked = sorted(
        grouped.items(),
        key=lambda item: (-item[1]["count"], -sum(item[1]["alignment"]) / max(len(item[1]["alignment"]), 1), item[0].lower()),
    )
    bullets: List[str] = []
    for label, payload in ranked[:limit]:
        avg_alignment = sum(payload["alignment"]) / max(len(payload["alignment"]), 1)
        examples = "; ".join(payload["titles"][:2])
        tail = f" Representative studies: {examples}." if examples else ""
        bullets.append(
            f"{label}: {payload['count']} papers define this research strand with mean mission alignment {avg_alignment:.2f}.{tail}"
        )
    return bullets


def _citation_intelligence_bullets(refs: List[Dict[str, Any]], *, limit: int = 6) -> List[str]:
    if not refs:
        return []
    citations = [_safe_int(ref.get("citations")) for ref in refs]
    venues = _ordered_unique([str(ref.get("venue") or ref.get("journal") or "").strip() for ref in refs if str(ref.get("venue") or ref.get("journal") or "").strip()])
    top_refs = sorted(refs, key=lambda ref: _safe_int(ref.get("citations")), reverse=True)[:3]
    bullets = [
        f"The evidence base contains {len(refs)} ranked references with a mean citation count of {sum(citations) / max(len(citations), 1):.1f}."
    ]
    if venues:
        bullets.append("The most visible publication venues include " + ", ".join(venues[:5]) + ".")
    for ref in top_refs:
        bullets.append(
            f"{_trim(str(ref.get('title') or ''), 110)} is one of the strongest citation anchors with {_safe_int(ref.get('citations'))} citations."
        )
    return bullets[:limit]


def _dataset_benchmark_bullets(
    refs: List[Dict[str, Any]],
    benchmark_intelligence: Dict[str, Any],
    benchmark_lock: Dict[str, Any],
    *,
    limit: int = 8,
) -> List[str]:
    datasets = _ordered_unique(
        [str(item).strip() for ref in refs for item in list(ref.get("mentioned_datasets") or []) if str(item).strip()]
    )
    metrics = _ordered_unique(
        [str(item).strip() for ref in refs for item in list(ref.get("reported_metrics") or []) if str(item).strip()]
    )
    baselines = _ordered_unique(
        [
            str(x).strip()
            for x in list((benchmark_intelligence or {}).get("mandatory_baselines") or [])
            if str(x).strip()
            and not any(
                bad in str(x).lower()
                for bad in ("networking", "queueing", "logistics", "throughput-only", "generic traffic")
            )
        ]
    )
    risks = _ordered_unique([str(x).strip() for x in list((benchmark_intelligence or {}).get("benchmark_risks") or []) if str(x).strip()])
    bullets: List[str] = []
    if datasets:
        bullets.append("Observed dataset anchors include " + ", ".join(datasets[:5]) + ".")
    if metrics:
        bullets.append("Frequently reported evaluation metrics include " + ", ".join(metrics[:6]) + ".")
    if baselines:
        bullets.append("Mandatory benchmark baselines should include " + ", ".join(baselines[:5]) + ".")
    if risks:
        bullets.append("Benchmark risks requiring mitigation include " + "; ".join(risks[:4]) + ".")
    family = _clean_visible_text(benchmark_lock)
    if family and not any(
        bad in family.lower()
        for bad in ("networking", "queueing", "logistics", "mission native", "multimodal_ai", "unresolved")
    ):
        bullets.append(f"Evaluation should follow domain-native protocols aligned with {family}.")
    return bullets[:limit]


def _semantic_concept_bullets(
    topic: str,
    problem_lock: Dict[str, Any],
    gap_lock: Dict[str, Any],
    refs: List[Dict[str, Any]],
    *,
    limit: int = 8,
) -> List[str]:
    counter: Counter[str] = Counter()
    for token in list((problem_lock or {}).get("problem_tokens") or []) + list((gap_lock or {}).get("gap_tokens") or []):
        if str(token).strip():
            counter[str(token).replace("_", " ").strip().lower()] += 3
    for token in _word_tokens(topic):
        counter[token] += 2
    for ref in refs[:12]:
        for field in (
            str(ref.get("methodology_family") or ""),
            str(ref.get("dominant_benchmark_family") or ""),
            str(ref.get("venue") or ""),
        ):
            for token in _word_tokens(field):
                counter[token] += 1
    concepts = [term.replace("_", " ").title() for term, _ in counter.most_common(limit)]
    bullets = [f"Core semantic concepts recurring across the evidence graph include {', '.join(concepts[:6])}." if concepts else ""]
    if (problem_lock or {}).get("statement"):
        bullets.append(f"The problem statement lock is centered on {_trim(str(problem_lock.get('statement') or ''), 180)}")
    if (gap_lock or {}).get("summary"):
        bullets.append(f"The semantic gap lock emphasizes {_trim(str(gap_lock.get('summary') or ''), 180)}")
    return [b for b in bullets if b][:limit]


def _cross_domain_bullets(result: Dict[str, Any], refs: List[Dict[str, Any]], *, limit: int = 6) -> List[str]:
    selected_domains = [str(x).strip() for x in list(result.get("selected_domains") or []) if str(x).strip()]
    routed_agents = [str(x).replace("_", " ").strip() for x in list(result.get("routed_domain_agents") or []) if str(x).strip()]
    domains = _ordered_unique(selected_domains + routed_agents)
    deployment = _clean_visible_text(result.get("deployment_family_lock") or {})
    environment = _clean_visible_text(result.get("operational_environment_lock") or {})
    methods = _ordered_unique(
        [str(ref.get("methodology_family") or "").strip() for ref in refs if str(ref.get("methodology_family") or "").strip()]
    )
    bullets: List[str] = []
    if domains:
        bullets.append("The study touches adjacent knowledge areas spanning " + ", ".join(domains[:5]) + ".")
    if deployment:
        bullets.append(f"Deployment realism connects the research program to {deployment}.")
    if environment:
        bullets.append(f"The operational environment acts as the bridge between scientific design and field adoption: {environment}.")
    if methods:
        bullets.append("Cross-domain transfer is most visible in methodology families such as " + ", ".join(methods[:4]) + ".")
    return bullets[:limit]


def _methodology_realism_bullets(
    topic: str,
    result: Dict[str, Any],
    refs: List[Dict[str, Any]],
    *,
    limit: int = 15,
) -> List[str]:
    methodology_lock = result.get("methodology_signature_lock") or {}
    env_lock = result.get("operational_environment_lock") or {}
    infra_lock = result.get("infrastructure_assumptions_lock") or {}
    benchmark_lock = result.get("benchmark_family_lock") or {}
    deployment_lock = result.get("deployment_family_lock") or {}
    constraints = _clean_visible_text(result.get("constraints", ""))
    family = ""
    try:
        from config.orion_x_domain_registry import resolve_domain_family

        family = resolve_domain_family(topic)
    except Exception:
        family = ""

    domain_specific: Dict[str, List[str]] = {
        "medical_imaging": [
            "Data acquisition should align MRI, CT, pathology, or longitudinal imaging streams with clinical workflow metadata and site-specific quality controls.",
            "Preprocessing should standardize modality harmonization, artifact suppression, intensity normalization, and lesion-localized region preparation.",
            "Feature extraction should combine spatial imaging structure, radiomic biomarkers, and clinically relevant progression cues rather than raw image embeddings alone.",
            "Domain-native modeling should support multimodal diagnostic or prognostic inference with calibrated uncertainty and clinical review hooks.",
            "Deployment integration should respect DICOM/PACS interoperability, review latency limits, and human-in-the-loop escalation rules.",
        ],
        "energy_systems": [
            "Data acquisition should combine SCADA, PMU, topology, outage, and market signals under power-system synchronization constraints.",
            "Modeling should remain grid-topology-aware and respect dispatch, stability, and renewable intermittency constraints.",
            "Robustness analysis should test fault propagation, islanding conditions, and cyber-physical disturbance scenarios.",
            "Deployment integration should account for control-room latency, edge/cloud coordination, and safe fallback behavior under infrastructure stress.",
        ],
        "legal_governance": [
            "Data acquisition should align statutes, precedent corpora, citation graphs, and jurisdiction-specific procedural metadata.",
            "Preprocessing should preserve citation structure, legal hierarchy, temporal amendments, and contradiction signals across documents.",
            "Reasoning should remain precedent-aware, statute-aware, and jurisdiction-consistent rather than generic text classification.",
            "Deployment integration should preserve auditability, explanation traceability, and legal-review escalation before downstream action.",
        ],
        "ocean_marine": [
            "Data acquisition should combine vessel telemetry, buoy observations, remote sensing, and geospatial ocean state variables under sparse marine coverage.",
            "Modeling should remain geospatially coherent, climate-aware, and resilient to communication instability across maritime operations.",
            "Robustness analysis should examine route disruption, salinity or wave-state shift, and intermittent sensor dropout.",
            "Deployment integration should support edge/cloud coordination across constrained maritime networks and field survivability requirements.",
        ],
        "cybersecurity": [
            "Data acquisition should fuse alerts, telemetry, entity relationships, and temporal attack-path evidence under high-volume event streams.",
            "Modeling should remain adversary-aware, sequence-aware, and compatible with zero-trust or analyst-triage workflows.",
            "Failure recovery should include containment, escalation, and safe degradation paths rather than single-shot alert scoring.",
            "Deployment integration should support real-time scoring, analyst review loops, and infrastructure containment policies.",
        ],
        "construction_infrastructure": [
            "Data acquisition should integrate structural sensing, inspection imagery, maintenance logs, and subsurface or asset-condition signals tied to the built environment.",
            "Modeling should remain topology-aware and condition-aware, reflecting lifecycle degradation, geotechnical variability, or safety-critical failure propagation.",
            "Deployment integration should account for field reliability, operator inspection loops, and maintenance or shutdown constraints.",
        ],
    }

    method_name = _clean_visible_text(methodology_lock)
    env_name = _clean_visible_text(env_lock)
    infra_name = _clean_visible_text(infra_lock)
    benchmark_name = _clean_visible_text(benchmark_lock)
    deploy_name = _clean_visible_text(deployment_lock)
    reported_metrics = _ordered_unique(
        [str(item).strip() for ref in refs for item in list(ref.get("reported_metrics") or []) if str(item).strip()]
    )
    mentioned_datasets = _ordered_unique(
        [str(item).strip() for ref in refs for item in list(ref.get("mentioned_datasets") or []) if str(item).strip()]
    )

    bullets = list(domain_specific.get(family, []))
    bullets.extend(
        [
            f"Data acquisition should collect mission-native sources for {topic} rather than semantically adjacent proxy data.",
            "Preprocessing should define cleaning, normalization, alignment, missing-data handling, and label-quality controls before model construction.",
            "Feature engineering or signal extraction should preserve domain structure, temporal dependence, graph relationships, or multimodal coupling where the evidence base supports it.",
            f"The core modeling strategy should remain grounded in {method_name or 'the problem-native methodology family'} with explicit reasoning, scoring, and validation stages.",
            "Graph, multimodal, or temporal reasoning layers should only be used where they address the documented scientific gap and operational constraints.",
            "Uncertainty calibration should quantify confidence, support fallback decisions, and expose low-trust cases for human review.",
            "Robustness strategy should evaluate subgroup shift, perturbation stress, rare-event failure, and cross-site or cross-environment degradation.",
            "Deployment-aware optimization should balance accuracy with latency, memory, throughput, communication, and operator-acceptance constraints.",
            "Scalability architecture should separate data ingestion, model serving, monitoring, and recovery pathways across realistic workload growth.",
            "Explainability should connect predictions to domain variables, benchmark outcomes, and decision-relevant evidence anchors.",
            "Failure recovery mechanisms should define safe degradation, alerting, rollback, or human-escalation behavior under model uncertainty or infrastructure instability.",
            "Adversarial robustness should examine manipulation risk, contamination risk, and operational misuse scenarios relevant to the domain ecosystem.",
            "Out-of-distribution generalization should be tested against domain shift, sensor variation, benchmark transfer, and previously unseen operating regimes.",
            f"The evaluation protocol should stay tied to {benchmark_name or 'the benchmark ecosystem'} and report only task-compatible metrics.",
            f"Deployment integration should remain consistent with {deploy_name or env_name or 'the operational environment'} and its hardware, safety, and maintenance requirements.",
        ]
    )
    if mentioned_datasets:
        bullets.append("Representative datasets or evidence sources include " + ", ".join(mentioned_datasets[:4]) + ".")
    if reported_metrics:
        bullets.append("Primary evaluation should focus on metrics such as " + ", ".join(reported_metrics[:5]) + ".")
    if constraints:
        bullets.append(f"Operational constraints that shape the methodology include {constraints}.")
    if infra_name:
        bullets.append(f"Infrastructure realism should account for {infra_name}.")
    return _ordered_unique([b for b in bullets if b])[:limit]


def _gap_contract_bullets(gap_contract: Dict[str, Any], *, limit: int = 8) -> List[str]:
    bullets = [
        f"Current limitation: {gap_contract.get('current_limitation')}",
        f"Operational consequence: {gap_contract.get('operational_consequence')}",
        f"Scientific weakness: {gap_contract.get('scientific_weakness')}",
        f"Deployment impact: {gap_contract.get('deployment_impact')}",
        f"Unresolved challenge: {gap_contract.get('unresolved_challenge')}",
    ]
    bullets.extend(list(gap_contract.get("literature_failure_evidence") or [])[:3])
    return _ordered_unique([_trim(str(item or ""), 220) for item in bullets if str(item or "").strip()])[:limit]


def _blueprint_bullets(blueprint: Dict[str, Any], *, limit: int = 10) -> List[str]:
    bullets: List[str] = []
    for step in list(blueprint.get("steps") or [])[:6]:
        title = str(step.get("title") or "").strip()
        subtitle = str(step.get("subtitle") or "").strip()
        if title:
            bullets.append(f"{title}: {subtitle}".strip(": "))
    for touchpoint in list(blueprint.get("deployment_touchpoints") or [])[:3]:
        bullets.append(f"Deployment touchpoint: {touchpoint}")
    return _ordered_unique(bullets)[:limit]


def _literature_graph_bullets(graph: Dict[str, Any], *, limit: int = 6) -> List[str]:
    paper_count = _safe_int(graph.get("paper_count"))
    cluster_count = _safe_int(graph.get("cluster_count"))
    bullets = []
    if paper_count or cluster_count:
        bullets.append(
            f"The evidence graph contains {paper_count} paper nodes organized into {cluster_count} professional research clusters."
        )
    nodes = [node for node in list(graph.get("nodes") or []) if isinstance(node, dict) and node.get("type") == "paper"]
    for node in nodes[:3]:
        bullets.append(
            f"{_trim(str(node.get('title') or ''), 110)} links methodology {_trim(str(node.get('methodology') or ''), 80)} to benchmark ecosystem {_trim(str(node.get('benchmark_ecosystem') or ''), 80)}."
        )
    return _ordered_unique([b for b in bullets if b])[:limit]


def _dashboard_kpi_bullets(dashboard: Dict[str, Any], *, limit: int = 6) -> List[str]:
    bullets: List[str] = []
    for kpi in list(dashboard.get("kpis") or [])[:5]:
        if not isinstance(kpi, dict):
            continue
        bullets.append(
            f"{str(kpi.get('label') or '').strip()}: {_safe_float(kpi.get('value')):.2f}"
        )
    return _ordered_unique([b for b in bullets if b])[:limit]


def build_research_proposal_markdown(result: Dict[str, Any]) -> str:
    topic = str(result.get("topic", "Not specified"))
    refs = list(result.get("ranked_references") or result.get("literature_references") or [])
    gap_intelligence = result.get("gap_intelligence") or {}
    gap_contract = result.get("research_gap_contract") or {}
    gap_fallback = str((gap_intelligence or {}).get("summary_markdown") or "")
    mission = _clean_visible_text(result.get("mission", ""), gap_fallback=gap_fallback)
    goals = _clean_visible_text(result.get("goals", ""), gap_fallback=gap_fallback)
    constraints = _clean_visible_text(result.get("constraints", ""), gap_fallback=gap_fallback)
    gap = _first_paragraph(result.get("gap_dossier"), result.get("gap"), gap_fallback=gap_fallback, limit=1800)
    gap_summary = _first_paragraph(
        gap_contract.get("summary"),
        (gap_intelligence or {}).get("summary_markdown"),
        gap,
        gap_fallback=gap_fallback,
        limit=2200,
    )
    novelty = _first_distinct_paragraph(
        result.get("novelty"),
        result.get("novelty_validation"),
        gap_fallback=gap_fallback,
        limit=1800,
        exclude=[gap_summary],
    ) or _first_paragraph(result.get("novelty"), result.get("novelty_validation"), gap_fallback=gap_fallback, limit=1800)
    plan = _clean_visible_text(result.get("plan", ""), gap_fallback=gap_fallback)
    explain = _clean_visible_text(result.get("explainability_trace", ""), gap_fallback=gap_fallback)
    integrity = _clean_visible_text(result.get("integrity_report", ""), gap_fallback=gap_fallback)
    halluc = _clean_visible_text(result.get("hallucination_report", ""), gap_fallback=gap_fallback)
    council = _clean_visible_text(result.get("scientific_council", ""), gap_fallback=gap_fallback)
    reflection = _clean_visible_text(result.get("reflection", ""), gap_fallback=gap_fallback)
    lit_intel = result.get("literature_intelligence") or {}
    bench = result.get("benchmark_intelligence") or {}
    problem_lock = result.get("problem_statement_lock") or {}
    env_lock = result.get("operational_environment_lock") or {}
    infra_lock = result.get("infrastructure_assumptions_lock") or {}
    benchmark_lock = result.get("benchmark_family_lock") or {}
    deployment_lock = result.get("deployment_family_lock") or {}
    methodology_lock = result.get("methodology_signature_lock") or {}
    domain_intelligence = result.get("domain_intelligence") or {}
    methodology_blueprint = result.get("methodology_blueprint") or {}
    literature_graph = result.get("literature_graph") or {}
    literature_landscape = result.get("literature_landscape") or {}
    dashboard_contract = result.get("dashboard_contract") or {}
    evaluation = result.get("evaluation") or {}
    literature_dedicated = _clean_visible_text(
        str(result.get("literature_review_narrative") or ""), gap_fallback=gap_fallback
    )
    benchmark_dedicated = _clean_visible_text(
        str(result.get("dataset_benchmark_narrative") or ""), gap_fallback=gap_fallback
    )
    deployment_dedicated = _clean_visible_text(
        str(result.get("deployment_realism_narrative") or ""), gap_fallback=gap_fallback
    )
    stress_dedicated = _clean_visible_text(
        str(result.get("stress_testing_narrative") or ""), gap_fallback=gap_fallback
    )
    repro_dedicated = _clean_visible_text(
        str(result.get("reproducibility_narrative") or ""), gap_fallback=gap_fallback
    )
    verdict_dedicated = _clean_visible_text(
        str((result.get("output_summary_contract") or {}).get("conclusion_summary") or ""),
        gap_fallback=gap_fallback,
    )
    profile = str(result.get("report_profile") or infer_publication_profile(topic, result.get("ontology_lock")))
    limitations = _limitations(result)
    preface = _profile_preface_text(profile)
    abstract = " ".join(
        part
        for part in [
            f"This report examines {topic}.",
            _trim(_first_paragraph(problem_lock, goals, constraints, limit=360, gap_fallback=gap_fallback), 360),
            _trim(gap_summary, 360),
            _trim(plan, 420),
        ]
        if part
    ).strip()
    evaluation_bullets = _bullets_from_value(evaluation or {}, limit=8, gap_fallback=gap_fallback)
    gap_bullets = _ordered_unique(
        _gap_contract_bullets(gap_contract, limit=8)
        + _bullets_from_value((gap_intelligence or {}).get("structured_gaps") or (gap_intelligence or {}).get("summary_markdown") or gap, limit=8, gap_fallback=gap_fallback)
    )[:8]
    architecture_bullets = _ordered_unique(
        _blueprint_bullets(methodology_blueprint, limit=10)
        + _bullets_from_value([methodology_lock, deployment_lock, env_lock, infra_lock], limit=10, gap_fallback=gap_fallback)
    )[:12]
    benchmark_bullets = _dataset_benchmark_bullets(refs, bench, benchmark_lock, limit=10)
    if benchmark_dedicated:
        benchmark_bullets = [benchmark_dedicated] + [b for b in benchmark_bullets if b != benchmark_dedicated][:9]
    cluster_bullets = _cluster_bullets(refs, topic, limit=8)
    citation_bullets = _citation_intelligence_bullets(refs, limit=8)
    semantic_bullets = _semantic_concept_bullets(topic, problem_lock, result.get("scientific_gap_lock") or {}, refs, limit=8)
    cross_domain_bullets = _cross_domain_bullets(result, refs, limit=8)
    methodology_bullets = _ordered_unique(
        _blueprint_bullets(methodology_blueprint, limit=10)
        + _methodology_realism_bullets(topic, result, refs, limit=15)
    )[:16]
    literature_graph_bullets = _literature_graph_bullets(literature_graph, limit=6)
    dashboard_bullets = _dashboard_kpi_bullets(dashboard_contract, limit=6)
    domain_header = "\n".join(
        [
            "### Domain Classification",
            f"- Primary Domain: {str(domain_intelligence.get('primary_domain') or domain_intelligence.get('scientific_domain') or 'Pending classification')}",
            f"- Secondary Domain: {str(domain_intelligence.get('secondary_domain') or domain_intelligence.get('scientific_domain') or 'Pending classification')}",
            f"- Subdomain: {str(domain_intelligence.get('subdomain') or domain_intelligence.get('subdomain_profile') or 'Pending classification')}",
            f"- Application Domain: {str(domain_intelligence.get('application_domain') or topic)}",
        ]
    )
    appendix_bullets = _bullets_from_value(
        [
            result.get("domain_requirements") or {},
            result.get("combined_constraints_profile") or {},
        ],
        limit=10,
        gap_fallback=gap_fallback,
    )
    objective_bullets = _ordered_unique(
        _bullets_from_value(goals, limit=4, gap_fallback=gap_fallback)
        + gap_bullets[:2]
        + benchmark_bullets[:2]
    )
    if len(objective_bullets) < 4:
        objective_bullets.extend(
            [
                "Formalize the domain problem with benchmark-valid scientific objectives.",
                "Design a methodology that links evidence synthesis, model design, and deployment realism.",
                "Evaluate the resulting system under stress, uncertainty, and translational constraints.",
            ]
        )
    research_questions = [
        f"How can {topic.lower()} be modeled under the stated operational and scientific constraints?",
        "Which benchmark and validation strategy best separates scientifically credible gains from superficial improvements?",
        "Which deployment and robustness assumptions most strongly govern translational success?",
    ]
    gap_analysis_bullets = _ordered_unique(gap_bullets + limitations[:4])[:8]
    hypotheses = [
        f"A mission-native architecture for {topic.lower()} will outperform generic baselines once benchmark lineage and deployment constraints are enforced.",
        "Evidence quality will improve when high-authority sources, methodology families, and benchmark-valid studies are jointly prioritized.",
        "The dominant failure modes are likely to emerge from the current scientific gap profile rather than from raw model capacity alone.",
    ]
    future_bullets = limitations[:5] or [
        "Expand the evidence base with stronger benchmark coverage and more recent deployment studies.",
        "Stress-test the proposed framework against realistic operational perturbations and cross-site shift.",
        "Tighten the coupling between theoretical assumptions and validation design.",
    ]
    key_findings = _ordered_unique(
        [
            _trim(_first_paragraph(problem_lock, limit=180, gap_fallback=gap_fallback), 180),
            _trim(_first_paragraph((gap_intelligence or {}).get("summary_markdown"), limit=180, gap_fallback=gap_fallback), 180),
            citation_bullets[0] if citation_bullets else "",
            cluster_bullets[0] if cluster_bullets else "",
            benchmark_bullets[0] if benchmark_bullets else "",
        ]
    )

    sections: List[str] = [f"# {topic}\n", f"{domain_header}\n"]
    section_specs = [
        (1, "Title", topic),
        (
            2,
            "Research Statement",
            _compose_section(
                f"{preface} {_first_paragraph(problem_lock, goals, mission, limit=900, gap_fallback=gap_fallback)}".strip(),
                _bullets_from_value([constraints, env_lock], limit=4, gap_fallback=gap_fallback),
                fallback=f"{preface} This research statement defines a mission-native scientific program for {topic}.",
            ),
        ),
        (
            3,
            "Executive Summary",
            _compose_section(
                abstract,
                _ordered_unique(
                    [
                        _trim(_clean_visible_text(result.get("impact_estimate", ""), gap_fallback=gap_fallback), 220),
                        _trim(_clean_visible_text(result.get("publication_readiness", ""), gap_fallback=gap_fallback), 220),
                    ]
                )[:3],
                fallback=f"This report delivers an in-depth scientific synthesis for {topic} grounded in literature, benchmark logic, and deployment realism.",
            ),
        ),
        (
            4,
            "Problem Overview",
            _compose_section(
                _first_paragraph(problem_lock, constraints, limit=1600, gap_fallback=gap_fallback),
                _bullets_from_value([goals, constraints], limit=6, gap_fallback=gap_fallback),
                fallback=f"The problem overview centers on defining a rigorous and operationally credible path for {topic}.",
            ),
        ),
        (
            5,
            "Background Context",
            _compose_section(
                _first_paragraph(mission, result.get("domain_requirements"), env_lock, limit=1800, gap_fallback=gap_fallback),
                _bullets_from_value([result.get("domain_requirements") or {}, env_lock, infra_lock], limit=8, gap_fallback=gap_fallback),
                fallback=f"The background context is defined by the mission scope, its operational environment, and the relevant infrastructure assumptions for {topic}.",
            ),
        ),
        (
            6,
            "Existing Research Landscape",
            _compose_section(
                _first_paragraph(
                    (literature_landscape.get("literature_consensus") or ""),
                    _literature_review_text(refs, lit_intel, dedicated=literature_dedicated),
                    limit=1900,
                    gap_fallback=gap_fallback,
                ),
                _ordered_unique(
                    list(literature_landscape.get("scientific_trends") or [])
                    + list(literature_landscape.get("dominant_methodologies") or [])
                    + list(literature_landscape.get("benchmark_evolution") or [])
                    + list(literature_landscape.get("deployment_ecosystems") or [])
                    + citation_bullets[:4]
                )[:8],
                fallback="The existing research landscape combines high-authority studies, recent benchmark-driven experiments, and domain-specific deployment observations.",
            ),
        ),
        (
            7,
            "Current Limitations in Existing Approaches",
            _compose_section(
                _first_paragraph((gap_intelligence or {}).get("summary_markdown"), gap, limit=1800, gap_fallback=gap_fallback),
                limitations[:8],
                fallback="Existing approaches remain constrained by benchmark mismatch, limited deployment realism, and insufficient evidence around operational failure modes.",
            ),
        ),
        (
            8,
            "Research Gap Analysis",
            _compose_section(
                gap_summary,
                gap_analysis_bullets,
                fallback="The research gap is defined by the unresolved methodological, benchmark, and deployment weaknesses that remain underexplored in the present literature.",
            ),
        ),
        (
            9,
            "Scientific Motivation",
            _compose_section(
                _first_distinct_paragraph(goals, novelty, limit=1600, gap_fallback=gap_fallback, exclude=[gap_summary]) or _first_paragraph(goals, novelty, limit=1600, gap_fallback=gap_fallback),
                _bullets_from_value([result.get("impact_estimate"), result.get("publication_readiness")], limit=4, gap_fallback=gap_fallback),
                fallback=f"The scientific motivation is to establish a trustworthy and testable research pathway for {topic}.",
            ),
        ),
        (
            10,
            "Objectives of the Study",
            _format_bullets(
                objective_bullets[:8],
                empty="The study objectives are to formalize the problem, validate mission-native benchmarks, and produce a deployable scientific framework.",
            ),
        ),
        (
            11,
            "Key Research Questions",
            _format_bullets(research_questions, empty="The central questions concern model validity, evidence sufficiency, and deployment fitness."),
        ),
        (
            12,
            "Hypothesis Generation",
            _format_bullets(hypotheses, empty="Hypotheses should connect methodological choices to benchmark-grounded gains and operational robustness."),
        ),
        (
            13,
            "Theoretical Foundations",
            _compose_section(
                _first_paragraph(methodology_lock, benchmark_lock, deployment_lock, limit=1800, gap_fallback=gap_fallback),
                _bullets_from_value([methodology_lock, benchmark_lock, deployment_lock, infra_lock], limit=8, gap_fallback=gap_fallback),
                fallback="Theoretical foundations should tie the proposed approach to the domain problem statement, benchmark lineage, and deployment constraints.",
            ),
        ),
        (
            14,
            "Literature Synthesis",
            ((_literature_review_text(refs, lit_intel, dedicated=literature_dedicated) + "\n\n" + _refs_compact(refs, limit=12)).strip()
             or "The literature synthesis should prioritize high-authority studies, methodology depth, and deployment-relevant findings."),
        ),
        (
            15,
            "Cross-Domain Relationship Analysis",
            _compose_section(
                _first_paragraph(result.get("ontology_alignment_summary"), limit=1600, gap_fallback=gap_fallback),
                cross_domain_bullets,
                fallback="Cross-domain relationships should be interpreted through shared constraints, transferable methodological components, and operational adjacency rather than generic semantic similarity.",
            ),
        ),
        (
            16,
            "Semantic Concept Mapping",
            _format_bullets(
                semantic_bullets,
                empty="Semantic concept mapping should connect problem tokens, gap tokens, and evidence anchors into a coherent domain vocabulary.",
            ),
        ),
        (
            17,
            "Citation Intelligence Analysis",
            _format_bullets(
                citation_bullets,
                empty="Citation intelligence should identify the most influential papers, venues, and recency-weighted evidence anchors in the corpus.",
            ),
        ),
        (
            18,
            "Methodology Comparison",
            _format_bullets(
                _ordered_unique(cluster_bullets + _blueprint_bullets(methodology_blueprint, limit=4))[:8],
                empty="Methodology comparison should distinguish dominant clusters, representative model families, and their degree of alignment with the mission topic.",
            ),
        ),
        (
            19,
            "Dataset and Benchmark Analysis",
            _format_bullets(
                benchmark_bullets,
                empty="Dataset and benchmark analysis should enumerate datasets, baselines, metrics, and the benchmark risks that matter most for the study.",
            ),
        ),
        (
            20,
            "Experimental Design Recommendations",
            _compose_section(
                _first_paragraph(evaluation, reflection, limit=1800, gap_fallback=gap_fallback),
                _ordered_unique(evaluation_bullets + benchmark_bullets[:3] + limitations[:2])[:8],
                fallback="Experimental design should align primary metrics, stress protocols, ablations, and deployment diagnostics with the benchmark family.",
            ),
        ),
        (
            21,
            "Proposed Framework / Architecture",
            _compose_section(
                _first_paragraph(methodology_blueprint.get("diagram_title"), plan, limit=5200, gap_fallback=gap_fallback),
                _ordered_unique(methodology_bullets + architecture_bullets)[:16],
                fallback="The proposed architecture should combine mission-native sensing, inference, reasoning, and deployment layers rather than a generic AI workflow.",
            ),
        ),
        (
            22,
            "Probabilistic Reasoning Analysis",
            _compose_section(
                _first_paragraph(reflection, result.get("semantic_consistency_signal"), limit=1600, gap_fallback=gap_fallback),
                [
                    f"Semantic consistency signal: {_safe_float(result.get('semantic_consistency_signal')):.3f}." if result.get("semantic_consistency_signal") not in (None, "") else "",
                    f"Reference support count: {len(refs)}.",
                    f"Mean citation strength: {sum(_safe_int(r.get('citations')) for r in refs) / max(len(refs), 1):.1f}.",
                ],
                fallback="Probabilistic reasoning should quantify how strongly the evidence base supports the proposed claims while acknowledging residual uncertainty and evidence sparsity.",
            ),
        ),
        (
            23,
            "Graph-Based Scientific Relationship Analysis",
            _compose_section(
                _first_paragraph(result.get("ontology_alignment_summary"), gap_contract.get("summary"), limit=1800, gap_fallback=gap_fallback),
                _ordered_unique(
                    literature_graph_bullets + [
                        f"Problem statement node: {_trim(str(problem_lock.get('statement') or ''), 140)}" if problem_lock.get("statement") else "",
                        f"Scientific gap node: {_trim(str((result.get('scientific_gap_lock') or {}).get('summary') or ''), 140)}" if (result.get("scientific_gap_lock") or {}).get("summary") else "",
                        f"Benchmark lineage node: {_clean_visible_text(benchmark_lock, gap_fallback=gap_fallback)}" if benchmark_lock else "",
                        f"Deployment lineage node: {_clean_visible_text(deployment_lock, gap_fallback=gap_fallback)}" if deployment_lock else "",
                    ]
                )[:6],
                fallback="Graph-based analysis should connect the problem statement, gap structure, benchmark lineage, and deployment pathway into an executable scientific dependency graph.",
            ),
        ),
        (
            24,
            "Novelty Analysis",
            _compose_section(
                _first_distinct_paragraph(novelty, result.get("novelty_validation"), limit=2000, gap_fallback=gap_fallback, exclude=[gap_summary]) or _first_paragraph(novelty, result.get("novelty_validation"), limit=2000, gap_fallback=gap_fallback),
                _bullets_from_value(result.get("novelty_validation") or {}, limit=6, gap_fallback=gap_fallback),
                fallback="Novelty should be judged by whether the proposed framework resolves a genuine scientific gap and introduces a distinct methodological or evaluative contribution.",
            ),
        ),
        (
            25,
            "Innovation Potential Assessment",
            _compose_section(
                _first_distinct_paragraph(result.get("impact_estimate"), novelty, limit=1800, gap_fallback=gap_fallback, exclude=[gap_summary]) or _first_paragraph(result.get("impact_estimate"), novelty, limit=1800, gap_fallback=gap_fallback),
                _bullets_from_value([result.get("impact_estimate"), result.get("publication_readiness")], limit=5, gap_fallback=gap_fallback),
                fallback="Innovation potential depends on the coupling between methodological distinctiveness, benchmark legitimacy, and real-world deployment value.",
            ),
        ),
        (
            26,
            "Feasibility Analysis",
            _compose_section(
                _first_paragraph(constraints, env_lock, infra_lock, limit=1800, gap_fallback=gap_fallback),
                _ordered_unique(dashboard_bullets + _bullets_from_value([constraints, env_lock, infra_lock], limit=8, gap_fallback=gap_fallback))[:8],
                fallback="Feasibility is governed by infrastructure limits, deployment assumptions, and the availability of benchmark-valid data and evaluation protocols.",
            ),
        ),
        (
            27,
            "Technical Challenges",
            _format_bullets(
                limitations[:8],
                empty="Technical challenges center on data quality, operational constraints, model robustness, and benchmark coverage.",
            ),
        ),
        (
            28,
            "Risk and Limitation Analysis",
            _compose_section(
                _first_paragraph(integrity, halluc, limit=1800, gap_fallback=gap_fallback),
                limitations[:10],
                fallback="Risk and limitation analysis should track evidence weakness, deployment fragility, and the boundary conditions under which scientific claims remain valid.",
            ),
        ),
        (
            29,
            "Ethical and Societal Considerations",
            _compose_section(
                _first_paragraph(constraints, council, limit=1600, gap_fallback=gap_fallback),
                _ordered_unique(
                    _bullets_from_value(
                        [
                            constraints,
                            result.get("publication_readiness"),
                            result.get("impact_estimate"),
                        ],
                        limit=6,
                        gap_fallback=gap_fallback,
                    )
                )[:6],
                fallback="Ethical and societal analysis should address safety, fairness, traceability, privacy, and the downstream consequences of deploying the proposed system.",
            ),
        ),
        (
            30,
            "Scalability Considerations",
            _compose_section(
                _first_paragraph(infra_lock, result.get("combined_constraints_profile"), limit=1800, gap_fallback=gap_fallback),
                _bullets_from_value([infra_lock, result.get("combined_constraints_profile") or {}], limit=8, gap_fallback=gap_fallback),
                fallback="Scalability considerations should cover data growth, throughput, multi-site deployment, and robustness under larger operational loads.",
            ),
        ),
        (
            31,
            "Computational Requirements",
            _compose_section(
                _first_paragraph(infra_lock, constraints, limit=1600, gap_fallback=gap_fallback),
                _bullets_from_value([infra_lock, constraints], limit=8, gap_fallback=gap_fallback),
                fallback="Computational requirements should document training and inference budgets, latency envelopes, memory demands, and deployment hardware assumptions.",
            ),
        ),
        (
            32,
            "Future Research Directions",
            _format_bullets(
                future_bullets,
                empty="Future work should deepen the benchmark program, broaden deployment evidence, and close the remaining scientific gaps.",
            ),
        ),
        (
            33,
            "Interdisciplinary Expansion Opportunities",
            _format_bullets(
                cross_domain_bullets or [
                    "Interdisciplinary extension should connect domain science, systems engineering, and evaluation methodology.",
                    "Adjacent research ecosystems can contribute stronger baselines, richer datasets, and complementary operational assumptions.",
                ],
                empty="Interdisciplinary expansion should emerge from mission-adjacent fields rather than from generic domain drift.",
            ),
        ),
        (
            34,
            "Scientific Impact Analysis",
            _compose_section(
                _first_paragraph(result.get("impact_estimate"), result.get("publication_readiness"), limit=1800, gap_fallback=gap_fallback),
                citation_bullets[:3],
                fallback="Scientific impact depends on whether the study closes a real gap, improves benchmark validity, and can support reproducible downstream work.",
            ),
        ),
        (
            35,
            "Industrial / Real-World Applications",
            _compose_section(
                deployment_dedicated or _first_paragraph(env_lock, deployment_lock, goals, limit=1800, gap_fallback=gap_fallback),
                _ordered_unique(
                    _bullets_from_value([deployment_lock, env_lock, goals], limit=6, gap_fallback=gap_fallback)
                )[:6],
                fallback="Real-world application should be framed through the target operational environment, its decision loop, and the measurable utility expected from deployment.",
            ),
        ),
        (
            36,
            "Trend Forecasting and Future Evolution",
            _compose_section(
                _first_paragraph(result.get("publication_readiness"), result.get("impact_estimate"), limit=1600, gap_fallback=gap_fallback),
                [
                    f"The evidence base is recency-biased toward {min((_safe_int(r.get('published')) for r in refs if _safe_int(r.get('published'))), default=0)}-{max((_safe_int(r.get('published')) for r in refs if _safe_int(r.get('published'))), default=0)} publications." if refs else "",
                    future_bullets[0] if future_bullets else "",
                    future_bullets[1] if len(future_bullets) > 1 else "",
                ],
                fallback="Future evolution is likely to be shaped by stronger deployment-aware benchmarks, broader evidence coverage, and more explicit uncertainty analysis.",
            ),
        ),
        (
            37,
            "Confidence and Uncertainty Analysis",
            _compose_section(
                _first_paragraph(reflection, result.get("semantic_consistency_signal"), limit=1600, gap_fallback=gap_fallback),
                [
                    f"Ranked reference count: {len(refs)}.",
                    f"Mean citation count: {sum(_safe_int(r.get('citations')) for r in refs) / max(len(refs), 1):.1f}.",
                    f"Semantic consistency signal: {_safe_float(result.get('semantic_consistency_signal')):.3f}." if result.get("semantic_consistency_signal") not in (None, "") else "",
                ],
                fallback="Confidence is strongest where literature support, benchmark validity, and mission alignment converge; uncertainty remains where evidence is sparse or operational realism is weak.",
            ),
        ),
        (
            38,
            "Validation Strategy",
            _compose_section(
                stress_dedicated or _first_paragraph(evaluation, bench, limit=1800, gap_fallback=gap_fallback),
                _ordered_unique(evaluation_bullets + benchmark_bullets[:4])[:8],
                fallback="Validation should combine benchmark-native primary metrics, ablations, stress tests, and deployment diagnostics under leakage-safe evaluation protocols.",
            ),
        ),
        (
            39,
            "Key Insights and Findings",
            _format_bullets(
                key_findings,
                empty="The strongest findings should summarize the dominant gap, leading methodology cluster, benchmark requirement, and deployment implication.",
            ),
        ),
        (
            40,
            "Final Conclusion",
            verdict_dedicated
            or f"The report concludes that {topic} should be pursued through domain-native methodology, benchmark-valid evaluation, and deployment-aware evidence anchored in the identified scientific gaps within {str(domain_intelligence.get('primary_domain') or domain_intelligence.get('scientific_domain') or 'the target domain')}.",
        ),
        (
            41,
            "References",
            _refs_compact(refs, limit=24),
        ),
        (
            42,
            "Appendix",
            _compose_section(
                repro_dedicated
                or _first_paragraph(result.get("combined_constraints_profile"), result.get("domain_requirements"), limit=1600, gap_fallback=gap_fallback),
                appendix_bullets,
                fallback="The appendix should archive reproducibility configuration, constraints, and supporting methodological details that inform the main manuscript.",
            ),
        ),
        (
            43,
            "Semantic Trace Summary",
            _compose_section(
                _first_paragraph(result.get("ontology_alignment_summary"), problem_lock, result.get("scientific_gap_lock"), limit=1800, gap_fallback=gap_fallback),
                _bullets_from_value([result.get("ontology_alignment_summary"), problem_lock, result.get("scientific_gap_lock")], limit=6, gap_fallback=gap_fallback),
                fallback="The semantic trace shows how the mission statement, scientific gap, benchmark logic, and deployment assumptions connect into a coherent research trajectory.",
            ),
        ),
        (
            44,
            "Novelty Integrity Summary",
            _compose_section(
                _first_paragraph(result.get("novelty_validation"), result.get("methodology_reuse_report"), limit=1800, gap_fallback=gap_fallback),
                _bullets_from_value([result.get("novelty_validation"), result.get("methodology_reuse_report")], limit=8, gap_fallback=gap_fallback),
                fallback="Novelty integrity requires contributions to remain distinct from prior methodology signatures and grounded in a real unresolved scientific gap.",
            ),
        ),
        (
            45,
            "Autonomous Reasoning Summary",
            _compose_section(
                _first_paragraph(reflection, explain, limit=1800, gap_fallback=gap_fallback),
                _bullets_from_value([reflection, explain], limit=6, gap_fallback=gap_fallback),
                fallback="Autonomous reasoning should summarize the strongest evidence-backed inferences, the key explanatory traces, and the major remaining uncertainties.",
            ),
        ),
        (
            46,
            "Swarm Consensus Summary",
            _compose_section(
                _first_paragraph(result.get("swarm_evidence"), council, limit=1800, gap_fallback=gap_fallback),
                _bullets_from_value([result.get("swarm_evidence"), council], limit=8, gap_fallback=gap_fallback),
                fallback="Swarm consensus should emphasize convergent judgments across analytical views, especially where evidence anchors and methodology comparisons agree.",
            ),
        ),
        (
            47,
            "Graph Intelligence Summary",
            _compose_section(
                _first_paragraph(result.get("ontology_alignment_summary"), result.get("problem_statement_lock"), gap_contract.get("summary"), limit=1800, gap_fallback=gap_fallback),
                _ordered_unique(literature_graph_bullets + semantic_bullets[:3] + cross_domain_bullets[:3])[:6],
                fallback="Graph intelligence should summarize the most important scientific nodes and links across problem formulation, evidence structure, and deployment lineage.",
            ),
        ),
        (
            48,
            "Research Opportunity Ranking",
            _format_bullets(
                _ordered_unique(gap_bullets[:3] + future_bullets[:3] + cluster_bullets[:2])[:8],
                empty="Research opportunities should be ranked by gap severity, evidence support, deployment relevance, and novelty potential.",
            ),
        ),
        (
            49,
            "Exploration Pathways",
            _format_bullets(
                _ordered_unique(future_bullets + cross_domain_bullets[:3] + benchmark_bullets[:2])[:8],
                empty="Exploration pathways should sequence benchmark strengthening, methodological refinement, and broader deployment validation.",
            ),
        ),
        (
            50,
            "Final Research Recommendation",
            _compose_section(
                _first_paragraph(plan, gap_contract.get("summary"), limit=1800, gap_fallback=gap_fallback),
                [
                    "Prioritize a domain-native framework that directly addresses the identified scientific gap.",
                    "Validate the study against benchmark-native baselines and realistic deployment constraints.",
                    "Use the strongest citation anchors and methodology clusters as the backbone of the first experimental program.",
                ],
                fallback=f"The final recommendation is to advance {topic} through a benchmark-grounded, deployment-aware, and scientifically disciplined research program with explicit validation milestones.",
            ),
        ),
    ]

    for index, title_text, body in section_specs:
        sections.append(_numbered_section(index, title_text, body))

    return apply_publication_naturalization(
        "\n".join(sections).strip(),
        topic,
        profile=profile,
        ontology_lock=result.get("ontology_lock"),
    )


def research_proposal_section_index() -> List[Dict[str, str]]:
    return [
        {"id": "1", "title": "Title", "role": "manuscript title and mission identity"},
        {"id": "2", "title": "Research Statement", "role": "publication-framed mission statement"},
        {"id": "3", "title": "Executive Summary", "role": "high-level contribution and readiness summary"},
        {"id": "4", "title": "Problem Overview", "role": "problem scope, goals, and constraints"},
        {"id": "5", "title": "Background Context", "role": "domain and operational background"},
        {"id": "6", "title": "Existing Research Landscape", "role": "authority-aware evidence overview"},
        {"id": "7", "title": "Current Limitations in Existing Approaches", "role": "limitations in prior work"},
        {"id": "8", "title": "Research Gap Analysis", "role": "unresolved scientific bottlenecks"},
        {"id": "9", "title": "Scientific Motivation", "role": "why the work matters scientifically"},
        {"id": "10", "title": "Objectives of the Study", "role": "concrete study objectives"},
        {"id": "11", "title": "Key Research Questions", "role": "primary research questions"},
        {"id": "12", "title": "Hypothesis Generation", "role": "testable hypotheses"},
        {"id": "13", "title": "Theoretical Foundations", "role": "problem-native theoretical framing"},
        {"id": "14", "title": "Literature Synthesis", "role": "integrated synthesis of ranked references"},
        {"id": "15", "title": "Cross-Domain Relationship Analysis", "role": "mission-adjacent scientific linkages"},
        {"id": "16", "title": "Semantic Concept Mapping", "role": "core concepts and ontology anchors"},
        {"id": "17", "title": "Citation Intelligence Analysis", "role": "citation, venue, and anchor analysis"},
        {"id": "18", "title": "Methodology Comparison", "role": "clustered methodology comparison"},
        {"id": "19", "title": "Dataset and Benchmark Analysis", "role": "datasets, metrics, baselines, and risks"},
        {"id": "20", "title": "Experimental Design Recommendations", "role": "recommended experimental program"},
        {"id": "21", "title": "Proposed Framework / Architecture", "role": "overall scientific architecture"},
        {"id": "22", "title": "Probabilistic Reasoning Analysis", "role": "evidence-weighted reasoning analysis"},
        {"id": "23", "title": "Graph-Based Scientific Relationship Analysis", "role": "graph view of problem and evidence"},
        {"id": "24", "title": "Novelty Analysis", "role": "novel contribution assessment"},
        {"id": "25", "title": "Innovation Potential Assessment", "role": "innovation and translational upside"},
        {"id": "26", "title": "Feasibility Analysis", "role": "practical feasibility and readiness"},
        {"id": "27", "title": "Technical Challenges", "role": "key technical obstacles"},
        {"id": "28", "title": "Risk and Limitation Analysis", "role": "risk and boundary conditions"},
        {"id": "29", "title": "Ethical and Societal Considerations", "role": "responsible research and deployment"},
        {"id": "30", "title": "Scalability Considerations", "role": "systems and scale analysis"},
        {"id": "31", "title": "Computational Requirements", "role": "compute and infrastructure needs"},
        {"id": "32", "title": "Future Research Directions", "role": "next-step research agenda"},
        {"id": "33", "title": "Interdisciplinary Expansion Opportunities", "role": "adjacent domain opportunities"},
        {"id": "34", "title": "Scientific Impact Analysis", "role": "impact on the field"},
        {"id": "35", "title": "Industrial / Real-World Applications", "role": "deployment and application framing"},
        {"id": "36", "title": "Trend Forecasting and Future Evolution", "role": "forward-looking field evolution"},
        {"id": "37", "title": "Confidence and Uncertainty Analysis", "role": "confidence bounds and uncertainty"},
        {"id": "38", "title": "Validation Strategy", "role": "validation and stress testing plan"},
        {"id": "39", "title": "Key Insights and Findings", "role": "high-value takeaways"},
        {"id": "40", "title": "Final Conclusion", "role": "overall scientific conclusion"},
        {"id": "41", "title": "References", "role": "ranked evidence list"},
        {"id": "42", "title": "Appendix", "role": "supporting methodological notes"},
        {"id": "43", "title": "Semantic Trace Summary", "role": "semantic provenance summary"},
        {"id": "44", "title": "Novelty Integrity Summary", "role": "novelty and reuse control summary"},
        {"id": "45", "title": "Autonomous Reasoning Summary", "role": "reasoning trace summary"},
        {"id": "46", "title": "Swarm Consensus Summary", "role": "multi-agent agreement summary"},
        {"id": "47", "title": "Graph Intelligence Summary", "role": "graph-derived scientific summary"},
        {"id": "48", "title": "Research Opportunity Ranking", "role": "ranked research opportunities"},
        {"id": "49", "title": "Exploration Pathways", "role": "recommended exploration paths"},
        {"id": "50", "title": "Final Research Recommendation", "role": "final actionable recommendation"},
    ]
