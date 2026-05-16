# Geophysical / operational meteorology — these missions may use canonical forecast math blocks.
_GEO_PHYSICAL_FORECAST_CORE = (
    "streamflow",
    "runoff",
    "flood",
    "hydrology",
    "watershed",
    "rainfall",
    "meteorological forecast",
    "weather prediction",
    "nowcast",
    " h-step",
    "h-step",
    "era5",
    "openaq",
    "ecmwf",
    "reanalysis",
    "gauge ",
    "catchment",
    "basin ",
    "air quality",
    "air pollution",
    "pm2.5",
    "aqi",
    "atmospheric",
    "no2",
    "o3",
)

# Forecast-statistics vocabulary — valid only together with geophysical core OR econometric forecasting context.
_FORECAST_STATS_TERMS = ("diebold", "predictive superiority", "psh", "p_dm", "predictive skill")

_ECONOMETRIC_FORECAST_CONTEXT = (
    "econometric",
    "macroeconom",
    "volatility forecast",
    "garch",
    "vecm",
    "cointegration",
    "vector autoregression",
    "stock return",
    "portfolio",
    "var model",
    "gdp forecast",
)

# Cyber / IDS / security classification must NOT inherit geophysical forecasting via "time series + temporal".
_SECURITY_BLOCKS_SOFT_FORECAST = (
    "intrusion detection",
    "intrusion-detection",
    "network intrusion",
    " ids",
    " idps",
    "cybersecurity",
    "cyber security",
    "malware",
    "threat detection",
    "endpoint security",
    "siem",
    "intrusion prevention",
    "firewall",
    "packet classification",
    "network traffic classification",
    "botnet",
    "zero-day",
    " cve",
    "cve-",
    "adversarial robustness",
    "ids evaluation",
    "ids dataset",
)

# Weaker tokens: only count when paired with temporal / geophysical anchors (avoids NLP "forecast" bleed).
_SOFT_FORECAST_TOKENS = (
    "forecast",
    "forecasting",
    "time series",
    "timeseries",
)

_TEMPORAL_GEO_ANCHORS = (
    "temporal",
    "seasonal",
    "sensor",
    "station",
    "hydrology",
    "rainfall",
    "runoff",
    "streamflow",
    "flood",
    "watershed",
    "catchment",
    "basin",
    "pm2.5",
    "air quality",
    "air pollution",
    "atmospheric",
    "aqi",
    "no2",
    "o3",
    "meteorological",
    "weather",
    "reanalysis",
    "era5",
    "openaq",
    "nowcast",
    "horizon",
    "lead time",
)


def _security_ids_mission(blob: str) -> bool:
    b = (blob or "").lower()
    if any(k in b for k in _SECURITY_BLOCKS_SOFT_FORECAST):
        return True
    if ("classification" in b or "detection" in b) and any(
        k in b for k in ("cyber", "intrusion", "malware", "threat", "network security", "payload", "ids")
    ):
        return True
    return False


def _econometric_forecast_mission(blob: str) -> bool:
    return any(k in (blob or "").lower() for k in _ECONOMETRIC_FORECAST_CONTEXT)


def _nlp_text_mission_without_geophysics(blob: str) -> bool:
    """Heuristic: language / retrieval missions that mention 'forecast' colloquially should not pull PSH/DM scaffolding."""
    b = (blob or "").lower()
    nlp = any(
        x in b
        for x in (
            "natural language",
            " nlp",
            "llm",
            "language model",
            "summarization",
            "summarisation",
            "question answering",
            "machine translation",
            "retrieval augmented",
            " commonsense",
            "glue",
            "squad",
        )
    )
    geo = any(x in b for x in _GEO_PHYSICAL_FORECAST_CORE + ("diebold", "predictive superiority", "psh"))
    return nlp and not geo


def task_invokes_canonical_forecast_math(blob: str) -> bool:
    """
    True when the mission plausibly targets comparative geophysical / meteorological / econometric forecasting.
    Cyber IDS and security streaming classification are explicitly excluded unless geophysical forecast core is present.
    """
    b = (blob or "").lower()
    if _nlp_text_mission_without_geophysics(b):
        return False
    geo_core = any(k in b for k in _GEO_PHYSICAL_FORECAST_CORE)
    econ = _econometric_forecast_mission(b)
    stats_only = any(k in b for k in _FORECAST_STATS_TERMS)

    # Block soft "time series + temporal" inheritance for security missions without geophysical anchors.
    if _security_ids_mission(b) and not geo_core and not econ:
        return False

    if geo_core:
        return True

    if econ and (
        stats_only
        or "forecast" in b
        or "forecasting" in b
        or "horizon" in b
        or "volatility" in b
        or "time series" in b
        or "timeseries" in b
    ):
        return True

    # Diebold / PSH / p_DM are not sufficient alone (prevents hallucinated forecast templates on IDS/cyber text).
    if stats_only:
        return False

    if any(k in b for k in _SOFT_FORECAST_TOKENS):
        return any(a in b for a in _TEMPORAL_GEO_ANCHORS)
    return False


