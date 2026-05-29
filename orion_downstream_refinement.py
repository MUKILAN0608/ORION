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
    "forecasting": "forecasting",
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
        "primary_domain": "Operational Forecasting Intelligence",
        "secondary_domain": "Spatiotemporal Prediction Systems",
        "subdomain": "Horizon-Aware Demand and Load Forecasting",
        "application_domain": "Infrastructure-Constrained Real-Time Decision Support",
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


def _profile_from_result(result: Dict[str, Any]) -> str:
    domain = result.get("domain_intelligence") or {}
    return _resolve_gap_domain_profile(str(result.get("topic") or ""), domain)


def _registry_family_for_topic(topic: str, domain: Dict[str, Any]) -> str:
    """Prefer topic-native profile over contaminated pipeline routing (e.g. multimodal_ai on aviation)."""
    profile = _resolve_gap_domain_profile(topic, domain)
    from_profile = _PROFILE_TO_REGISTRY_FAMILY.get(profile, "")
    if from_profile:
        return from_profile
    family = str(domain.get("canonical_family") or "").strip().lower()
    if family and family not in {"multimodal_ai", "unresolved_domain"}:
        return family
    return family or "unresolved_domain"


def refine_domain_classification(domain: Dict[str, Any], topic: str) -> Dict[str, str]:
    registry_family = _registry_family_for_topic(topic, domain)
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
    profile = _resolve_gap_domain_profile(topic, domain or {})
    constraint_bits = [c.strip() for c in re.split(r"[;,\n]+", constraints) if c.strip()][:3]
    constraint_phrase = (
        ", ".join(constraint_bits)
        if constraint_bits
        else "latency, reliability, and operational coordination requirements"
    )

    if profile == "aviation":
        return _clean(
            f"The operational problem is to sustain decision-grade congestion forecasting when ADS-B streams, runway occupancy, "
            f"and ATC coordination pressures change together under {constraint_phrase}. "
            "Existing pipelines optimize point predictions, but the deployment challenge is maintaining stable inference while "
            "rerouting events propagate across connected airports and controller workloads tighten.",
            limit=520,
        )
    if profile == "industrial":
        return _clean(
            f"The operational problem is to maintain dependable hazard detection when workers, cameras, and line tempo vary across "
            f"a high-risk factory environment under {constraint_phrase}. "
            "The deployment challenge is not only detection accuracy, but synchronized escalation when occlusions and rare violations "
            "disturb cross-camera evidence in real time.",
            limit=520,
        )
    if profile == "cyber":
        return _clean(
            f"The operational problem is to preserve analyst-trustworthy threat correlation when EDR, network-flow, and identity telemetry "
            f"are evaluated under {constraint_phrase}. "
            "The deployment challenge is containing attack-chain progression before triage queues saturate and containment decisions lag "
            "behind lateral movement.",
            limit=520,
        )
    if profile == "medical_imaging":
        return _clean(
            f"The operational problem is to deliver calibrated diagnostic support when acquisition variability and screening workload "
            f"shift across institutions under {constraint_phrase}. "
            "The deployment challenge is maintaining clinician-trustworthy behavior as scanner ecosystems and prevalence profiles evolve.",
            limit=520,
        )

    gap_hint = _clean(gap_summary, limit=180)
    return _clean(
        f"The mission addresses a coupled operational-scientific bottleneck in {topic}: systems must remain reliable under "
        f"{constraint_phrase} while closing evidence-backed weaknesses in deployment behavior."
        + (f" {gap_hint}" if gap_hint and gap_hint.lower() not in topic.lower() else ""),
        limit=520,
    )


