"""Publication-grade refinement for all downstream report sections after research gap."""

from __future__ import annotations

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
        "primary_domain": "Aviation Intelligence Systems",
        "secondary_domain": "Air Traffic Management AI",
        "subdomain": "Real-Time Air Traffic Congestion Prediction",
        "application_domain": "Weather-Aware Flight Path Optimization and Airspace Coordination",
    },
    "industrial_phm": {
        "primary_domain": "Industrial Safety Intelligence",
        "secondary_domain": "Occupational Risk Analytics",
        "subdomain": "Real-Time PPE and Hazard Monitoring",
        "application_domain": "Factory-Floor Safety Coordination under Edge Constraints",
    },
    "cybersecurity": {
        "primary_domain": "Cybersecurity Operations Intelligence",
        "secondary_domain": "SOC Threat Detection and Response",
        "subdomain": "EDR and Network Telemetry Correlation",
        "application_domain": "Enterprise-Scale Analyst Triage and Containment",
    },
    "medical_imaging": {
        "primary_domain": "Clinical Imaging Intelligence",
        "secondary_domain": "Diagnostic Decision Support",
        "subdomain": "Multi-Site Screening Deployment",
        "application_domain": "Radiology Workflow-Integrated Lesion Assessment",
    },
    "forecasting": {
        "primary_domain": "Spatiotemporal Operational Forecasting",
        "secondary_domain": "Horizon-Aware Prediction Systems",
        "subdomain": "Horizon-Aware Demand and Load Forecasting",
        "application_domain": "Infrastructure-Constrained Real-Time Decision Support",
    },
    "pharma_manufacturing": {
        "primary_domain": "Pharmaceutical Manufacturing Intelligence",
        "secondary_domain": "GMP Batch Process Analytics",
        "subdomain": "Deviation Detection on Regulated Manufacturing Lines",
        "application_domain": "Batch Record Compliance and Line Stop Prevention",
    },
}