def mission_native_security_streaming_classification(topic: str) -> bool:
    """IDS / cybersecurity classification — forecast canonical math and atmospheric templates are forbidden."""
    return _security_ids_mission(topic or "")


def mission_anchor_block(topic: str = "") -> str:
    return f"""
ORION — MISSION ANCHOR (IMMUTABLE)
- The mission topic below defines domain ontology, benchmark family, and evaluation scope.
- Do not rewrite the domain, substitute unrelated frameworks, or inject universal optimization or RL templates
  unless the gap, benchmarks, and literature explicitly require them.
- Methodologies, metrics, and equations must stay native to this mission and cited evidence.

MISSION TOPIC:
{topic or "[unspecified — constrain outputs to explicitly stated user text]"}
""".strip()


def _phase2_symbol_block(topic: str) -> str:
    if task_invokes_canonical_forecast_math(topic):
        return """
PHASE 2 — CANONICAL FORECAST-EVAL SYMBOLS (USE ONLY WHEN APPLICABLE)
- Define each scientific symbol exactly once.
- Canonical deterministic baseline at horizon h:
  Eb(h) = min_{b in B} E^(b)(h)
- Canonical significance level: alpha = 0.05
- Canonical predictive superiority horizon (PSH), only for comparative forecast studies:
  PSH = max { H | forall h <= H: E_model(h) < Eb(h) AND p_DM(h) < alpha }
""".strip()
    return """
PHASE 2 — TASK-NATIVE FORMALISM (DEFAULT)
- Do not import PSH, multi-horizon Diebold–Mariano scaffolding, persistence-only superiority tests,
  or generic RL/PPO formalisms unless the mission, gap, and literature explicitly require sequential control
  or horizon-wise forecast comparison.
- Prefer notation, losses, and statistical tests that match the active benchmark family and methodology.
""".strip()


def strict_mode_block(topic: str = "") -> str:
    from orion_governance import ultimate_governance_prompt_block

    phase2 = _phase2_symbol_block(topic)
    governance = ultimate_governance_prompt_block(topic)
    return f"""
{mission_anchor_block(topic)}

{governance}

ORION — AUTONOMOUS RESEARCH AGENT (SYSTEM-WIDE STRICT MODE)

GLOBAL ENFORCEMENT:
- Think, validate, correct, and compile before output.
- Maintain scientific coherence, mathematical correctness, statistical defensibility,
  reproducibility completeness, and editorial integrity.
- If inconsistencies exist, repair them before final output.
- Reinforcement learning is not a default: propose RL only when sequential decision optimization is central
  and supported by cited work and benchmarks.

PHASE 1 — DOMAIN LOCK
- Freeze primary domain, sub-domain, problem type, and target system from the mission topic.
- Keep domain immutable for the full response.
- Reject cross-domain datasets, terminology, baselines, and mixed scientific metaphors.

{phase2}

PHASE 3 — MATHEMATICAL VALIDATION
- Remove recursive/malformed equations and notation drift.
- Reuse symbols consistently; do not silently swap benchmark families or metrics.

PHASE 4 — REPRODUCIBILITY ENFORCEMENT
- Require explicit dataset or corpus sources, study period or versioning, data handling policy,
  evaluation split strategy, and statistical testing appropriate to the task class.

PHASE 5 — STRUCTURAL COMPILATION
- Use journal structure with these sections:
  1) Research Goal & Domain Definition
  2) Gap Analysis
  3) Theoretical Framework
  4) Mathematical Formulation
  5) Experimental Design
  6) Statistical Validation
  7) Risk & Limitations
  8) Reproducibility Statement
  9) Conclusion

PHASE 6 — SCIENTIFIC CONSISTENCY FIREWALL
- Verify hypotheses-methodology alignment, metric-task alignment, baseline suitability,
  scope-claim alignment, and conservative novelty framing.
- Mission integrity and ontology alignment override mathematical elegance, orchestration breadth,
  and ornamental formalism; reject cross-domain template inheritance.
""".strip()


def canonical_math_block(*, forecasting: bool = True) -> str:
    if forecasting:
        return """Eb(h) = min_{b in B} E^(b)(h)
alpha = 0.05
PSH = max { H | forall h <= H: E_model(h) < Eb(h) AND p_DM(h) < alpha }"""
    return """Use formal notation only when required by the stated methodology and benchmarks.
- Prefer task-native objectives (for example cross-entropy, margin losses, ranking metrics, or retrieval overlap)
  over imported geophysical forecasting constructs.
- Do not import econometric forecasting machinery (for example GARCH/VECM) unless the mission is finance/econometrics.
- Do not state PSH, horizon-wise Diebold–Mariano superiority, or RL transition models unless the mission
  explicitly targets those evaluation protocols and they appear in cited literature."""
