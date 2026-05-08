from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List


@dataclass(frozen=True)
class DomainRequirement:
    domain_key: str
    title: str
    datasets: List[str]
    methods: List[str]
    metrics: List[str]
    required_agents: List[str]
    working_protocol: List[str]


DOMAIN_REQUIREMENTS: Dict[str, DomainRequirement] = {
    "air_quality": DomainRequirement(
        domain_key="air_quality",
        title="Air Pollution / Atmospheric Forecasting",
        datasets=[
            "Beijing Multi-Site Air Quality (UCI)",
            "OpenAQ historical measurements",
            "ERA5 meteorological reanalysis (ECMWF/CDS)",
        ],
        methods=["LSTM/GRU", "XGBoost or LightGBM", "TCN or TFT", "CTM proxy baseline (CMAQ/WRF-Chem when available)"],
        metrics=["RMSE", "MAE", "MAPE", "Diebold-Mariano significance test"],
        required_agents=["air_pollution", "atmospheric_systems", "climate_science", "geospatial_analysis"],
        working_protocol=[
            "Align pollutant + meteorological signals before modeling.",
            "Use chronological split and avoid leakage.",
            "Run horizon-wise superiority testing with confidence intervals.",
            "Validate memory assumptions through autocorrelation analysis.",
        ],
    ),
    "flood_hydrology": DomainRequirement(
        domain_key="flood_hydrology",
        title="Flood Forecasting / Urban Hydrology",
        datasets=[
            "River gauge or urban drainage observations",
            "Rainfall radar/satellite products",
            "Terrain and land-use geospatial layers",
        ],
        methods=["Seq2Seq temporal forecasting", "Hydrology-aware baseline", "Spatiotemporal graph or raster fusion models"],
        metrics=["NSE", "RMSE", "MAE", "Lead-time robustness"],
        required_agents=["hydrology", "flood_prediction", "geospatial_analysis", "remote_sensing"],
        working_protocol=[
            "Model rainfall-runoff lag explicitly.",
            "Stress test for extreme events and rare peaks.",
            "Report uncertainty bands for operational use.",
            "Evaluate generalization across catchments/zones.",
        ],
    ),
    "health_lifescience": DomainRequirement(
        domain_key="health_lifescience",
        title="Healthcare / Life Sciences",
        datasets=["Clinical cohort datasets", "Biomedical repositories", "Imaging/genomics datasets"],
        methods=["Temporal clinical modeling", "Survival-aware modeling", "Bias-aware validation"],
        metrics=["AUROC", "AUPRC", "MAE/RMSE (regression tasks)", "Calibration error"],
        required_agents=["healthcare_ai", "bioinformatics", "medical_imaging", "epidemiology"],
        working_protocol=[
            "Separate patient-level splits to avoid leakage.",
            "Assess subgroup fairness and calibration.",
            "Use conservative claims and clinical-risk framing.",
            "Document data governance and reproducibility constraints.",
        ],
    ),
    "ai_computing": DomainRequirement(
        domain_key="ai_computing",
        title="AI / Computing Systems",
        datasets=["Benchmark task datasets", "Open research corpora", "System/runtime telemetry where needed"],
        methods=["Strong baseline comparisons", "Ablation studies", "Complexity-aware model design"],
        metrics=["Task accuracy/quality", "Robustness", "Compute efficiency", "Reproducibility consistency"],
        required_agents=["artificial_intelligence", "machine_learning", "deep_learning", "data_science"],
        working_protocol=[
            "Define baseline and novelty deltas explicitly.",
            "Run ablation and sensitivity checks.",
            "Track compute-cost versus quality trade-offs.",
            "Include reproducibility artifacts for each run.",
        ],
    ),
    "cross_domain": DomainRequirement(
        domain_key="cross_domain",
        title="Cross-Domain Research",
        datasets=["Domain-native datasets from each participating domain"],
        methods=["Interdisciplinary fusion", "Knowledge graph reasoning", "Multi-objective planning"],
        metrics=["Domain-consistency score", "Novelty score", "Feasibility score", "Integrity score"],
        required_agents=["interdisciplinary_fusion", "knowledge_graph", "graph_reasoning", "research_integrity"],
        working_protocol=[
            "Keep domain boundaries explicit in every stage.",
            "Document where evidence comes from per domain.",
            "Prevent cross-domain contamination of unsupported claims.",
            "Validate merged hypotheses with explicit traceability.",
        ],
    ),
}


def infer_domain_key(topic: str) -> str:
    lowered = (topic or "").lower()
    if any(k in lowered for k in ["air pollution", "air quality", "atmospheric", "aqi", "pm2.5", "pm10"]):
        return "air_quality"
    if any(k in lowered for k in ["flood", "hydrology", "runoff", "watershed", "drainage"]):
        return "flood_hydrology"
    if any(k in lowered for k in ["clinical", "biomarker", "epidemiology", "healthcare", "medical", "drug"]):
        return "health_lifescience"
    if any(k in lowered for k in ["machine learning", "deep learning", "llm", "nlp", "vision", "reinforcement"]):
        return "ai_computing"
    return "cross_domain"


def build_domain_requirements_brief(topic: str) -> str:
    key = infer_domain_key(topic)
    req = DOMAIN_REQUIREMENTS[key]
    lines = [
        f"Domain Requirement Profile: {req.title}",
        f"- Domain Key: {req.domain_key}",
        "- Required Datasets:",
        *[f"  - {item}" for item in req.datasets],
        "- Required Methods:",
        *[f"  - {item}" for item in req.methods],
        "- Required Metrics:",
        *[f"  - {item}" for item in req.metrics],
        "- Required Agent Focus:",
        *[f"  - {item}" for item in req.required_agents],
        "- Working Protocol:",
        *[f"  - {item}" for item in req.working_protocol],
    ]
    return "\n".join(lines)
