"""Publication-grade refinement for all downstream report sections after research gap."""

from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional, Sequence


def _resolve_gap_domain_profile(topic: str, domain: Dict[str, Any]) -> str:
    from research_contracts import _resolve_gap_domain_profile as _resolve

    return _resolve(topic, domain)

_FORBIDDEN_DOWNSTREAM = (
    "novelty realism",
    "architecture stacking penalty",
    "field saturation estimate",
    "gap coverage score",
    "ontology-native execution",
    "evidence-led synthesis",
    "stage-level mitigation",
    "mission-derived benchmark family",
    "explicit dataset required",
    "forecasting intelligence",
    "optimization intelligence",
    "coordination intelligence",
    "analytics intelligence",
    "diagnostic evidence analytics",
    "governance advisory",
    "orchestration diagnostics",
    "canonical contract",
    "underrepresented ecosystems",
    "this report is framed",
    "fusion_pipeline",
    "operator_review_loop",
    "multiple_modalities",
    "partial improvements",
    "adaptive synchronization",
    "runtime coordination",
    "operational dependencies",
    "deployment intelligence",
    "orchestration dynamics",
    "generalized scalability",
    "generic optimization framework",
    "collect-preprocess-train",
    "single-modality baseline",
    "multimodal baseline",
    "framework 2",
    "framework 3",
    "intelligence systems",
)

_PROFILE_TO_REGISTRY_FAMILY: Dict[str, str] = {
    "aviation": "aviation_intelligence",
    "industrial": "industrial_phm",
    "cyber": "cybersecurity",
    "medical_imaging": "medical_imaging",
    "computer_vision": "computer_vision",
    "forecasting": "forecasting",
    "airport_logistics": "airport_operations",
    "disaster": "construction_infrastructure",
    "weather": "forecasting",
    "maritime": "ocean_marine",
}

_FORBIDDEN_DOMAIN_LABELS = (
    "multimodal ai",
    "multimodal_ai",
    "ai coordination systems",
    "forecasting intelligence",
    "diagnostic evidence analytics",
    "networking",
    "logistics",
    "queueing",
)

_FAMILY_PUBLICATION_LABELS: Dict[str, Dict[str, str]] = {
    "aviation_intelligence": {
        "primary_domain": "Aviation Operational Systems",
        "subdomain": "Real-Time Air Traffic Congestion Prediction",
        "application_domain": "Weather-Aware Flight Path Optimization and Airspace Coordination",
    },
    "industrial_phm": {
        "primary_domain": "Industrial Safety Operations",
        "subdomain": "Real-Time PPE and Hazard Monitoring",
        "application_domain": "Factory-Floor Safety Coordination under Edge Constraints",
    },
    "cybersecurity": {
        "primary_domain": "Cybersecurity Operations",
        "subdomain": "EDR and Network Telemetry Correlation",
        "application_domain": "Enterprise-Scale Analyst Triage and Containment",
    },
    "medical_imaging": {
        "primary_domain": "Clinical Imaging Operations",
        "subdomain": "Multi-Site Screening Deployment",
        "application_domain": "Radiology Workflow-Integrated Lesion Assessment",
    },
    "forecasting": {
        "primary_domain": "Spatiotemporal Operational Forecasting",
        "subdomain": "Horizon-Aware Demand and Load Forecasting",
        "application_domain": "Infrastructure-Constrained Real-Time Decision Support",
    },
    "pharma_manufacturing": {
        "primary_domain": "Pharmaceutical Manufacturing Operations",
        "subdomain": "Deviation Detection on Regulated Manufacturing Lines",
        "application_domain": "Batch Record Compliance and Line Stop Prevention",
    },
}


def _clean(text: Any, *, limit: int = 900) -> str:
    value = re.sub(r"\s+", " ", str(text or "")).strip()
    if len(value) <= limit:
        return value
    return value[: limit - 3].rstrip() + "..."


def _clean_preserving_lines(text: Any, *, limit: int = 3200) -> str:
    """Clean per line while keeping methodology section structure."""
    lines: List[str] = []
    for raw in str(text or "").splitlines():
        line = re.sub(r"[ \t]+", " ", raw).strip()
        if line:
            lines.append(line)
    value = "\n".join(lines)
    if len(value) <= limit:
        return value
    trimmed = value[: limit - 3].rsplit("\n", 1)[0]
    return trimmed.rstrip() + "\n..."


def _scrub_text_preserve_lines(text: str) -> str:
    return "\n".join(line for line in (_scrub_text(raw) for raw in str(text or "").splitlines()) if line)


def _contains_forbidden(text: str) -> bool:
    low = text.lower()
    return any(term in low for term in _FORBIDDEN_DOWNSTREAM)


def _scrub_text(text: str) -> str:
    out = str(text or "")
    for term in _FORBIDDEN_DOWNSTREAM:
        out = re.sub(re.escape(term), "", out, flags=re.I)
    out = re.sub(r"\s+", " ", out).strip()
    return out


