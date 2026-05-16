from dataclasses import dataclass
import re
from typing import Dict, List, Tuple


@dataclass(frozen=True)
class ImmutableDomainController:
    primary_domain: str
    sub_domain: str
    problem_type: str
    target_system: str
    blocked_terms: Tuple[str, ...]


@dataclass(frozen=True)
class CanonicalExperimentConfig:
    dataset_sources: Tuple[str, ...]
    temporal_resolution: str
    split_strategy: str
    alpha: float
    primary_metrics: Tuple[str, ...]


@dataclass(frozen=True)
class SymbolDefinitionRegistry:
    eb_definition: str
    alpha_definition: str
    psh_definition: str
    lmem_definition: str


def create_symbol_registry() -> SymbolDefinitionRegistry:
    return SymbolDefinitionRegistry(
        eb_definition="Eb(h) = min_{b in B} E^(b)(h)",
        alpha_definition="alpha = 0.05",
        psh_definition="PSH = max { H | forall h <= H: E_model(h) < Eb(h) AND p_DM(h) < alpha }",
        lmem_definition="L_mem denotes the discrete lag corresponding to autocorrelation e-folding time tau.",
    )


def create_task_native_symbol_registry() -> SymbolDefinitionRegistry:
    """Section-4 symbols when the mission is not comparative multi-horizon forecasting."""
    return SymbolDefinitionRegistry(
        eb_definition="Baselines: use benchmark-card comparators; define any custom score once and reuse.",
        alpha_definition="alpha = 0.05 only when the evaluation protocol specifies frequentist hypothesis tests.",
        psh_definition="PSH and horizon-wise Diebold–Mariano machinery apply only to comparative forecast-horizon studies.",
        lmem_definition="Autocorrelation / memory-length diagnostics apply only when temporal geophysics is central.",
    )


def create_symbol_registry_for_topic(topic: str, extra: str = "") -> SymbolDefinitionRegistry:
    from orion_strict_mode import task_invokes_canonical_forecast_math

    blob = f"{topic}\n{extra}"
    if task_invokes_canonical_forecast_math(blob):
        return create_symbol_registry()
    return create_task_native_symbol_registry()


def build_immutable_domain_controller(topic: str) -> ImmutableDomainController:
    lowered = (topic or "").lower()

    if any(key in lowered for key in ["air quality", "air pollution", "atmospheric", "pm2.5", "pm10", "aqi", "no2", "o3"]):
        return ImmutableDomainController(
            primary_domain="Environmental Data Science",
            sub_domain="Atmospheric Forecasting",
            problem_type="Multi-horizon pollutant forecasting",
            target_system="Urban atmospheric pollutant dynamics",
            blocked_terms=("swmm", "runoff routing", "drainage network"),
        )

    if any(key in lowered for key in ["flood", "hydrology", "drainage", "runoff"]):
        return ImmutableDomainController(
            primary_domain="Urban Hydrology",
            sub_domain="Flood Forecasting",
            problem_type="Multi-horizon flood state forecasting",
            target_system="Urban catchment drainage response",
            blocked_terms=("pm2.5", "aqi", "no2", "o3"),
        )

    return ImmutableDomainController(
        primary_domain="Topic-defined domain",
        sub_domain="Ontology-derived sub-domain",
        problem_type="Benchmark-native evaluation objective (task card / protocol-defined)",
        target_system="Mission-scoped target system (explicitly stated in topic)",
        blocked_terms=(),
    )


def _minutes_from_resolution_token(token: str):
    match = re.search(r"(\d+)\s*(min|minute|minutes|h|hr|hour|hours|d|day|days)", (token or "").lower())
    if not match:
        return None
    value = int(match.group(1))
    unit = match.group(2)
    if unit.startswith("min"):
        return value
    if unit in {"h", "hr", "hour", "hours"}:
        return value * 60
    if unit in {"d", "day", "days"}:
        return value * 1440
    return None


def _resolution_label(minutes: int) -> str:
    if minutes % 1440 == 0:
        return f"{minutes // 1440}-day"
    if minutes % 60 == 0:
        return f"{minutes // 60}-hour"
    return f"{minutes}-min"