def build_scientific_contribution_prose(topic: str, profile: str, gap_contract: Dict[str, Any]) -> str:
    if profile == "aviation":
        return _clean(
            "The contribution is methodological and operational: a coupled aviation model that links trajectory propagation, "
            "runway occupancy dynamics, and ATC coordination under uncertainty-aware decision policies. "
            "Deployment novelty lies in real-time stability across multi-airport synchronization and weather-aware rerouting stress. "
            "Robustness contribution targets rare-regime traffic, congestion diffusion, and calibrated escalation under latency-bound control loops.",
            limit=680,
        )
    if profile == "industrial":
        return _clean(
            "The contribution integrates occlusion-aware vision, multi-camera temporal fusion, and uncertainty-calibrated hazard escalation "
            "for factory-floor safety. Deployment novelty is edge-stable inference under sub-200ms budgets and shift-long reliability. "
            "Robustness contribution focuses on rare PPE violations, cross-camera desynchronization, and operational false-alarm control.",
            limit=680,
        )
    if profile == "cyber":
        return _clean(
            "The contribution unifies EDR, network-flow, and analyst-triage reasoning into one attack-progression model with "
            "uncertainty-aware alert prioritization. Deployment novelty is enterprise-scale correlation within sub-minute latency budgets. "
            "Robustness contribution targets novel TTP generalization, schema drift, and analyst-queue stability under sustained campaigns.",
            limit=680,
        )
    if profile == "medical_imaging":
        return _clean(
            "The contribution couples multi-site scanner harmonization, lesion-context reasoning, and clinician-calibrated uncertainty "
            "for screening workflows. Deployment novelty is PACS-integrated triage with auditability under hospital IT governance. "
            "Robustness contribution targets prevalence shift, acquisition-quality degradation, and radiologist workload escalation.",
            limit=680,
        )
    scientific = _clean(gap_contract.get("scientific_weakness"), limit=200)
    operational = _clean(gap_contract.get("operational_consequence"), limit=200)
    return _clean(
        f"The proposed work advances {topic} by closing {scientific or 'core scientific bottlenecks'} while improving "
        f"{operational or 'operational reliability'} under realistic deployment constraints.",
        limit=680,
    )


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
    common = (
        "Stress evaluation should include distribution shift, rare-event regimes, infrastructure overload, synchronization failure, "
        "and runtime instability under sustained operational load."
    )
    if profile == "aviation":
        return _clean(
            f"For {topic}, stress tests should include weather-front perturbations, runway saturation spikes, rerouting cascades, "
            "multi-airport coordination delay, and latency escalation during peak traffic. "
            + common,
            limit=700,
        )
    if profile == "industrial":
        return _clean(
            f"For {topic}, stress tests should include occlusion bursts, lighting shifts, camera dropout, edge compute throttling, "
            "and cross-line worker-density surges. "
            + common,
            limit=700,
        )
    if profile == "cyber":
        return _clean(
            f"For {topic}, stress tests should include lateral-movement campaigns, schema drift, alert-volume spikes, analyst-queue saturation, "
            "and adversarial telemetry perturbations. "
            + common,
            limit=700,
        )
    return _clean(common, limit=700)


def build_methodology_plan_prose(topic: str, profile: str, constraints: str) -> str:
    constraint_phrase = _clean(constraints, limit=120) or "latency, synchronization, and reliability envelopes"
    if profile == "aviation":
        return (
            f"Operational workflow for {topic}:\n"
            "1. Ingest ADS-B and runway-occupancy streams with timestamp alignment across control sectors.\n"
            "2. Build spatiotemporal congestion features that couple trajectory propagation with weather-front perturbations.\n"
            "3. Train uncertainty-aware predictors with calibrated delay and queue-length targets.\n"
            "4. Validate under rerouting cascades, multi-airport coordination delay, and peak-traffic latency budgets.\n"
            "5. Deploy inference behind ATC-facing APIs with rollback-safe model versioning and live drift monitors.\n"
            f"Runtime constraints: {constraint_phrase}."
        )
    if profile == "industrial":
        return (
            f"Operational workflow for {topic}:\n"
            "1. Calibrate multi-camera geometry and synchronize frame clocks across hazard zones.\n"
            "2. Run edge vision models for PPE and proximity violations with occlusion-aware temporal fusion.\n"
            "3. Escalate alerts through supervisor workflows with false-alarm budgeting and shift-long stability checks.\n"
            "4. Stress-test rare violations, lighting shifts, and camera dropout under edge compute throttling.\n"
            "5. Release models with site-specific calibration packs and audit logs for OSHA review.\n"
            f"Runtime constraints: {constraint_phrase}."
        )
    if profile == "cyber":
        return (
            f"Operational workflow for {topic}:\n"
            "1. Normalize EDR, identity, and network-flow telemetry into a unified attack-progression schema.\n"
            "2. Correlate events into MITRE-aligned chains with uncertainty-aware alert prioritization.\n"
            "3. Route high-confidence chains to analyst triage queues within sub-minute latency budgets.\n"
            "4. Validate containment recommendations against schema drift and sustained campaign load.\n"
            "5. Deploy with SIEM/XDR playbooks, analyst feedback loops, and containment audit trails.\n"
            f"Runtime constraints: {constraint_phrase}."
        )
    if profile == "medical_imaging":
        return (
            f"Operational workflow for {topic}:\n"
            "1. Harmonize acquisition protocols and intensity normalization across screening sites.\n"
            "2. Train lesion detectors with prevalence-aware calibration and reader-uncertainty targets.\n"
            "3. Integrate outputs into radiology worklists with clinician override and audit capture.\n"
            "4. Validate on multi-site holdouts with scanner-shift and workload perturbation suites.\n"
            "5. Release under hospital IT governance with latency-bounded inference and drift monitoring.\n"
            f"Runtime constraints: {constraint_phrase}."
        )
    return (
        f"Operational workflow for {topic}:\n"
        "1. Define operational telemetry, labels, and decision loops tied to the field objective.\n"
        "2. Train models with domain-native features and uncertainty calibration aligned to deployment KPIs.\n"
        "3. Evaluate on held-out regimes, rare events, and infrastructure-stress scenarios.\n"
        "4. Harden synchronization, failover, and runtime adaptation before production rollout.\n"
        f"Runtime constraints: {constraint_phrase}."
    )