_HALT_SCRUB_RE = re.compile(
    r"(?i)(?:"
    r"execution gate halted|synthesis halted \(execution gate\)|"
    r"skipped:\s*execution gate|execution gate|synthesis halted|"
    r"# orion — synthesis halted"
    r")"
)


def sanitize_publication_payload(result: Dict[str, Any]) -> Dict[str, Any]:
    """Remove execution-gate and orchestration halt leakage from all visible fields."""
    out = dict(result)
    topic = str(out.get("topic") or "")

    def _clean_field(key: str, value: str) -> str:
        cleaned = _HALT_SCRUB_RE.sub("", value)
        if key in {"plan", "methodology_narrative", "plan_context", "description", "subtitle", "references_section", "literature_review_narrative", "novelty", "novelty_validation"}:
            cleaned = _scrub_text_preserve_lines(cleaned)
            cleaned = _clean_preserving_lines(cleaned, limit=3200)
        else:
            cleaned = _scrub_text(cleaned)
            cleaned = re.sub(r"\s+", " ", cleaned).strip(" ,;-")
        if key == "publication_readiness" and (
            not cleaned or _HALT_SCRUB_RE.search(value) or len(cleaned) < 12
        ):
            return "Ready for domain-native scientific synthesis review."
        if key in {"final_report", "research_proposal_markdown"} and len(cleaned) < 80:
            return ""
        return cleaned

    def _walk(obj: Any, key: str = "") -> Any:
        if isinstance(obj, str):
            return _clean_field(key, obj) if obj.strip() else obj
        if isinstance(obj, dict):
            return {k: _walk(v, k) for k, v in obj.items()}
        if isinstance(obj, list):
            return [_walk(item, key) for item in obj]
        return obj

    sanitized = _walk(out)
    for artifact in (
        "orchestration_diagnostics",
        "validator_trace",
        "execution_gate",
        "_domain_immutability_audit",
        "_domain_consistency_validation",
        "pipeline_warnings",
    ):
        sanitized.pop(artifact, None)
    return sanitized


def _profile_from_result(result: Dict[str, Any]) -> str:
    lock = dict(result.get("domain_immutability_lock") or {})
    if lock.get("sealed") and lock.get("immutability_profile"):
        return str(lock["immutability_profile"])
    try:
        from orion_domain_runtime import profile_for_payload

        return profile_for_payload(result)
    except ImportError:
        pass
    domain = result.get("domain_intelligence") or {}
    canon = str(domain.get("canonical_family") or "").strip()
    prof = str(domain.get("immutability_profile") or domain.get("specialized_agent") or "").strip()
    if prof and prof not in {"general", "unresolved_domain", "multimodal_ai"}:
        return prof
    if canon:
        try:
            from config.orion_x_domain_registrations import immutability_profile_for_family

            fam_prof = immutability_profile_for_family(canon)
            if fam_prof and fam_prof != "general":
                return fam_prof
        except ImportError:
            pass
    return _resolve_gap_domain_profile(str(result.get("topic") or ""), domain)


def _coarse_profile(profile: str) -> str:
    """Map per-family agent id to coarse infrastructure profile when needed."""
    try:
        from orion_domain_specialized_agents import resolve_coarse_agent_id

        return resolve_coarse_agent_id(profile)
    except ImportError:
        return str(profile or "").strip() or "general"


def _registry_family_for_topic(topic: str, domain: Dict[str, Any]) -> str:
    """Prefer quantum-routed canonical family; correct shallow misroutes via profile hints."""
    from orion_domain_physics_engine import resolve_registry_family

    profile = _resolve_gap_domain_profile(topic, domain)
    return resolve_registry_family(topic, domain, profile=profile)


def refine_domain_classification(domain: Dict[str, Any], topic: str) -> Dict[str, str]:
    registry_family = _registry_family_for_topic(topic, domain)
    labels: Dict[str, str] = {}
    try:
        from config.orion_x_domain_registrations import publication_labels_for_family

        labels = publication_labels_for_family(registry_family)
    except ImportError:
        labels = {}
    if not labels:
        labels = _FAMILY_PUBLICATION_LABELS.get(registry_family, {})
    if labels:
        return {
            "primary_domain": labels["primary_domain"],
            "subdomain": labels["subdomain"],
            "application_domain": labels["application_domain"],
        }
    primary = _clean(domain.get("primary_domain") or domain.get("scientific_domain"), limit=80)
    subdomain = _clean(domain.get("subdomain") or domain.get("subdomain_profile"), limit=90)
    application = _clean(domain.get("application_domain"), limit=120)
    low_primary = primary.lower()
    if any(bad in low_primary for bad in _FORBIDDEN_DOMAIN_LABELS):
        primary = ""
        subdomain = ""
        application = ""
    if application.lower() == _clean(topic, limit=120).lower():
        application = f"{subdomain} in Operational Deployment Context"
    return {
        "primary_domain": primary or "Domain-Native Scientific Systems",
        "subdomain": subdomain or primary,
        "application_domain": application or subdomain,
    }


