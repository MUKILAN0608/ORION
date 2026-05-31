"""Scientific realism evolution: researcher-grade reasoning, infrastructure translation, narrative continuity."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Tuple

# Re-export profile resolution from downstream refinement
from orion_downstream_refinement import (
    _clean,
    _clean_preserving_lines,
    _contains_forbidden,
    _profile_from_result,
    _registry_family_for_topic,
    _resolve_gap_domain_profile,
    _scrub_text,
)

_FORBIDDEN_ORCHESTRATION = (
    "novelty realism",
    "architecture stacking penalty",
    "field saturation estimate",
    "gap coverage score",
    "ontology-native",
    "evidence-led synthesis",
    "evidence led synthesis",
    "stage-level mitigation",
    "mission-derived benchmark",
    "mission native",
    "canonical contract",
    "orchestration diagnostics",
    "governance advisory",
    "validator trace",
    "execution gate",
    "deployment family",
    "benchmark family",
    "retrieval-first",
    "ontology-native execution",
    "underrepresented ecosystems",
    "this report is framed",
    "this report delivers",
    "the report concludes that",
    "partial improvements",
    "fusion_pipeline",
    "multiple_modalities",
    "operator_review_loop",
    "production_line_systems",
    "threat_response_hooks",
    "ai coordination systems",
    "forecasting intelligence",
    "diagnostic evidence analytics",
    "collect → preprocess",
    "collect, preprocess",
    "feature extraction scaffolding",
)

_INFRA_PLACEHOLDER_MAP: Dict[str, Dict[str, str]] = {
    "aviation": {
        "fusion_pipeline": "ADS-B and runway-state stream fusion",
        "multiple_modalities": "ADS-B, runway occupancy, and weather-front feeds",
        "operator_review_loop": "ATC coordination and controller decision loops",
        "production_line_systems": "multi-airport traffic synchronization fabric",
        "threat_response_hooks": "reroute and ground-delay coordination hooks",
        "telemetry bus": "aviation telemetry synchronization bus",
        "edge node": "airport-edge inference node",
        "model registry": "ATC-facing model registry",
    },
    "industrial": {
        "fusion_pipeline": "multi-camera hazard fusion pipeline",
        "multiple_modalities": "synchronized factory-floor camera arrays",
        "operator_review_loop": "supervisor escalation dashboards",
        "production_line_systems": "factory-floor monitoring systems",
        "threat_response_hooks": "hazard containment and line-stop hooks",
        "telemetry bus": "shop-floor video and sensor bus",
        "edge node": "line-edge inference appliance",
        "model registry": "site calibration and model registry",
    },
    "cyber": {
        "fusion_pipeline": "attack-path correlation pipeline",
        "multiple_modalities": "EDR, identity, and network-flow telemetry",
        "operator_review_loop": "SOC analyst triage workflows",
        "production_line_systems": "enterprise incident response infrastructure",
        "threat_response_hooks": "SIEM/XDR containment playbooks",
        "telemetry bus": "security telemetry normalization bus",
        "edge node": "regional correlation service",
        "model registry": "detection model and parser registry",
    },
    "medical_imaging": {
        "fusion_pipeline": "multi-site screening harmonization pipeline",
        "multiple_modalities": "PACS-integrated acquisition streams",
        "operator_review_loop": "radiologist reading and audit workflows",
        "production_line_systems": "hospital screening coordination systems",
        "threat_response_hooks": "worklist escalation and recall hooks",
        "telemetry bus": "PACS/RIS integration bus",
        "edge node": "hospital GPU inference cluster",
        "model registry": "site-specific calibration registry",
    },
    "disaster": {
        "fusion_pipeline": "GIS and satellite telemetry fusion pipeline",
        "multiple_modalities": "seismic, InSAR, aerial imagery, and field-sensor feeds",
        "operator_review_loop": "rescue coordination and field-assessment workflows",
        "production_line_systems": "emergency operations coordination fabric",
        "threat_response_hooks": "shelter routing and resource dispatch hooks",
        "telemetry bus": "disaster sensor and GIS ingestion bus",
        "edge node": "field coordination gateway",
        "model registry": "damage-assessment model registry",
    },
    "airport_logistics": {
        "fusion_pipeline": "RFID and conveyor telemetry fusion pipeline",
        "multiple_modalities": "baggage scans, conveyor state, and terminal transfer events",
        "operator_review_loop": "ground-crew escalation and passenger-service workflows",
        "production_line_systems": "baggage-handling synchronization fabric",
        "threat_response_hooks": "misroute and loss-prediction alert hooks",
        "telemetry bus": "terminal baggage telemetry bus",
        "edge node": "sortation-lane edge gateway",
        "model registry": "routing-policy calibration registry",
    },
    "weather": {
        "fusion_pipeline": "radar and roadside sensor fusion pipeline",
        "multiple_modalities": "NWP outputs, radar reflectivity, and road-condition probes",
        "operator_review_loop": "transport operations and maintenance dispatch loops",
        "production_line_systems": "hazard propagation and nowcast serving fabric",
        "threat_response_hooks": "road-closure and treatment dispatch hooks",
        "telemetry bus": "climate and radar stream bus",
        "edge node": "regional nowcast edge node",
        "model registry": "seasonal calibration registry",
    },
    "maritime": {
        "fusion_pipeline": "AIS and marine radar fusion pipeline",
        "multiple_modalities": "AIS tracks, port state, and sea-state feeds",
        "operator_review_loop": "VTS coordination and harbor-master workflows",
        "production_line_systems": "vessel traffic synchronization fabric",
        "threat_response_hooks": "route-deviation and congestion alert hooks",
        "telemetry bus": "marine traffic telemetry bus",
        "edge node": "harbor-edge inference node",
        "model registry": "route-policy model registry",
    },
}

_PROFILE_INFRA_VOCAB: Dict[str, List[str]] = {
    "aviation": [
        "ADS-B radar synchronization",
        "weather-stream coordination",
        "distributed airport traffic synchronization",
        "runway occupancy coordination",
        "airspace graph synchronization",
        "stream buffering at regional ATM brokers",
        "inference schedulers behind controller APIs",
    ],
    "cyber": [
        "SIEM/XDR orchestration",
        "telemetry stream normalization",
        "SOC remediation workflows",
        "attack-path correlation pipelines",
        "distributed incident response infrastructure",
        "Kafka-style telemetry brokers",
        "failover between correlation shards",
    ],
    "industrial": [
        "edge camera synchronization",
        "factory-floor monitoring systems",
        "supervisor escalation dashboards",
        "industrial control integration",
        "low-latency hazard inference",
        "VLAN-isolated video ingest",
        "distributed edge failover",
    ],
    "medical_imaging": [
        "PACS/RIS integration",
        "radiologist reading workflows",
        "scanner harmonization pipelines",
        "screening queue coordination",
        "clinician auditability infrastructure",
        "DICOM gateway buffering",
        "multi-site inference routing",
    ],
}


@dataclass
class ReportNarrativeMemory:
    """Single-document memory: tone, bottlenecks already stated, forbidden repeated intros."""

    topic: str
    profile: str
    constraints: str
    used_bottleneck_phrases: List[str] = field(default_factory=list)
    used_openers: List[str] = field(default_factory=list)
    operational_context: str = ""
    deployment_assumptions: str = ""

    def note_bottleneck(self, phrase: str) -> None:
        p = _clean(phrase, limit=120).lower()
        if p and p not in self.used_bottleneck_phrases:
            self.used_bottleneck_phrases.append(p)

    def opener_used(self, phrase: str) -> bool:
        return phrase.lower() in self.used_openers

    def mark_opener(self, phrase: str) -> None:
        self.used_openers.append(phrase.lower())


def scrub_visible_prose(text: str, profile: str) -> str:
    """Remove orchestration framing and translate infrastructure placeholders."""
    if not text:
        return text
    out = _translate_infrastructure(text, profile)
    out = re.sub(r"(?im)^this report is framed as[^\n]*\n?", "", out)
    out = re.sub(r"(?im)^(hallucination prevention|research integrity|consistency validation) agent:.*$", "", out)
    out = re.sub(r"\n{3,}", "\n\n", out).strip()
    return out


def build_operational_risk_narrative(profile: str, topic: str) -> str:
    if profile == "aviation":
        return _clean(
            f"Operational risk for {topic} concentrates on synchronization loss between ADS-B ingestion, runway-state updates, "
            "and controller-facing latency. Failure diagnostics should trace reroute cascades, buffer saturation at regional brokers, "
            "and calibration drift during rare-regime traffic rather than isolated prediction error.",
            limit=720,
        )
    if profile == "industrial":
        return _clean(
            f"Operational risk for {topic} emerges from cross-camera desynchronization, edge overload, and supervisor alert fatigue. "
            "Diagnostics should quantify false-alarm budgets, occlusion propagation, and network degradation on the shop floor.",
            limit=720,
        )
    if profile == "cyber":
        return _clean(
            f"Operational risk for {topic} tracks schema drift, SIEM queue saturation, and containment delay during campaigns. "
            "Diagnostics should correlate parser health, analyst triage depth, and lateral-movement timelines—not channel accuracy alone.",
            limit=720,
        )
    if profile == "medical_imaging":
        return _clean(
            f"Operational risk for {topic} couples scanner drift, prevalence shift, and radiologist workload escalation. "
            "Diagnostics should monitor worklist latency, override rates, and acquisition-quality degradation across sites.",
            limit=720,
        )
    return _clean(
        f"Operational risk for {topic} should be evaluated through synchronization failure, infrastructure overload, "
        "and uncertainty propagation under sustained deployment load.",
        limit=600,
    )


def _translate_infrastructure(text: str, profile: str) -> str:
    if not text:
        return text
    out = str(text)
    mapping = {**_INFRA_PLACEHOLDER_MAP.get(profile, {}), **_INFRA_PLACEHOLDER_MAP.get("aviation", {})}
    for placeholder, replacement in mapping.items():
        out = re.sub(re.escape(placeholder), replacement, out, flags=re.I)
    out = re.sub(r"\b([a-z]+)_([a-z]+)\b", lambda m: f"{m.group(1)} {m.group(2)}", out)
    for term in _FORBIDDEN_ORCHESTRATION:
        out = re.sub(re.escape(term), "", out, flags=re.I)
    return re.sub(r"\s+", " ", out).strip()


def _sentence_variants(paragraphs: List[str]) -> str:
    """Light cadence variation: merge short sentences, avoid duplicate transitions."""
    text = "\n\n".join(p for p in paragraphs if p).strip()
    text = re.sub(r"\b(Furthermore|Moreover|Additionally),?\s+", "", text, flags=re.I)
    text = re.sub(r"\bIn summary,?\s+", "Taken together, ", text, flags=re.I)
    return text


def _gap_overlap_ratio(text: str, gap: str) -> float:
    if not text or not gap:
        return 0.0
    gap_tokens = set(re.findall(r"[a-z]{5,}", gap.lower()))
    text_tokens = set(re.findall(r"[a-z]{5,}", text.lower()))
    if not gap_tokens:
        return 0.0
    return len(gap_tokens & text_tokens) / max(len(gap_tokens), 1)


def build_operational_methodology_flow(topic: str, profile: str, constraints: str) -> str:
    """Systems-native operational flows (not ML pipeline templates)."""
    c = _clean(constraints, limit=100)
    if profile == "aviation":
        flow = (
            f"Systems workflow for {topic}:\n"
            "airspace occupancy propagation → trajectory synchronization across sectors → "
            "weather-front adaptation at regional boundaries → runway coordination under saturation → "
            "congestion diffusion analysis across connected airports → uncertainty-aware rerouting under latency envelopes → "
            "ATC-assisted conflict resolution with rollback-safe inference releases."
        )
    elif profile == "industrial":
        flow = (
            f"Systems workflow for {topic}:\n"
            "hazard-zone camera synchronization → occlusion-aware temporal fusion on the edge → "
            "PPE and proximity violation scoring → supervisor escalation through plant dashboards → "
            "shift-long stability monitoring → OSHA-auditable containment actions when rare violations propagate."
        )
    elif profile == "cyber":
        flow = (
            f"Systems workflow for {topic}:\n"
            "telemetry ingestion into normalized schemas → attack-sequence correlation across EDR and flow logs → "
            "lateral movement propagation modeling → analyst prioritization within SOC queues → "
            "containment orchestration through SIEM/XDR playbooks → remediation coordination with tenant-isolated audit trails."
        )
    elif profile == "medical_imaging":
        flow = (
            f"Systems workflow for {topic}:\n"
            "scanner harmonization across sites → lesion-context reasoning with prevalence calibration → "
            "radiologist triage integration through PACS worklists → uncertainty-aware screening support → "
            "auditability synchronization for clinician overrides → workflow-aware deployment under hospital IT governance."
        )
    else:
        flow = (
            f"Systems workflow for {topic}:\n"
            "operational telemetry alignment → domain-native inference under measured latency → "
            "uncertainty calibration tied to field KPIs → stress validation under infrastructure perturbation → "
            "controlled production rollout with failover and drift monitoring."
        )
    if c:
        flow += f"\nBinding constraints: {c}."
    return flow


def build_deployment_topology_narrative(topic: str, profile: str, result: Dict[str, Any]) -> str:
    vocab = _PROFILE_INFRA_VOCAB.get(profile, [])
    infra_raw = ", ".join(
        _translate_infrastructure(str(x), profile)
        for x in list((result.get("infrastructure_assumptions_lock") or {}).get("assumptions") or [])[:4]
    )
    if profile == "aviation":
        body = (
            f"Deployment topology for {topic} couples cloud-trained models with on-prem inference at regional ATM centers. "
            "ADS-B and runway feeds enter stream buffers with timestamp alignment; distributed caching reduces repeated graph "
            "feature materialization during peak traffic. Inference schedulers route low-latency predictions to controller-facing "
            "APIs while failover paths preserve service during broker overload or partial radar gaps. "
            "Edge preprocessing at airport nodes absorbs weather-front bursts before they saturate central correlation services."
        )
    elif profile == "industrial":
        body = (
            f"Deployment topology for {topic} distributes vision inference across line-edge GPUs with a central model registry. "
            "Cross-camera synchronization uses a shop-floor telemetry bus; supervisor dashboards consume ranked alerts with "
            "sub-200ms budgets. Failover shifts inference to secondary edge nodes when primary GPUs throttle, and distributed "
            "caching stores per-line calibration state to avoid full retraining on layout changes."
        )
    elif profile == "cyber":
        body = (
            f"Deployment topology for {topic} places correlation engines adjacent to SIEM/XDR ingestion with Kafka-style "
            "telemetry brokers. Parsers hot-swap under schema drift; inference schedulers prioritize chains before analyst "
            "queues overflow. Hybrid cloud analytics respect tenant isolation while regional failover preserves correlation "
            "during campaign-scale alert spikes."
        )
    elif profile == "medical_imaging":
        body = (
            f"Deployment topology for {topic} routes DICOM traffic through hospital gateways into GPU clusters with "
            "PACS/RIS-integrated release gates. Multi-site harmonization runs in batch windows; near-real-time inference serves "
            "screening queues with latency-bounded worklist updates. Failover preserves read-only diagnostic support if a site "
            "scanner drifts or a regional cluster saturates."
        )
    else:
        body = (
            f"Production topology for {topic} should document edge/cloud partitioning, stream buffering, inference scheduling, "
            "distributed caching, and explicit failover under realistic load."
        )
    if vocab:
        body += " Core infrastructure elements include " + "; ".join(vocab[:4]) + "."
    if infra_raw and infra_raw.lower() not in body.lower():
        body += f" Documented site assumptions: {infra_raw}."
    return _clean(body, limit=920)


def build_reviewer_literature_narrative(
    topic: str,
    profile: str,
    cluster_names: Sequence[str],
    refs: Sequence[Dict[str, Any]],
) -> str:
    clusters = ", ".join(list(cluster_names)[:4]) if cluster_names else "the dominant methodological lines"
    venues = list(
        dict.fromkeys(
            str((r or {}).get("venue") or "")[:80]
            for r in refs
            if isinstance(r, dict) and str((r or {}).get("venue") or "").strip()
        )
    )[:4]

    if profile == "aviation":
        critique = (
            f"Reviewer reading of {topic}: the {clusters} literature advances leaderboard accuracy but often "
            "treats benchmark tensors as stationary and under-models runway–en-route coupling. Dataset assumptions "
            "frequently freeze weather regimes; deployment studies rarely stress multi-airport synchronization failure. "
            "Evaluation methodology emphasizes MAE/RMSE without calibrated delay-risk metrics under ATC workload escalation. "
            "Operational realism weakens when rerouting cascades and radar gaps are absent from stress protocols."
        )
    elif profile == "industrial":
        critique = (
            f"Reviewer reading of {topic}: {clusters} show strong curated-scene detection yet seldom report "
            "cross-camera desynchronization under plant network degradation. Annotation quality varies by site; "
            "institutional reproducibility is limited when calibration packs are undisclosed. Scalability claims "
            "rarely include edge overload during occlusion bursts or supervisor false-alarm budgets across shifts."
        )
    elif profile == "cyber":
        critique = (
            f"Reviewer reading of {topic}: {clusters} improve channel-wise detection but under-test end-to-end "
            "campaign replay with schema drift. Benchmark assumptions often isolate EDR from flow telemetry; "
            "deployment realism suffers when analyst-queue saturation and containment delay are not primary metrics. "
            "Institutional reproducibility is weak without documented parser versions and tenant-specific baselines."
        )
    elif profile == "medical_imaging":
        critique = (
            f"Reviewer reading of {topic}: {clusters} report strong single-site AUC yet under-address scanner drift, "
            "prevalence shift, and radiologist workload coupling. Dataset assumptions hide acquisition-quality degradation; "
            "evaluation methodology rarely measures workflow latency or auditability under screening surges. "
            "Multi-site reproducibility remains thin without harmonized DICOM pipelines and reader-protocol disclosure."
        )
    else:
        critique = (
            f"Reviewer reading of {topic}: progress in {clusters} is visible on standard benchmarks, but deployment "
            "assumptions, annotation quality, and operational stress metrics are inconsistently reported."
        )
    if venues:
        critique += " Representative venues include " + ", ".join(venues) + "."
    return _clean(critique, limit=920)


def build_domain_stress_narrative(profile: str, topic: str) -> str:
    if profile == "aviation":
        return _clean(
            f"Operational stress for {topic} must exercise cascading airport rerouting, runway closure propagation, "
            "weather-front synchronization failure, congestion diffusion spikes, and high-density airspace overload. "
            "Tests should measure whether inference remains stable when stream buffers saturate and controller-facing "
            "latency budgets are breached during coordinated reroute storms.",
            limit=780,
        )
    if profile == "industrial":
        return _clean(
            f"Operational stress for {topic} must exercise cross-camera desynchronization, PPE occlusion propagation, "
            "edge inference overload, hazardous-zone latency spikes, and factory-floor network degradation. "
            "Validation should capture supervisor escalation stability when alert rates surge across a shift.",
            limit=780,
        )
    if profile == "cyber":
        return _clean(
            f"Operational stress for {topic} must exercise campaign-scale lateral movement, SIEM queue overflow, "
            "telemetry schema poisoning, attack-path escalation under parser drift, and distributed containment delay. "
            "Scenarios should reflect analyst triage saturation rather than offline corpus accuracy alone.",
            limit=780,
        )
    if profile == "medical_imaging":
        return _clean(
            f"Operational stress for {topic} must exercise scanner drift, prevalence shift, longitudinal screening variation, "
            "radiologist workload escalation, and acquisition-quality degradation. Holdout design should stress "
            "worklist latency and clinician override rates—not only static AUC on curated slices.",
            limit=780,
        )
    return _clean(
        f"Stress protocols for {topic} should target distribution shift, rare events, infrastructure overload, "
        "synchronization failure, and runtime instability under sustained operational load.",
        limit=700,
    )


def build_senior_verdict(
    result: Dict[str, Any],
    gap_contract: Dict[str, Any],
    memory: ReportNarrativeMemory,
) -> str:
    """Senior reviewer conclusion — never restate gap prose."""
    profile = memory.profile
    topic = memory.topic
    refs = len(list(result.get("ranked_references") or []))

    if profile == "aviation":
        p1 = (
            "From a deployment-readiness standpoint, the proposed direction is credible when it closes the synchronization "
            "gap between trajectory forecasting and ATC-facing decision latency. Infrastructure feasibility is realistic "
            "if regional brokers, stream buffers, and on-prem inference nodes are sized for peak reroute storms—not average traffic."
        )
        p2 = (
            "Scientific contribution maturity is sufficient for a systems-oriented venue when uncertainty calibration and "
            "multi-airport stress are demonstrated end-to-end. Translational potential is highest for metroplex operators "
            "already investing in ADS-B fusion; publication potential is strong with benchmark-grounded congestion metrics "
            "and explicit weather-front stress."
        )
        p3 = (
            "Robustness expectations should assume rare-regime failure until proven otherwise; engineering readiness improves "
            "materially once failover paths and controller-API rollback are validated under sustained overload."
        )
    elif profile == "industrial":
        p1 = (
            "Deployment readiness hinges on edge stability across heterogeneous lines rather than leaderboard detection scores. "
            "Infrastructure feasibility is achievable when camera sync, GPU headroom, and supervisor dashboards are co-designed."
        )
        p2 = (
            "Scientific maturity is adequate for applied safety venues if rare violations and cross-camera stress are central "
            "evaluation axes. Scalability across plants depends on calibration discipline; publication potential is favorable "
            "with shift-long false-alarm reporting."
        )
        p3 = (
            "Engineering readiness remains conditional until edge failover and network degradation scenarios are exercised "
            "at production alert rates."
        )
    elif profile == "cyber":
        p1 = (
            "Deployment readiness is plausible when correlation latency and analyst workflows are co-evaluated with containment outcomes. "
            "Infrastructure feasibility requires schema-robust parsers and tenant-isolated brokers sized for campaign volume."
        )
        p2 = (
            "Scientific contribution maturity is competitive for security venues if attack-chain reasoning is validated holistically. "
            "Translational potential is significant for SOCs with mature SIEM/XDR plumbing; publication potential depends on "
            "campaign-replay transparency."
        )
        p3 = (
            "Robustness under schema drift and queue saturation should be treated as a release gate, not an afterthought."
        )
    else:
        p1 = (
            f"The program on {topic} is scientifically promising when benchmark claims are paired with deployment KPIs "
            f"and infrastructure stress evidence ({refs} ranked anchors in corpus)."
        )
        p2 = (
            "Translational and publication potential increase when evaluation reports latency, synchronization, and failover "
            "behavior alongside accuracy metrics."
        )
        p3 = "Engineering readiness should be judged on operational envelopes, not offline scores alone."

    return _sentence_variants([p1, p2, p3])


def apply_scientific_realism(result: Dict[str, Any]) -> Dict[str, Any]:
    """Apply full scientific realism evolution on top of downstream refinement."""
    from orion_downstream_refinement import (
        build_dataset_benchmark_narrative,
        build_research_statement,
        build_scientific_contribution_prose,
        build_reproducibility_prose,
        refine_domain_classification,
    )

    out = dict(result)
    topic = str(out.get("topic") or "")
    domain = dict(out.get("domain_intelligence") or {})
    profile = _profile_from_result(out)
    gap_contract = dict(out.get("research_gap_contract") or {})
    constraints = str(out.get("constraints") or "")
    cluster_names = list(out.get("cluster_names") or [])
    refs = list(out.get("ranked_references") or [])

    memory = ReportNarrativeMemory(
        topic=topic,
        profile=profile,
        constraints=constraints,
        operational_context=_clean(gap_contract.get("operational_consequence"), limit=200),
    )

    registry_family = _registry_family_for_topic(topic, domain)
    classification = refine_domain_classification(domain, topic)
    domain = {**domain, **classification, "canonical_family": registry_family}
    out["domain_intelligence"] = domain

    problem = build_research_statement(topic, constraints=constraints, domain=domain, gap_summary="")
    out["problem_statement_lock"] = {**(out.get("problem_statement_lock") or {}), "statement": problem}

    novelty = build_scientific_contribution_prose(topic, profile, gap_contract)
    out["novelty"] = _translate_infrastructure(novelty, profile)
    out["novelty_validation"] = out["novelty"]

    gap_summary = _translate_infrastructure(str(gap_contract.get("summary") or out.get("gap_dossier") or ""), profile)
    if gap_contract:
        gap_contract = {**gap_contract, "summary": gap_summary}
        out["research_gap_contract"] = gap_contract
    out["gap_dossier"] = gap_summary

    out["plan"] = build_operational_methodology_flow(topic, profile, constraints)
    out["deployment_realism_narrative"] = build_deployment_topology_narrative(topic, profile, out)
    out["dataset_benchmark_narrative"] = build_dataset_benchmark_narrative(topic, profile, out)
    out["literature_review_narrative"] = build_reviewer_literature_narrative(
        topic, profile, cluster_names, refs
    )
    out["stress_testing_narrative"] = build_domain_stress_narrative(profile, topic)
    out["reproducibility_narrative"] = _translate_infrastructure(build_reproducibility_prose(out), profile)

    verdict = build_senior_verdict(out, gap_contract, memory)
    output_summary = dict(out.get("output_summary_contract") or {})
    output_summary["conclusion_summary"] = verdict
    out["output_summary_contract"] = output_summary
    out["executive_summary"] = verdict

    overview = dict(out.get("overview_contract") or {})
    overview["domain_classification"] = classification
    overview["problem_statement"] = problem
    overview["research_gap"] = _clean(gap_summary, limit=900)
    out["overview_contract"] = overview

    blueprint = dict(out.get("methodology_blueprint") or {})
    if out.get("plan"):
        blueprint["methodology_narrative"] = _clean_preserving_lines(str(out["plan"]), limit=3200)
        blueprint["plan_context"] = blueprint["methodology_narrative"]
    out["methodology_blueprint"] = blueprint

    risk = build_operational_risk_narrative(profile, topic)
    out["operational_risk_narrative"] = risk
    for key in (
        "failure_diagnostics",
        "hallucination_report",
        "integrity_report",
        "reflection",
        "impact_estimate",
    ):
        raw = str(out.get(key) or "")
        if raw and (
            _contains_forbidden(raw)
            or "this report is framed" in raw.lower()
            or re.search(r"(?i)agent:", raw)
        ):
            out[key] = risk if key == "failure_diagnostics" else ""

    for key in (
        "plan",
        "deployment_realism_narrative",
        "dataset_benchmark_narrative",
        "literature_review_narrative",
        "stress_testing_narrative",
        "reproducibility_narrative",
        "novelty",
        "final_report",
        "research_proposal_markdown",
    ):
        val = out.get(key)
        if isinstance(val, str) and val:
            out[key] = scrub_visible_prose(_scrub_text(val), profile)

    return out


