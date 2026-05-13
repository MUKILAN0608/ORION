_FORECASTING_MATH_HINTS = (
    "forecast",
    "forecasting",
    "time series",
    "timeseries",
    "nowcast",
    "lead time",
    "multi-horizon",
    " h-step",
    "h-step",
    "rainfall",
    "runoff",
    "streamflow",
    "flood",
    "hydrology",
    "watershed",
    "air quality",
    "air pollution",
    "pm2.5",
    "aqi",
    "diebold",
    "predictive superiority",
    "psh",
    "meteorological forecast",
    "weather prediction",
)


def task_invokes_canonical_forecast_math(blob: str) -> bool:
    """True when mission text plausibly targets multi-horizon / geophysical forecasting evaluation."""
    b = (blob or "").lower()
    return any(k in b for k in _FORECASTING_MATH_HINTS)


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
    phase2 = _phase2_symbol_block(topic)
    return f"""
{mission_anchor_block(topic)}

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
""".strip()


def canonical_math_block(*, forecasting: bool = True) -> str:
    if forecasting:
        return """Eb(h) = min_{b in B} E^(b)(h)
alpha = 0.05
PSH = max { H | forall h <= H: E_model(h) < Eb(h) AND p_DM(h) < alpha }"""
    return """Use formal notation only when required by the stated methodology and benchmarks.
- Prefer task-native objectives (for example cross-entropy, margin losses, ranking metrics, or retrieval overlap)
  over imported geophysical forecasting constructs.
- Do not state PSH, horizon-wise Diebold–Mariano superiority, or RL transition models unless the mission
  explicitly targets those evaluation protocols and they appear in cited literature."""