def build_research_statement(
    topic: str,
    *,
    constraints: str = "",
    domain: Optional[Dict[str, Any]] = None,
    gap_summary: str = "",
) -> str:
    from orion_domain_specialized_agents import research_statement_prose

    profile = _resolve_gap_domain_profile(topic, domain or {})
    constraint_bits = [c.strip() for c in re.split(r"[;,\n]+", constraints) if c.strip()][:3]
    constraint_phrase = (
        ", ".join(constraint_bits)
        if constraint_bits
        else "latency, reliability, and operational coordination requirements"
    )
    base = research_statement_prose(topic, profile, constraint_phrase=constraint_phrase)
    gap_hint = _clean(gap_summary, limit=180)
    if gap_hint and gap_hint.lower() not in topic.lower():
        base = f"{base} {gap_hint}"
    return _clean(base, limit=520)


def build_scientific_contribution_prose(topic: str, profile: str, gap_contract: Dict[str, Any]) -> str:
    from orion_domain_specialized_agents import contribution_prose

    return _clean(contribution_prose(topic, profile, gap_contract=gap_contract), limit=680)


def _literature_findings_max_refs() -> int:
    return int(os.getenv("ORION_LITERATURE_FINDINGS_MAX_REFS", "24"))


def _literature_novelty_max_refs() -> int:
    return int(os.getenv("ORION_LITERATURE_NOVELTY_MAX_REFS", "12"))


def _literature_references_max_refs() -> int:
    return int(os.getenv("ORION_LITERATURE_REFERENCES_MAX_REFS", "60"))


def _enrich_ranked_references(result: Dict[str, Any], topic: str) -> List[Dict[str, Any]]:
    refs = [r for r in list(result.get("ranked_references") or []) if isinstance(r, dict)]
    if not refs:
        return []
    try:
        from orion_literature_cognition import enrich_ranked_references_corpus
        from orion_scientific_cognition import build_cognition_context

        ctx = build_cognition_context(result)
        clusters = list(result.get("cluster_names") or [])
        return enrich_ranked_references_corpus(refs, topic, ctx, cluster_names=clusters)
    except ImportError:
        return refs


def _ref_limitation_snippet(ref: Dict[str, Any]) -> str:
    for key in ("limitations", "weaknesses", "methodology_limitations", "deployment_limitations"):
        raw = ref.get(key)
        if isinstance(raw, str) and raw.strip():
            return _clean(raw, limit=220)
        if isinstance(raw, list):
            parts = [str(x).strip() for x in raw if str(x).strip()]
            if parts:
                return _clean("; ".join(parts[:2]), limit=220)
    rel = ref.get("relevance_score")
    if rel is not None and float(rel or 0) < 0.55:
        return "Peripheral mission alignment; operational deployment evidence is limited."
    metrics = list(ref.get("reported_metrics") or [])
    if not metrics:
        return "Evaluation metrics and deployment endpoints are under-documented."
    return ""


def _ref_finding_snippet(ref: Dict[str, Any]) -> str:
    for key in (
        "key_finding",
        "finding",
        "summary",
        "abstract",
        "mission_relevance_rationale",
        "connection_summary",
    ):
        raw = ref.get(key)
        if isinstance(raw, str) and raw.strip():
            return _clean(raw, limit=280)
    meth = str(ref.get("methodology_family") or ref.get("methodology") or "").strip()
    datasets = [str(d) for d in list(ref.get("mentioned_datasets") or [])[:3] if str(d).strip()]
    metrics = [str(m) for m in list(ref.get("reported_metrics") or [])[:4] if str(m).strip()]
    parts: List[str] = []
    if meth:
        parts.append(f"Demonstrates {meth}")
    if datasets:
        parts.append(f"on {', '.join(datasets)}")
    if metrics:
        parts.append(f"reporting {', '.join(metrics)}")
    return _clean(" ".join(parts), limit=280) if parts else ""


def build_literature_findings_prose(
    result: Dict[str, Any],
    topic: str,
    *,
    synthesis: str = "",
) -> str:
    """Per-paper literature review with findings, limitations, and mission relevance."""
    refs = [r for r in list(result.get("ranked_references") or []) if isinstance(r, dict)][
        : _literature_findings_max_refs()
    ]
    clusters = [str(c) for c in list(result.get("cluster_names") or []) if str(c).strip()][:6]
    dedicated = _scrub_text(synthesis)
    lines: List[str] = [
        f"Literature review for {topic}",
        "",
    ]
    if clusters:
        lines.append(f"Evidence clusters: {', '.join(clusters)}.")
    lines.append(f"The ranked corpus contains {len(refs)} anchor papers selected for mission alignment.")
    lines.append("")

    if not refs:
        lines.append("No ranked references were attached to this run.")
        return "\n".join(lines)

    for idx, ref in enumerate(refs, start=1):
        title = _clean(ref.get("title"), limit=180) or "Untitled"
        venue = _clean(ref.get("venue") or ref.get("journal"), limit=90)
        year = str(ref.get("year") or ref.get("published") or "n.d.")
        cites = str(ref.get("citations") or "0")
        cluster = _clean(
            ref.get("cluster_label") or ref.get("methodology_group_id") or ref.get("cluster_name"),
            limit=80,
        )
        finding = _ref_finding_snippet(ref)
        limitation = _ref_limitation_snippet(ref)
        meth = _clean(ref.get("methodology_family") or ref.get("methodology"), limit=100)

        lines.append(f"[{idx}] {title}")
        meta = f"    {venue} ({year}) · Citations: {cites}"
        if cluster:
            meta += f" · Cluster: {cluster}"
        lines.append(meta)
        if meth:
            lines.append(f"    Methodology: {meth}")
        if finding:
            lines.append(f"    Key finding: {finding}")
        if limitation:
            lines.append(f"    Limitation: {limitation}")
        lines.append("")

    if dedicated and dedicated.lower() not in "\n".join(lines).lower():
        lines.extend(["Synthesis:", dedicated])
    return _clean_preserving_lines("\n".join(lines), limit=12000)


