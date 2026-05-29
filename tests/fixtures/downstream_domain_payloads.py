"""Realistic domain payloads for downstream report rendering and tests."""

from __future__ import annotations

from typing import Any, Dict, List

DomainPayloadBuilder = Dict[str, Any]

DOMAINS = ("aviation", "industrial", "cyber", "medical")


def aviation_payload() -> DomainPayloadBuilder:
    topic = (
        "Real-Time Air Traffic Congestion Prediction with Weather-Aware "
        "Rerouting and Multi-Airport ATC Coordination"
    )
    return {
        "topic": topic,
        "mission": topic,
        "constraints": (
            "sub-minute inference latency; multi-airport ADS-B synchronization; "
            "controller-facing decision support; calibrated uncertainty under peak traffic"
        ),
        "goals": "Deliver controller-trustworthy congestion forecasts under peak traffic and weather stress.",
        "domain_intelligence": {
            "canonical_family": "aviation_intelligence",
            "scientific_domain": "networking",
            "exact_keyword_hits": ["ads-b", "atc", "runway", "airspace", "congestion", "rerouting"],
            "modality_labels": ["ads-b trajectories", "runway occupancy", "weather fronts"],
            "routing_confidence": 0.91,
            "routing_rationale": "Resolved from aviation intelligence aliases and ATC terminology.",
            "top_family_candidates": [{"family": "aviation_intelligence", "score": 12}],
        },
        "gap_intelligence": {
            "unresolved_scientific_bottlenecks": [
                "Spatiotemporal graph models still decouple runway occupancy from en-route congestion diffusion.",
            ],
            "deployment_weaknesses": [
                "Controller workflows lack stable inference when ADS-B gaps coincide with weather reroute cascades.",
            ],
            "robustness_weaknesses": [
                "Calibrated uncertainty collapses under rare-regime traffic and multi-airport synchronization delay.",
            ],
            "benchmark_limitations": [
                "Traffic tensor benchmarks under-specify ATC coordination latency and runway saturation coupling.",
            ],
            "literature_contradictions": [
                "Published congestion models disagree on whether weather-aware rerouting generalizes across hub airports.",
            ],
        },
        "problem_statement_lock": {"statement": "", "problem_tokens": ["ads-b", "atc", "congestion", "runway"]},
        "benchmark_intelligence": {
            "mandatory_baselines": ["DCRNN baseline", "Graph WaveNet"],
            "benchmark_risks": ["Hub-airport shift not represented in training tensors"],
        },
        "benchmark_family_lock": {"family": "metroplex congestion benchmark"},
        "deployment_family_lock": {"family": "regional atm operations room"},
        "operational_environment_lock": {
            "robustness_constraints": ["sub-minute inference", "multi-airport sync"]
        },
        "infrastructure_assumptions_lock": {
            "assumptions": ["redundant ADS-B ingest", "on-prem inference cluster", "controller API gateway"]
        },
        "ranked_references": [
            {
                "title": "Graph Spatiotemporal Congestion Forecasting for Metroplex Airspace",
                "venue": "Transportation Research Part C",
                "year": "2024",
                "citations": "38",
                "methodology_family": "Spatiotemporal Graph Forecasting",
                "mentioned_datasets": ["METR-LA", "PEMS-BAY"],
                "reported_metrics": ["MAE", "RMSE", "prediction interval coverage"],
            },
            {
                "title": "Weather-Front Aware Trajectory Rerouting under ADS-B Uncertainty",
                "venue": "IEEE Transactions on Intelligent Transportation Systems",
                "year": "2023",
                "citations": "52",
                "methodology_family": "Trajectory Propagation Models",
                "mentioned_datasets": ["OpenSky ADS-B"],
            },
        ],
        "cluster_names": [
            "Real-Time Air Traffic Congestion Prediction",
            "Weather-Aware Airspace Coordination",
            "Runway Occupancy and Scheduling Analytics",
            "ADS-B Trajectory and ATC Coordination",
        ],
    }