def extract_canonical_experiment_config(text: str, topic: str = "") -> CanonicalExperimentConfig:
    content = text or ""
    lowered = content.lower()

    from orion_strict_mode import task_invokes_canonical_forecast_math

    blob = f"{topic}\n{content}"
    forecasting_mission = task_invokes_canonical_forecast_math(blob)

    resolution_tokens = re.findall(r"\b\d+\s*(?:min|minute|minutes|h|hr|hour|hours|d|day|days)\b", content, flags=re.IGNORECASE)
    resolution_minutes = [_minutes_from_resolution_token(token) for token in resolution_tokens]
    resolution_minutes = [value for value in resolution_minutes if value is not None]
    if resolution_minutes:
        counts: Dict[int, int] = {}
        for value in resolution_minutes:
            counts[value] = counts.get(value, 0) + 1
        temporal_resolution = _resolution_label(sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[0][0])
    else:
        temporal_resolution = "Not specified"

    if re.search(r"70\s*%\s*train.*15\s*%\s*validation.*15\s*%\s*test", lowered):
        split_strategy = "Chronological 70% train / 15% validation / 15% test"
    elif "rolling-origin" in lowered:
        split_strategy = "Rolling-origin validation with final chronological holdout"
    elif re.search(r"chronological.*train.*validation.*test", lowered):
        split_strategy = "Chronological train/validation/test split"
    else:
        split_strategy = "Chronological split strategy (details not fully specified)"

    dataset_candidates: List[str] = []
    if "beijing" in lowered and "uci" in lowered:
        dataset_candidates.append("Beijing Multi-Site Air-Quality Data (UCI)")
    if "openaq" in lowered:
        dataset_candidates.append("OpenAQ historical observations")
    if "era5" in lowered or "ecmwf" in lowered:
        dataset_candidates.append("ERA5 reanalysis (ECMWF/CDS)")

    if not dataset_candidates:
        if re.search(r"dataset|data source|source institution", lowered):
            dataset_candidates.append("Domain-native dataset sources (explicit names required)")
        else:
            dataset_candidates.append("Not specified")

    metrics: List[str] = []
    if forecasting_mission:
        for metric in ["MAE", "RMSE", "MAPE", "R2"]:
            if metric.lower() in lowered:
                metrics.append(metric)
        if not metrics:
            metrics = ["MAE", "RMSE"]
    else:
        for metric in ("F1", "MCC", "ROC-AUC", "AUROC", "AUPRC", "Precision", "Recall", "accuracy", "ECE", "latency"):
            if metric.lower() in lowered:
                metrics.append(metric)
        if not metrics:
            tl = (topic or "").lower()
            if any(k in tl for k in ("intrusion", "cyber", "ids", "malware", "threat", "siem", "firewall")):
                metrics = ["F1-score", "ROC-AUC"]
            else:
                metrics = ["Macro-F1", "ROC-AUC"]

    return CanonicalExperimentConfig(
        dataset_sources=tuple(dataset_candidates[:3]),
        temporal_resolution=temporal_resolution,
        split_strategy=split_strategy,
        alpha=0.05,
        primary_metrics=tuple(metrics[:2]),
    )


def render_symbol_registry_section(registry: SymbolDefinitionRegistry) -> str:
    return "\n".join([
        registry.eb_definition,
        registry.alpha_definition,
        registry.psh_definition,
        registry.lmem_definition,
    ])


def render_experiment_config_section(config: CanonicalExperimentConfig) -> str:
    datasets = "\n".join([f"- {dataset}" for dataset in config.dataset_sources])
    metrics = ", ".join(config.primary_metrics)
    return (
        "## 8. Reproducibility Statement\n\n"
        "- Canonical experiment configuration (immutable for this manuscript):\n"
        f"{datasets}\n"
        f"- Temporal resolution: {config.temporal_resolution}.\n"
        f"- Split strategy: {config.split_strategy}.\n"
        f"- Significance level: alpha = {config.alpha:.2f}.\n"
        f"- Primary metrics: {metrics}.\n"
        "- Configuration stability rule: downstream sections reference this config and must not redefine it."
    )


def _replace_section(text: str, section_number: int, title: str, replacement_body: str) -> str:
    pattern = rf"##\s+{section_number}\.\s+{re.escape(title)}[\s\S]*?(?=\n---\n\n##\s+{section_number + 1}\.|\Z)"
    replacement = f"## {section_number}. {title}\n\n{replacement_body}\n\n"
    if re.search(pattern, text):
        return re.sub(pattern, replacement, text, count=1)
    return text