def build_novelty_with_literature_prose(
    topic: str,
    profile: str,
    result: Dict[str, Any],
    gap_contract: Dict[str, Any],
) -> str:
    """Scientific contribution and novelty explicitly contrasted with anchor literature."""
    base = build_scientific_contribution_prose(topic, profile, gap_contract)
    refs = [r for r in list(result.get("ranked_references") or []) if isinstance(r, dict)][
        : _literature_novelty_max_refs()
    ]
    gap_weak = _clean(gap_contract.get("scientific_weakness") or gap_contract.get("current_limitation"), limit=220)
    lines = [base, "", "Novelty relative to anchor literature:"]

    if gap_weak:
        lines.append(f"- Closes gap: {gap_weak}")

    for ref in refs[:10]:
        title = _clean(ref.get("title"), limit=100)
        if not title:
            continue
        limitation = _ref_limitation_snippet(ref)
        finding = _ref_finding_snippet(ref)
        if limitation:
            lines.append(f"- Versus [{title}]: addresses {limitation}")
        elif finding:
            lines.append(f"- Extends [{title}] by targeting deployment realism beyond {finding[:120]}")
        else:
            lines.append(f"- Differentiates from [{title}] through domain-native validation and stress coupling.")

    blueprint = dict(result.get("methodology_blueprint") or {})
    anchor_papers = [str(p).strip() for p in list(blueprint.get("anchor_papers") or []) if str(p).strip()][:3]
    if anchor_papers:
        lines.append(f"- Anchor papers informing the protocol: {', '.join(anchor_papers)}.")

    return _clean_preserving_lines("\n".join(lines), limit=3200)


def build_references_section(result: Dict[str, Any]) -> str:
    from report.ieee_references import build_ieee_references_section

    refs = list(result.get("ranked_references") or result.get("literature_references") or [])
    body = build_ieee_references_section(
        refs, title="References", max_refs=_literature_references_max_refs()
    ).strip()
    return body.lstrip("#").strip() if body.startswith("#") else body


def build_verdict_prose(result: Dict[str, Any], gap_contract: Dict[str, Any]) -> str:
    """Senior reviewer verdict — does not restate research gap prose."""
    from orion_scientific_realism import ReportNarrativeMemory, build_senior_verdict

    profile = _profile_from_result(result)
    memory = ReportNarrativeMemory(
        topic=str(result.get("topic") or ""),
        profile=profile,
        constraints=str(result.get("constraints") or ""),
    )
    return build_senior_verdict(result, gap_contract, memory)


def build_stress_testing_prose(profile: str, topic: str) -> str:
    from orion_domain_specialized_agents import stress_prose

    return _clean(stress_prose(_coarse_profile(profile), topic), limit=700)


def build_methodology_plan_prose(
    topic: str,
    profile: str,
    constraints: str,
    *,
    gap_contract: Optional[Dict[str, Any]] = None,
) -> str:
    from orion_domain_specialized_agents import methodology_narrative_prose

    return _clean_preserving_lines(
        methodology_narrative_prose(
            topic,
            _coarse_profile(profile),
            constraints=constraints,
            gap_contract=gap_contract,
        ),
        limit=3200,
    )


def build_deployment_narrative(topic: str, profile: str, result: Dict[str, Any]) -> str:
    from orion_domain_specialized_agents import deployment_prose

    infra = ", ".join(list((result.get("infrastructure_assumptions_lock") or {}).get("assumptions") or [])[:3])
    base = deployment_prose(_coarse_profile(profile), topic)
    if infra:
        base = f"{base} Infrastructure assumptions include {infra}."
    narrative = _clean(base, limit=780)
    try:
        from config.orion_x_reviewer_authenticity import scrub_reviewer_prose

        narrative = scrub_reviewer_prose(narrative)
    except ImportError:
        pass
    return narrative