def industrial_payload() -> DomainPayloadBuilder:
    topic = "Real-Time PPE Compliance and Hazard Detection on Multi-Camera Factory Floors"
    return {
        "topic": topic,
        "mission": topic,
        "constraints": "sub-200ms edge latency; cross-camera synchronization; OSHA escalation workflows",
        "goals": "Reduce preventable injuries through dependable hazard detection under shift-long operation.",
        "domain_intelligence": {
            "canonical_family": "industrial_phm",
            "scientific_domain": "computer vision",
            "exact_keyword_hits": ["ppe", "hazard", "factory", "edge", "occlusion"],
            "modality_labels": ["fixed cameras", "worker proximity", "hazard zones"],
            "routing_confidence": 0.88,
            "top_family_candidates": [{"family": "industrial_phm", "score": 10}],
        },
        "gap_intelligence": {
            "unresolved_scientific_bottlenecks": [
                "Vision models fail when occlusions break temporal continuity across hazard zones.",
            ],
            "deployment_weaknesses": [
                "Supervisor escalation paths destabilize when edge nodes throttle during line surges.",
            ],
            "robustness_weaknesses": [
                "Rare PPE violations remain under-detected under lighting shift and camera dropout.",
            ],
            "benchmark_limitations": [
                "Safety benchmarks omit cross-camera sync and shift-long false-alarm budgeting.",
            ],
        },
        "problem_statement_lock": {"statement": "", "problem_tokens": ["ppe", "hazard", "factory", "edge"]},
        "benchmark_intelligence": {
            "mandatory_baselines": ["YOLO safety baseline", "SlowFast temporal model"],
            "benchmark_risks": ["Site layout shift not represented"],
        },
        "benchmark_family_lock": {"family": "factory safety vision benchmark"},
        "deployment_family_lock": {"family": "edge factory operations"},
        "operational_environment_lock": {"robustness_constraints": ["sub-200ms inference", "multi-camera sync"]},
        "infrastructure_assumptions_lock": {
            "assumptions": ["edge GPU fleet", "VLAN video ingest", "supervisor dashboard"]
        },
        "ranked_references": [
            {
                "title": "Occlusion-Aware PPE Monitoring with Multi-Camera Fusion",
                "venue": "Journal of Safety Research",
                "year": "2024",
                "citations": "19",
                "mentioned_datasets": ["Factory-Safety-10K"],
                "reported_metrics": ["recall", "false alarm rate", "latency p95"],
            },
        ],
        "cluster_names": [
            "Real-Time PPE Compliance Monitoring",
            "Hazard-Aware Worker Safety Analytics",
            "Factory Floor Vision and Risk Detection",
            "Edge-Deployed Occupational Safety Systems",
        ],
    }


def cyber_payload() -> DomainPayloadBuilder:
    topic = "Enterprise SOC Threat Correlation with EDR and Network Telemetry Fusion"
    return {
        "topic": topic,
        "mission": topic,
        "constraints": "sub-minute correlation latency; analyst triage budgets; schema-robust parsers",
        "goals": "Contain lateral movement before triage queues saturate.",
        "domain_intelligence": {
            "canonical_family": "cybersecurity",
            "scientific_domain": "Cybersecurity Intelligence",
            "exact_keyword_hits": ["edr", "siem", "soc", "mitre", "lateral movement"],
            "routing_confidence": 0.9,
            "top_family_candidates": [{"family": "cybersecurity", "score": 11}],
        },
        "gap_intelligence": {
            "unresolved_scientific_bottlenecks": [
                "Attack-chain models still isolate EDR alerts from network-flow progression.",
            ],
            "deployment_weaknesses": [
                "Analyst workflows break down when alert volume exceeds triage capacity during campaigns.",
            ],
            "robustness_weaknesses": [
                "Novel TTP generalization weakens under telemetry schema drift.",
            ],
            "benchmark_limitations": [
                "Static attack corpora under-represent multi-stage enterprise campaigns.",
            ],
        },
        "problem_statement_lock": {"statement": "", "problem_tokens": ["edr", "soc", "mitre", "siem"]},
        "benchmark_intelligence": {
            "mandatory_baselines": ["graph threat baseline", "Transformer IDS"],
            "benchmark_risks": ["Campaign replay not enterprise-scale"],
        },
        "benchmark_family_lock": {"family": "enterprise ids benchmark"},
        "deployment_family_lock": {"family": "soc analyst operations"},
        "operational_environment_lock": {"robustness_constraints": ["alert_latency_budget"]},
        "infrastructure_assumptions_lock": {"assumptions": ["Kafka telemetry bus", "SIEM integration", "tenant isolation"]},
        "ranked_references": [
            {
                "title": "Graph-based Threat Propagation for Enterprise SOCs",
                "venue": "IEEE TDSC",
                "year": "2025",
                "citations": "24",
                "methodology_family": "Attack Chain Correlation",
                "mentioned_datasets": ["CIC-IDS2017", "LANL unified host/network"],
                "reported_metrics": ["time-to-triage", "containment delay"],
            },
        ],
        "cluster_names": [
            "Enterprise SOC Threat Correlation",
            "EDR-Centric Attack Chain Detection",
            "Network Flow Anomaly Analytics",
            "Analyst Triage and Containment Workflows",
        ],
    }