def build_deployment_narrative(topic: str, profile: str, result: Dict[str, Any]) -> str:
    infra = ", ".join(list((result.get("infrastructure_assumptions_lock") or {}).get("assumptions") or [])[:3])
    if profile == "aviation":
        return _clean(
            f"Deployment for {topic} spans regional ATM centers and airport operations rooms with sub-minute inference "
            "targets, redundant stream ingestion, and controller-facing decision support. Synchronization bottlenecks appear "
            "when ADS-B coverage gaps and runway-state updates diverge; edge preprocessing must buffer weather reroutes "
            "without violating ATC coordination latency. Cloud training meets on-prem inference with strict version pinning "
            "and failover when peak traffic overloads regional brokers."
            + (f" Infrastructure assumptions include {infra}." if infra else ""),
            limit=780,
        )
    if profile == "industrial":
        return _clean(
            f"Deployment for {topic} is edge-first on factory-floor GPUs with cross-camera sync, VLAN-isolated video ingest, "
            "and supervisor dashboards. Latency budgets sit below 200ms per hazard decision; scalability limits emerge when "
            "occlusion bursts saturate edge nodes. Cloud coordination handles model registry and fleet calibration while "
            "runtime adaptation depends on per-line lighting and layout profiles."
            + (f" Infrastructure assumptions include {infra}." if infra else ""),
            limit=780,
        )
    if profile == "cyber":
        return _clean(
            f"Deployment for {topic} integrates with enterprise SIEM/XDR pipelines, Kafka-style telemetry buses, and analyst "
            "workbenches. Sub-minute correlation latency is mandatory; overload appears when alert volume exceeds triage "
            "capacity. Hybrid cloud analytics must respect tenant isolation while schema drift requires hot-swappable parsers "
            "and containment playbooks validated under campaign-scale load."
            + (f" Infrastructure assumptions include {infra}." if infra else ""),
            limit=780,
        )
    return _clean(
        f"Production deployment for {topic} must document edge/cloud partitioning, measured inference latency, failover paths, "
        "and operational reliability constraints under realistic load."
        + (f" Documented infrastructure: {infra}." if infra else ""),
        limit=780,
    )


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

    if profile == "aviation":
        core = (
            "Evaluation should use aviation-native congestion and trajectory benchmarks (e.g., METR-LA/PEMS-style traffic "
            "tensor releases where applicable, OpenSky/ADS-B-derived regimes, and runway-delay corpora) with MAE/RMSE, "
            "calibrated prediction intervals, and operational stability metrics under rerouting stress."
        )
    elif profile == "industrial":
        core = (
            "Evaluation should use factory-floor safety corpora with per-camera PPE compliance, occlusion-aware recall, "
            "false-alarm rate under shift-long operation, and edge latency percentiles rather than offline accuracy alone."
        )
    elif profile == "cyber":
        core = (
            "Evaluation should use MITRE ATT&CK-aligned campaign replay, EDR-labeled intrusion sets, and analyst-centric "
            "metrics (time-to-triage, containment delay, alert precision under volume stress) instead of generic throughput baselines."
        )
    elif profile == "medical_imaging":
        core = (
            "Evaluation should use multi-site screening holdouts with AUC/sensitivity at fixed specificity, calibration error, "
            "and reader-workflow latency—not generic ImageNet-style transfer claims."
        )
    else:
        core = "Evaluation must tie datasets, baselines, and metrics directly to the operational objective and deployment KPI."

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
    clusters = ", ".join(list(cluster_names)[:4]) if cluster_names else "domain-native methodological lines"
    if profile == "aviation":
        return _clean(
            f"Literature on {topic} clusters around {clusters}. Dominant methods emphasize spatiotemporal graph models and "
            "point forecasting, but deployment literature shows weaknesses in multi-airport synchronization, weather-aware "
            "rerouting, and calibrated uncertainty under ATC workload spikes. Benchmark studies often omit runway-occupancy "
            "coupling and rare-regime congestion diffusion.",
            limit=820,
        )
    if profile == "industrial":
        return _clean(
            f"Prior work on {topic} spans {clusters}, with strong offline detection benchmarks but limited evidence on "
            "cross-camera synchronization, edge latency stability, and rare PPE violations under factory perturbations. "
            "Scalability analyses rarely capture supervisor-trustworthy escalation under sustained shift load.",
            limit=820,
        )
    if profile == "cyber":
        return _clean(
            f"Existing studies in {topic} concentrate on {clusters}, yet enterprise deployments report gaps in end-to-end "
            "attack-chain reasoning, schema-robust correlation, and analyst-queue stability during sustained campaigns. "
            "Benchmark suites frequently isolate telemetry channels instead of validating containment under operational alert volume.",
            limit=820,
        )
    consensus = _scrub_text(str(landscape.get("literature_consensus") or ""))
    if consensus and not _contains_forbidden(consensus):
        return consensus
    return _clean(
        f"The literature on {topic} highlights methodological progress in {clusters}, while deployment and uncertainty "
        "analyses remain thinner than benchmark leaderboard gains suggest.",
        limit=820,
    )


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
    out = dict(result)
    topic = str(out.get("topic") or "")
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

    return apply_scientific_realism(out)