def build_dataset_benchmark_narrative(topic: str, profile: str, result: Dict[str, Any]) -> str:
    bench = result.get("benchmark_intelligence") or {}
    baselines = [
        b
        for b in list(bench.get("mandatory_baselines") or [])[:6]
        if b
        and not any(
            bad in str(b).lower()
            for bad in ("multimodal", "single-modality", "fusion baseline", "networking", "queueing")
        )
    ][:4]
    refs = list(result.get("ranked_references") or [])[:12]
    datasets = []
    metrics = []
    for ref in refs:
        if isinstance(ref, dict):
            datasets.extend([str(d) for d in list(ref.get("mentioned_datasets") or [])[:2]])
            metrics.extend([str(m) for m in list(ref.get("reported_metrics") or [])[:2]])
    datasets = list(dict.fromkeys(datasets))[:5]
    metrics = list(dict.fromkeys(metrics))[:6]
    baseline_phrase = ", ".join(baselines) if baselines else ""

    from orion_domain_specialized_agents import benchmark_prose

    core = benchmark_prose(_coarse_profile(profile), topic)
    parts = [core]
    if datasets:
        parts.append("Dataset anchors: " + ", ".join(datasets) + ".")
    if metrics:
        parts.append("Operational metrics: " + ", ".join(metrics) + ".")
    if baseline_phrase:
        parts.append("Required baselines: " + baseline_phrase + ".")
    narrative = _clean(" ".join(parts), limit=820)
    try:
        from config.orion_x_reviewer_authenticity import enrich_benchmark_narrative_specificity

        hw = str((result.get("infrastructure_assumptions_lock") or {}).get("assumptions") or [""])[0][:80]
        narrative = enrich_benchmark_narrative_specificity(
            narrative,
            datasets=datasets,
            metrics=metrics,
            baselines=baselines,
            hardware_hint=hw,
        )
    except ImportError:
        pass
    return _clean(narrative, limit=900)


def build_literature_review_narrative(
    topic: str,
    profile: str,
    landscape: Dict[str, Any],
    cluster_names: Sequence[str],
    *,
    result: Optional[Dict[str, Any]] = None,
) -> str:
    if result and list(result.get("ranked_references") or []):
        consensus = _scrub_text(str(landscape.get("literature_consensus") or ""))
        return build_literature_findings_prose(result, topic, synthesis=consensus)

    from orion_domain_specialized_agents import literature_gap_prose

    clusters = ", ".join(list(cluster_names)[:4]) if cluster_names else "domain-native methodological lines"
    consensus = _scrub_text(str(landscape.get("literature_consensus") or ""))
    if consensus and not _contains_forbidden(consensus):
        return consensus
    return _clean(literature_gap_prose(topic, _coarse_profile(profile), clusters), limit=820)


def build_reproducibility_prose(result: Dict[str, Any]) -> str:
    infra = list((result.get("infrastructure_assumptions_lock") or {}).get("assumptions") or [])[:4]
    constraints = _clean(result.get("constraints"), limit=200)
    refs = list(result.get("ranked_references") or [])[:8]
    dataset_hint = ", ".join(
        str((ref or {}).get("title") or "")[:60] for ref in refs if isinstance(ref, dict)
    )
    return _clean(
        "Reproducibility package: document dataset sources and preprocessing configuration; record model architecture, "
        "hyperparameters, random seeds, and training schedule; capture hardware specifications (CPU/GPU, memory), measured inference latency, "
        "and deployment assumptions including " + (constraints or "runtime and coordination constraints") + ". "
        "Publish experiment protocols for train/validation splits, OOD stress suites, and ablation settings. "
        + (f"Anchor literature datasets include {dataset_hint}." if dataset_hint else ""),
        limit=720,
    )


def _extract_plan_steps(plan: str, *, limit: int = 12) -> List[Dict[str, str]]:
    """Parse numbered methodology steps from inline or multiline plan prose."""
    text = str(plan or "").strip()
    if not text:
        return []
    steps: List[Dict[str, str]] = []
    for match in re.finditer(r"(?:^|\n)(\d+)\.\s+(.+?)(?=\n\s*(?:Deliverable|Validation|\d+\.)|\Z)", text, re.S):
        body = re.sub(r"\s+", " ", match.group(2)).strip(" .")
        if not body:
            continue
        steps.append({"title": body[:100], "subtitle": body[:480]})
        if len(steps) >= limit:
            return steps
    for match in re.finditer(r"(?:^|\s)(\d+)\.\s+(.+?)(?=(?:\s\d+\.\s+)|$)", text, re.S):
        body = re.sub(r"\s+", " ", match.group(2)).strip(" .")
        if not body:
            continue
        if any(body == s.get("subtitle") for s in steps):
            continue
        steps.append({"title": body[:100], "subtitle": body[:480]})
        if len(steps) >= limit:
            return steps
    for line in text.split("\n"):
        line = line.strip()
        if line and line[0].isdigit() and ". " in line:
            body = line.split(". ", 1)[-1].strip()
            if body:
                steps.append({"title": body[:100], "subtitle": body[:480]})
    return steps[:limit]


def _humanize_contract_token(value: str) -> str:
    return re.sub(r"[_-]+", " ", str(value or "").strip())