def enforce_canonical_registry_and_config(
    report_text: str,
    domain_controller: ImmutableDomainController,
    config: CanonicalExperimentConfig,
    registry: SymbolDefinitionRegistry,
) -> str:
    text = report_text or ""

    section4 = render_symbol_registry_section(registry)
    text = _replace_section(text, 4, "Mathematical Formulation", section4)

    section8 = render_experiment_config_section(config)
    section8_body = re.sub(r"^##\s+8\.\s+Reproducibility Statement\s*", "", section8).strip()
    text = _replace_section(text, 8, "Reproducibility Statement", section8_body)

    domain_line = (
        f"- Immutable domain controller: {domain_controller.primary_domain} | "
        f"{domain_controller.sub_domain} | {domain_controller.problem_type} | {domain_controller.target_system}."
    )
    section1_match = re.search(
        r"##\s+1\.\s+Research Goal & Domain Definition[\s\S]*?(?=\n---\n\n##\s+2\.|\Z)",
        text,
    )
    if section1_match:
        section1 = section1_match.group(0)
        if domain_line not in section1:
            updated_section1 = re.sub(
                r"(##\s+1\.\s+Research Goal\s*&\s*Domain Definition\s*\n)",
                r"\1" + domain_line + "\n",
                section1,
                count=1,
            )
            text = text.replace(section1, updated_section1, 1)

    text = re.sub(r"\balpha\s*=\s*0\.(?!05)\d+\b", "alpha (see Section 4)", text)
    text = re.sub(r"PSH\s*=\s*[^\n]+", "PSH (see canonical definition in Section 4)", text)
    text = re.sub(r"E_b\(h\)\s*=\s*[^\n]+", "Eb(h) (see canonical definition in Section 4)", text)

    return text


def run_final_consistency_audit(
    report_text: str,
    domain_controller: ImmutableDomainController,
    config: CanonicalExperimentConfig,
    registry: SymbolDefinitionRegistry,
) -> Dict[str, object]:
    text = report_text or ""
    lowered = text.lower()

    issues: List[str] = []

    domain_purity = True
    for term in domain_controller.blocked_terms:
        if term in lowered:
            domain_purity = False
            issues.append(f"domain_drift:{term}")

    alpha_conflict = bool(re.search(r"\balpha\s*=\s*(?!0\.05)\d*\.?\d+", lowered))
    resolution_mentions = re.findall(r"\b\d+\s*(?:min|minute|minutes|h|hr|hour|hours|d|day|days)\b", text, flags=re.IGNORECASE)
    resolution_set = {token.lower().strip() for token in resolution_mentions}
    config_stability = (not alpha_conflict) and (len(resolution_set) <= 3)
    if alpha_conflict:
        issues.append("config_conflict:alpha")

    notation_uniformity = True
    if len(re.findall(r"PSH\s*=", text)) > 1:
        notation_uniformity = False
        issues.append("notation_conflict:psh")
    if len(re.findall(r"E_b\(h\)|Eb\(h\)\s*=", text)) > 3:
        notation_uniformity = False
        issues.append("notation_conflict:eb")

    template_artifacts = not bool(re.search(r"Compliance Addendum|Final Compliance Closure|<name|<reason|Paste ", text, flags=re.IGNORECASE))
    if not template_artifacts:
        issues.append("template_artifacts")

    all_passed = domain_purity and config_stability and notation_uniformity and template_artifacts

    return {
        "domain_purity": domain_purity,
        "config_stability": config_stability,
        "notation_uniformity": notation_uniformity,
        "template_artifacts": template_artifacts,
        "all_passed": all_passed,
        "issues": issues,
    }


def apply_final_consistency_repairs(
    report_text: str,
    domain_controller: ImmutableDomainController,
    config: CanonicalExperimentConfig,
    registry: SymbolDefinitionRegistry,
) -> str:
    text = report_text or ""

    lines = []
    for line in text.splitlines():
        lowered = line.lower()
        if any(term in lowered for term in domain_controller.blocked_terms):
            continue
        if re.search(r"Compliance Addendum|Final Compliance Closure", line, flags=re.IGNORECASE):
            continue
        lines.append(line)
    text = "\n".join(lines)

    text = enforce_canonical_registry_and_config(text, domain_controller, config, registry)

    seen = set()
    cleaned = []
    for line in text.splitlines():
        normalized = re.sub(r"\s+", " ", line.strip().lower())
        if normalized and len(normalized) > 20 and normalized in seen:
            continue
        if normalized and len(normalized) > 20:
            seen.add(normalized)
        cleaned.append(line)

    return "\n".join(cleaned).strip()