def medical_payload() -> DomainPayloadBuilder:
    topic = "Multi-Site Mammography Screening with Clinician-Calibrated Lesion Assessment"
    return {
        "topic": topic,
        "mission": topic,
        "constraints": "DICOM/PACS integration; reader workflow latency; prevalence-aware calibration",
        "goals": "Support screening programs with deployment-safe diagnostic assistance.",
        "domain_intelligence": {
            "canonical_family": "medical_imaging",
            "scientific_domain": "clinical imaging",
            "exact_keyword_hits": ["mammography", "radiology", "lesion", "screening"],
            "routing_confidence": 0.87,
            "top_family_candidates": [{"family": "medical_imaging", "score": 9}],
        },
        "gap_intelligence": {
            "unresolved_scientific_bottlenecks": [
                "Lesion detectors degrade when scanner ecosystems shift across screening sites.",
            ],
            "deployment_weaknesses": [
                "Clinician trust erodes when calibration drifts under workload spikes.",
            ],
            "robustness_weaknesses": [
                "Subgroup fairness and OOD acquisition remain under-validated.",
            ],
            "benchmark_limitations": [
                "Single-site AUC leaderboards omit multi-site prevalence shift.",
            ],
        },
        "problem_statement_lock": {"statement": "", "problem_tokens": ["mammography", "radiology", "lesion"]},
        "benchmark_intelligence": {"mandatory_baselines": ["ResNet screening baseline"]},
        "benchmark_family_lock": {"family": "multi-site screening holdout"},
        "deployment_family_lock": {"family": "hospital radiology workflow"},
        "infrastructure_assumptions_lock": {"assumptions": ["PACS gateway", "GPU inference node", "audit logging"]},
        "ranked_references": [
            {
                "title": "Multi-Site Mammography Generalization under Acquisition Shift",
                "venue": "Medical Image Analysis",
                "year": "2024",
                "citations": "41",
                "mentioned_datasets": ["CBIS-DDSM", "INbreast"],
                "reported_metrics": ["AUC", "sensitivity at fixed specificity"],
            },
        ],
        "cluster_names": [
            "Clinical Imaging Lesion Detection",
            "Multi-Site Radiology Generalization",
            "Uncertainty-Aware Diagnostic Support",
            "Deployment-Safe Clinical Workflow Integration",
        ],
    }


_BUILDERS = {
    "aviation": aviation_payload,
    "industrial": industrial_payload,
    "cyber": cyber_payload,
    "medical": medical_payload,
}


def get_domain_payload(domain: str) -> DomainPayloadBuilder:
    key = domain.strip().lower()
    if key not in _BUILDERS:
        raise ValueError(f"Unknown domain {domain!r}. Choose from: {', '.join(_BUILDERS)}")
    return _BUILDERS[key]()