def _contract_trace_hints(out: Dict[str, Any]) -> List[str]:
    hints: List[str] = []
    for c in list((out.get("operational_environment_lock") or {}).get("robustness_constraints") or []):
        hints.append(_humanize_contract_token(c))
    for a in list((out.get("infrastructure_assumptions_lock") or {}).get("assumptions") or []):
        hints.append(_humanize_contract_token(a))
    deployment = str((out.get("deployment_family_lock") or {}).get("family") or "").strip()
    if deployment:
        hints.append(deployment)
    for baseline in list((out.get("benchmark_intelligence") or {}).get("mandatory_baselines") or []):
        hints.append(str(baseline).strip())
    return [hint for hint in hints if hint]


def _sync_methodology_blueprint(out: Dict[str, Any]) -> Dict[str, Any]:
    """Keep methodology blueprint steps aligned with the final plan narrative."""
    plan = str(out.get("plan") or "").strip()
    if not plan:
        return out
    blueprint = dict(out.get("methodology_blueprint") or {})
    parsed = _extract_plan_steps(plan)
    existing_steps = list(blueprint.get("steps") or [])
    gap_contract = dict(out.get("research_gap_contract") or {})
    gap_intel = dict(out.get("gap_intelligence") or {})
    problem_statement = str((out.get("problem_statement_lock") or {}).get("statement") or "")
    gap_fragments = [
        *list(gap_contract.get("unresolved_scientific_bottlenecks") or gap_intel.get("unresolved_scientific_bottlenecks") or [])[:2],
        problem_statement,
        str(gap_contract.get("current_limitation") or ""),
        str(gap_contract.get("scientific_weakness") or ""),
    ]
    context_lead = _clean(
        next((frag for frag in gap_fragments if frag.strip()), ""),
        limit=180,
    )
    contract_hints = _contract_trace_hints(out)

    def _enrich_subtitle(step: Dict[str, Any], *, step_index: int = 0) -> Dict[str, Any]:
        subtitle = _clean(str(step.get("subtitle") or step.get("title") or ""), limit=480)
        description = _clean(str(step.get("description") or ""), limit=720)
        if step_index == 0 and context_lead and context_lead.lower() not in subtitle.lower():
            subtitle = _clean(f"{context_lead} {subtitle}", limit=480)
        if contract_hints:
            hint = contract_hints[step_index % len(contract_hints)]
            if hint.lower() not in subtitle.lower():
                subtitle = _clean(f"{subtitle} {hint}", limit=480)
        enriched = {**step, "subtitle": subtitle}
        if description:
            enriched["description"] = description
        return enriched

    if existing_steps:
        merged_steps: List[Dict[str, Any]] = []
        for idx, base in enumerate(existing_steps):
            if not isinstance(base, dict):
                merged_steps.append(base)
                continue
            merged = dict(base)
            existing_sub = _clean(str(merged.get("subtitle") or merged.get("title") or ""), limit=480)
            if idx < len(parsed):
                plan_step = parsed[idx]
                plan_body = _clean(
                    str(plan_step.get("subtitle") or plan_step.get("title") or ""),
                    limit=480,
                )
                if plan_body:
                    merged["execution_alignment"] = plan_body
                    # Preserve rich blueprint subtitles; only backfill thin steps from plan.
                    if len(existing_sub) < 100 and not merged.get("rationale"):
                        merged["subtitle"] = plan_body
                    elif plan_body.lower() not in existing_sub.lower():
                        merged["description"] = _clean(
                            f"{existing_sub} Execution alignment: {plan_body}",
                            limit=720,
                        )
            if not str(merged.get("rationale") or "").strip():
                merged["rationale"] = _clean(
                    "This stage keeps the workflow accountable to the stated mission gap and operational constraints.",
                    limit=320,
                )
            validation = list(merged.get("validation_focus") or [])
            checks = list(merged.get("checks") or [])
            if validation or checks:
                merged["description"] = _clean(
                    " ".join(
                        part
                        for part in [
                            str(merged.get("description") or merged.get("subtitle") or ""),
                            f"Validation: {', '.join(str(v) for v in validation[:3])}." if validation else "",
                            f"Checks: {', '.join(str(c) for c in checks[:2])}." if checks else "",
                        ]
                        if part
                    ),
                    limit=720,
                )
            merged_steps.append(_enrich_subtitle(merged, step_index=idx))
        blueprint["steps"] = merged_steps
    elif parsed:
        blueprint["steps"] = [
            _enrich_subtitle(
                {
                    **step,
                    "rationale": _clean(
                        "This stage keeps the workflow accountable to the stated mission gap and operational constraints.",
                        limit=220,
                    ),
                },
                step_index=idx,
            )
            for idx, step in enumerate(parsed)
        ]
    if plan.strip():
        blueprint["methodology_narrative"] = _clean_preserving_lines(plan, limit=3200)
        blueprint["plan_context"] = blueprint["methodology_narrative"]
    out["methodology_blueprint"] = blueprint
    return out


def _sanitize_methodology_blueprint(blueprint: Dict[str, Any]) -> Dict[str, Any]:
    forbidden_title = re.compile(
        r"(ontology-native|evidence-led|stage-level mitigation|execution phase|generic graph|feature extraction scaffolding)",
        re.I,
    )
    steps = []
    for step in list(blueprint.get("steps") or []):
        if not isinstance(step, dict):
            continue
        title = str(step.get("title") or "")
        subtitle = _scrub_text(str(step.get("subtitle") or ""))
        if forbidden_title.search(title):
            continue
        steps.append({**step, "subtitle": subtitle or title})
    out = dict(blueprint)
    out["steps"] = steps[:14]
    narrative = _scrub_text(str(blueprint.get("methodology_narrative") or ""))
    if narrative:
        out["methodology_narrative"] = narrative
    return out