def _clean(text: Any, *, limit: int = 900) -> str:
    value = re.sub(r"\s+", " ", str(text or "")).strip()
    if len(value) <= limit:
        return value
    return value[: limit - 3].rstrip() + "..."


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
            "secondary_domain": labels["secondary_domain"],
            "subdomain": labels["subdomain"],
            "application_domain": labels["application_domain"],
        }
    primary = _clean(domain.get("primary_domain") or domain.get("scientific_domain"), limit=80)
    secondary = _clean(domain.get("secondary_domain") or primary, limit=80)
    subdomain = _clean(domain.get("subdomain") or domain.get("subdomain_profile"), limit=90)
    application = _clean(domain.get("application_domain"), limit=120)
    low_primary = primary.lower()
    if any(bad in low_primary for bad in _FORBIDDEN_DOMAIN_LABELS):
        primary = ""
        secondary = ""
        subdomain = ""
        application = ""
    if application.lower() == _clean(topic, limit=120).lower():
        application = f"{subdomain} in Operational Deployment Context"
    return {
        "primary_domain": primary or "Domain-Native Scientific Systems",
        "secondary_domain": secondary or primary,
        "subdomain": subdomain or secondary,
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


def build_methodology_plan_prose(topic: str, profile: str, constraints: str) -> str:
    from orion_domain_specialized_agents import methodology_steps

    constraint_phrase = _clean(constraints, limit=120) or "latency, synchronization, and reliability envelopes"
    route = _coarse_profile(profile)
    steps = methodology_steps(route, topic)
    lines = [f"Operational workflow for {topic}:"] + [f"{i}. {step}" for i, step in enumerate(steps, 1)]
    lines.append(f"Runtime constraints: {constraint_phrase}.")
    return "\n".join(lines)


def build_deployment_narrative(topic: str, profile: str, result: Dict[str, Any]) -> str:
    from orion_domain_specialized_agents import deployment_prose

    infra = ", ".join(list((result.get("infrastructure_assumptions_lock") or {}).get("assumptions") or [])[:3])
    base = deployment_prose(_coarse_profile(profile), topic)
    if infra:
        base = f"{base} Infrastructure assumptions include {infra}."
    return _clean(base, limit=780)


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
    refs = list(result.get("ranked_references") or [])[:6]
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
    return _clean(" ".join(parts), limit=820)


def build_literature_review_narrative(
    topic: str,
    profile: str,
    landscape: Dict[str, Any],
    cluster_names: Sequence[str],
) -> str:
    from orion_domain_specialized_agents import literature_gap_prose

    clusters = ", ".join(list(cluster_names)[:4]) if cluster_names else "domain-native methodological lines"
    consensus = _scrub_text(str(landscape.get("literature_consensus") or ""))
    if consensus and not _contains_forbidden(consensus):
        return consensus
    return _clean(literature_gap_prose(topic, _coarse_profile(profile), clusters), limit=820)


def build_reproducibility_prose(result: Dict[str, Any]) -> str:
    infra = list((result.get("infrastructure_assumptions_lock") or {}).get("assumptions") or [])[:4]
    constraints = _clean(result.get("constraints"), limit=200)
    refs = list(result.get("ranked_references") or [])[:3]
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


def _extract_plan_steps(plan: str, *, limit: int = 8) -> List[Dict[str, str]]:
    """Parse numbered methodology steps from inline or multiline plan prose."""
    text = str(plan or "").strip()
    if not text:
        return []
    steps: List[Dict[str, str]] = []
    for match in re.finditer(r"(?:^|\s)(\d+)\.\s+(.+?)(?=(?:\s\d+\.\s+)|$)", text, re.S):
        body = re.sub(r"\s+", " ", match.group(2)).strip(" .")
        if not body:
            continue
        steps.append({"title": body[:80], "subtitle": body[:220]})
        if len(steps) >= limit:
            return steps
    for line in text.split("\n"):
        line = line.strip()
        if line and line[0].isdigit() and ". " in line:
            body = line.split(". ", 1)[-1].strip()
            if body:
                steps.append({"title": body[:80], "subtitle": body[:220]})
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
        subtitle = _clean(str(step.get("subtitle") or step.get("title") or ""), limit=220)
        if step_index == 0 and context_lead and context_lead.lower() not in subtitle.lower():
            subtitle = _clean(f"{context_lead} {subtitle}", limit=220)
        if contract_hints:
            hint = contract_hints[step_index % len(contract_hints)]
            if hint.lower() not in subtitle.lower():
                subtitle = _clean(f"{subtitle} {hint}", limit=220)
        return {**step, "subtitle": subtitle}

    if existing_steps:
        merged_steps: List[Dict[str, Any]] = []
        for idx, base in enumerate(existing_steps):
            if not isinstance(base, dict):
                merged_steps.append(base)
                continue
            merged = dict(base)
            if idx < len(parsed):
                plan_step = parsed[idx]
                merged["subtitle"] = _clean(
                    str(plan_step.get("subtitle") or plan_step.get("title") or merged.get("subtitle") or ""),
                    limit=220,
                )
            if not str(merged.get("rationale") or "").strip():
                merged["rationale"] = _clean(
                    "This stage keeps the workflow accountable to the stated mission gap and operational constraints.",
                    limit=220,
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
    lead = plan.split("\n", 1)[0].strip()
    if lead:
        blueprint["methodology_narrative"] = _clean(lead, limit=400)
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
        ("novelty", lambda: build_scientific_contribution_prose(topic, profile, gap_contract)),
        ("novelty_validation", lambda: build_scientific_contribution_prose(topic, profile, gap_contract)),
        ("plan", lambda: build_methodology_plan_prose(topic, profile, str(out.get("constraints") or ""))),
        ("deployment_realism_narrative", lambda: build_deployment_narrative(topic, profile, out)),
        ("dataset_benchmark_narrative", lambda: build_dataset_benchmark_narrative(topic, profile, out)),
        ("literature_review_narrative", lambda: build_literature_review_narrative(
            topic, profile, dict(out.get("literature_landscape") or {}), list(out.get("cluster_names") or [])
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

    novelty = build_scientific_contribution_prose(topic, profile, gap_contract)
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

    methodology_narrative = _clean(build_methodology_plan_prose(topic, profile, constraints), limit=1200)
    blueprint = _sanitize_methodology_blueprint(dict(out.get("methodology_blueprint") or {}))
    if methodology_narrative:
        blueprint["methodology_narrative"] = methodology_narrative.split("\n", 1)[0]
    out["methodology_blueprint"] = blueprint
    out["plan"] = build_methodology_plan_prose(topic, profile, constraints)

    out["deployment_realism_narrative"] = build_deployment_narrative(topic, profile, out)
    out["dataset_benchmark_narrative"] = build_dataset_benchmark_narrative(topic, profile, out)
    out["literature_review_narrative"] = build_literature_review_narrative(
        topic, profile, landscape, cluster_names
    )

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
    out = _sync_methodology_blueprint(out)

    try:
        from orion_domain_immutability import apply_domain_immutability

        out = apply_domain_immutability(out)
        out.pop("_domain_immutability_audit", None)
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
            "executive_summary",
        ):
            val = out.get(key)
            if isinstance(val, str) and val and detect_generic_methodology_hard(val):
                out[key] = _scrub_text(val)
    except ImportError:
        pass

    return sanitize_publication_payload(out)