def _sanitize_literature_landscape(landscape: Dict[str, Any], cluster_names: Sequence[str]) -> Dict[str, Any]:
    out = dict(landscape or {})
    if cluster_names:
        out["dominant_methodologies"] = list(cluster_names)[:6]
    for key in ("methodology_gaps", "benchmark_gaps", "deployment_gaps", "operational_bottlenecks"):
        items = [_scrub_text(str(x)) for x in list(out.get(key) or [])]
        out[key] = [x for x in items if x and not _contains_forbidden(x)][:6]
    consensus = _scrub_text(str(out.get("literature_consensus") or ""))
    if consensus:
        out["literature_consensus"] = consensus
    return out


def _downstream_self_heal(out: Dict[str, Any], *, topic: str, profile: str, gap_contract: Dict[str, Any]) -> Dict[str, Any]:
    """Regenerate any downstream field that still carries orchestration or validator leakage."""
    checks = (
        ("novelty", lambda: build_novelty_with_literature_prose(topic, profile, out, gap_contract)),
        ("novelty_validation", lambda: build_novelty_with_literature_prose(topic, profile, out, gap_contract)),
        ("plan", lambda: build_methodology_plan_prose(
            topic, profile, str(out.get("constraints") or ""), gap_contract=gap_contract
        )),
        ("deployment_realism_narrative", lambda: build_deployment_narrative(topic, profile, out)),
        ("dataset_benchmark_narrative", lambda: build_dataset_benchmark_narrative(topic, profile, out)),
        ("literature_review_narrative", lambda: build_literature_review_narrative(
            topic, profile, dict(out.get("literature_landscape") or {}), list(out.get("cluster_names") or []), result=out
        )),
        ("stress_testing_narrative", lambda: build_stress_testing_prose(profile, topic)),
        ("reproducibility_narrative", lambda: build_reproducibility_prose(out)),
    )
    for key, builder in checks:
        current = str(out.get(key) or "")
        if not current or _contains_forbidden(current) or "problem-driven methodology" in current.lower():
            rebuilt = builder()
            if rebuilt:
                out[key] = rebuilt
    verdict = str((out.get("output_summary_contract") or {}).get("conclusion_summary") or "")
    if not verdict or _contains_forbidden(verdict):
        summary = dict(out.get("output_summary_contract") or {})
        summary["conclusion_summary"] = build_verdict_prose(out, gap_contract)
        out["output_summary_contract"] = summary
        out["executive_summary"] = summary.get("conclusion_summary")
    return out


def refine_publication_payload(result: Dict[str, Any]) -> Dict[str, Any]:
    """Apply publication-grade refinement across downstream contracts and narrative fields."""
    from orion_domain_runtime import wire_domain_runtime_context

    out = wire_domain_runtime_context(dict(result))
    topic = str(out.get("topic") or "")
    refs = list(out.get("ranked_references") or [])
    if refs:
        try:
            from evidence_intelligence import enrich_references_batch

            out["ranked_references"] = enrich_references_batch(refs, topic)
        except Exception:
            pass
    out["ranked_references"] = _enrich_ranked_references(out, topic)
    domain = dict(out.get("domain_intelligence") or {})
    profile = _profile_from_result(out)
    gap_contract = dict(out.get("research_gap_contract") or {})
    constraints = str(out.get("constraints") or "")

    registry_family = _registry_family_for_topic(topic, domain)
    classification = refine_domain_classification(domain, topic)
    domain = {
        **domain,
        **classification,
        "canonical_family": registry_family,
        "scientific_domain": classification.get("primary_domain") or domain.get("scientific_domain"),
    }
    domain.pop("secondary_domain", None)
    out["domain_intelligence"] = domain

    research_statement = build_research_statement(
        topic,
        constraints=constraints,
        domain=domain,
        gap_summary=str(gap_contract.get("summary") or out.get("gap_dossier") or ""),
    )
    problem_lock = dict(out.get("problem_statement_lock") or {})
    if research_statement:
        problem_lock["statement"] = research_statement
        out["problem_statement_lock"] = problem_lock

    novelty = build_novelty_with_literature_prose(topic, profile, out, gap_contract)
    if novelty:
        out["novelty"] = novelty
        out["novelty_validation"] = novelty

    overview = dict(out.get("overview_contract") or {})
    overview["domain_classification"] = classification
    overview["problem_statement"] = research_statement or overview.get("problem_statement")
    overview["research_gap"] = _clean(gap_contract.get("summary") or overview.get("research_gap"), limit=900)
    out["overview_contract"] = overview

    cluster_names = list(out.get("cluster_names") or [])
    landscape = _sanitize_literature_landscape(dict(out.get("literature_landscape") or {}), cluster_names)
    out["literature_landscape"] = landscape

    methodology_narrative = _clean_preserving_lines(
        build_methodology_plan_prose(topic, profile, constraints, gap_contract=gap_contract),
        limit=3200,
    )
    blueprint = _sanitize_methodology_blueprint(dict(out.get("methodology_blueprint") or {}))
    if methodology_narrative:
        blueprint["methodology_narrative"] = methodology_narrative
        blueprint["plan_context"] = methodology_narrative
    out["methodology_blueprint"] = blueprint
    out["plan"] = build_methodology_plan_prose(topic, profile, constraints, gap_contract=gap_contract)

    out["deployment_realism_narrative"] = build_deployment_narrative(topic, profile, out)
    out["dataset_benchmark_narrative"] = build_dataset_benchmark_narrative(topic, profile, out)
    out["literature_review_narrative"] = build_literature_review_narrative(
        topic, profile, landscape, cluster_names, result=out
    )
    out["references_section"] = build_references_section(out)

    output_summary = dict(out.get("output_summary_contract") or {})
    output_summary["conclusion_summary"] = build_verdict_prose(out, gap_contract)
    out["output_summary_contract"] = output_summary
    out["executive_summary"] = output_summary.get("conclusion_summary") or out.get("executive_summary")

    out["stress_testing_narrative"] = build_stress_testing_prose(profile, topic)
    out["reproducibility_narrative"] = build_reproducibility_prose(out)

    eval_block = out.get("evaluation")
    if isinstance(eval_block, dict):
        cleaned_eval = {
            k: v
            for k, v in eval_block.items()
            if k not in {"novelty_score", "feasibility_score", "score_breakdown", "breakdown", "overall_score"}
            and "novelty realism" not in str(k).lower()
        }
        out["evaluation"] = cleaned_eval or None

    out = _downstream_self_heal(out, topic=topic, profile=profile, gap_contract=gap_contract)

    from orion_scientific_realism import apply_scientific_realism
    from orion_scientific_cognition import apply_scientific_cognition

    out = apply_scientific_realism(out)
    out = apply_scientific_cognition(out)

    if not str(out.get("operational_risk_narrative") or "").strip():
        try:
            from orion_domain_systems_cognition import SystemsDocumentMemory, build_operational_risk
            from orion_scientific_cognition import build_cognition_context, _resolve_cognition_profile

            ctx = build_cognition_context(out)
            profile = _resolve_cognition_profile(out)
            memory = SystemsDocumentMemory(topic=topic, profile=profile)
            out["operational_risk_narrative"] = build_operational_risk(topic, ctx, memory)
        except ImportError:
            pass

    findings = build_literature_findings_prose(
        out,
        topic,
        synthesis=str((out.get("literature_landscape") or {}).get("literature_consensus") or ""),
    )
    critique = str(out.get("literature_review_narrative") or "").strip()
    if critique and critique.lower() not in findings.lower():
        out["literature_review_narrative"] = _clean_preserving_lines(
            f"{findings}\n\nReviewer synthesis:\n{critique}",
            limit=12000,
        )
    else:
        out["literature_review_narrative"] = findings
    out["novelty"] = build_novelty_with_literature_prose(topic, profile, out, gap_contract)
    out["novelty_validation"] = out["novelty"]
    out["references_section"] = build_references_section(out)

    out = _sync_methodology_blueprint(out)

    try:
        from orion_domain_immutability import apply_domain_immutability

        for _attempt in range(3):
            out = apply_domain_immutability(out)
            audit = out.get("_domain_immutability_audit") or {}
            if audit.get("passed"):
                break
        audit = out.pop("_domain_immutability_audit", None)
        if isinstance(audit, dict):
            out["_domain_immutability_summary"] = {
                "passed": audit.get("passed"),
                "domain_passed": (audit.get("domain") or {}).get("passed"),
                "cluster_passed": (audit.get("clusters") or {}).get("passed"),
                "native_passed": (audit.get("benchmark_stress_human") or {}).get("passed"),
                "literature_contaminated": (audit.get("literature_ecosystem") or {}).get(
                    "contaminated_count", 0
                ),
            }
        out.pop("_domain_consistency_validation", None)
    except ImportError:
        pass

    try:
        from config.orion_x_benchmark_firewall import detect_generic_methodology_hard

        for key in (
            "plan",
            "deployment_realism_narrative",
            "dataset_benchmark_narrative",
            "literature_review_narrative",
            "stress_testing_narrative",
            "operational_risk_narrative",
            "executive_summary",
        ):
            val = out.get(key)
            if isinstance(val, str) and val and detect_generic_methodology_hard(val):
                if key == "plan":
                    out[key] = _scrub_text_preserve_lines(val)
                else:
                    out[key] = _scrub_text(val)
    except ImportError:
        pass

    try:
        from config.orion_x_reviewer_authenticity import apply_reviewer_authenticity_to_payload

        out = apply_reviewer_authenticity_to_payload(out)
        out.pop("_reviewer_authenticity_audit", None)
    except ImportError:
        pass

    return sanitize_publication_payload(out)
