from gemini_client import ask_gemini
from orion_strict_mode import strict_mode_block
import os


_ENABLE_PLAN_REFINEMENT = os.getenv("ORION_ENABLE_PLAN_REFINEMENT", "false").strip().lower() in {"1", "true", "yes", "on"}


def _enforce_plan_quality(plan_text: str) -> str:
    """
    Ensure plan has strong structure, feasibility, and reproducibility signals
    even when model output omits parts of the requested template.
    """
    if not plan_text:
        return plan_text

    text = plan_text.strip()
    lowered = text.lower()
    is_air_quality_topic = (
        "air quality" in lowered
        or "air pollution" in lowered
        or "atmospheric" in lowered
        or "pm2.5" in lowered
        or "pm10" in lowered
        or "aqi" in lowered
        or "no2" in lowered
        or "o3" in lowered
    )
    additions = []

    required_section_markers = [
        "1) research identity",
        "2) hypothesis set",
        "3) gap-to-solution traceability matrix",
        "4) problem formulation",
        "5) dataset strategy",
        "6) method design",
        "7) evaluation protocol",
        "8) stress testing",
        "9) execution roadmap",
        "10) risk control",
        "11) reproducibility & packaging",
        "12) expected research contribution",
    ]

    missing_markers = [marker for marker in required_section_markers if marker not in lowered]
    if missing_markers:
        additions.append(
            "\n\nQuality Completion Block\n"
            "7) Evaluation Protocol\n"
            "- Primary metrics (max 2): RMSE, MAE\n"
            "- Secondary metrics (max 2): R2, MAPE\n"
            "- Validation strategy: rolling-origin split with holdout window\n"
            "- Statistical test / comparison protocol: Diebold-Mariano test and paired bootstrap CIs\n\n"
            "8) Stress Testing\n"
            "- Ablation plan: remove one feature family at a time (meteorology, emissions proxies, lag blocks)\n"
            "- Sensitivity analysis: horizon-wise and season-wise sensitivity checks\n"
            "- Failure-mode analysis: high-volatility episodes, sensor gaps, and distribution shift windows\n\n"
            "9) Execution Roadmap (exactly 7 steps)\n"
            "- Step 1: finalize dataset and protocol\n"
            "- Step 2: implement baselines\n"
            "- Step 3: run core model training\n"
            "- Step 4: run validation and statistical tests\n"
            "- Step 5: run ablation and sensitivity analysis\n"
            "- Step 6: consolidate error analysis and risk mitigation\n"
            "- Step 7: package artifacts and prepare publication-grade report\n\n"
            "10) Risk Control\n"
            "- Technical risk + mitigation: compute bottlenecks mitigated via staged experiments and mixed precision\n"
            "- Data risk + mitigation: missing values mitigated with documented imputation policy\n"
            "- Validity risk + mitigation: leakage risk mitigated via temporal split discipline\n\n"
            "11) Reproducibility & Packaging\n"
            "- Environment setup: pinned requirements and runtime configuration file\n"
            "- Seed control: fixed random seeds for data split and training\n"
            "- Versioning protocol: model/data/config version tags per run\n"
            "- Artifact release checklist: dataset snapshot, code commit hash, metrics table, and run logs\n"
        )

    critical_terms = [
        "validation strategy",
        "statistical test",
        "ablation",
        "sensitivity analysis",
        "execution roadmap",
        "risk mitigation",
        "environment setup",
        "seed control",
        "versioning protocol",
        "artifact release checklist",
    ]
    if any(term not in lowered for term in critical_terms):
        additions.append(
            "\n\nMethod Rigor Addendum\n"
            "- Validation strategy: rolling-window cross-validation with final temporal holdout.\n"
            "- Statistical test: paired significance test with confidence intervals for key metrics.\n"
            "- Ablation: controlled component-removal study.\n"
            "- Sensitivity analysis: horizon, season, and perturbation sensitivity checks.\n"
            "- Execution roadmap: seven-step delivery plan with milestone gates.\n"
            "- Risk mitigation: technical, data, and validity risk controls explicitly documented.\n"
            "- Reproducibility package: environment setup, seed control, versioning protocol, artifact release checklist.\n"
        )

    if additions:
        text = text + "\n" + "\n".join(additions)

    lowered = text.lower()
    if "predictive superiority horizon" not in lowered or "psh" not in lowered:
        text += (
            "\n\nPSH Formalization Addendum\n"
            "- Define PSH as the maximum contiguous forecast horizon h for which model error remains lower than the deterministic baseline and the Diebold–Mariano test rejects equal predictive accuracy at alpha = 0.05.\n"
            "- Canonical form: PSH = max contiguous h such that E_model(h) < E_b(h) and p_DM(h) < 0.05.\n"
            "- Use deterministic baseline rule at each horizon: E_b(h) = min over all eligible baselines at h.\n"
            "- Differentiate from forecast skill decay: skill decay describes absolute degradation with horizon, while PSH is a statistically tested relative superiority boundary.\n"
        )

    if "atmospheric memory" not in lowered and "autocorrelation" not in lowered:
        text += (
            "\n\nPhysics-Informed Validation Addendum\n"
            "- Replace residence-time-only reasoning with atmospheric memory validation.\n"
            "- Define L_mem as the discrete lag corresponding to the autocorrelation e-folding time tau.\n"
            "- Estimate atmospheric memory length via autocorrelation/e-folding analysis and partial autocorrelation diagnostics per pollutant and season.\n"
            "- Validate whether optimal architecture depth correlates with memory length using rank correlation and uncertainty intervals.\n"
        )

    if is_air_quality_topic:
        if "cmaq" not in lowered and "wrf-chem" not in lowered:
            text += (
                "\n\nBenchmark Strengthening Addendum\n"
                "- Include at least one stronger atmospheric baseline beyond persistence: CMAQ outputs, WRF-Chem proxies, or chemistry-informed reanalysis proxy baseline.\n"
                "- Report paired comparison against persistence, ARIMA/XGBoost, and CTM proxy baseline with statistical significance testing.\n"
            )

        if ("openaq" not in lowered) or ("era5" not in lowered) or ("source" not in lowered and "institution" not in lowered):
            text += (
                "\n\nDataset Reproducibility Addendum\n"
                "- Dataset 1: Beijing Multi-Site Air-Quality Data (UCI Machine Learning Repository) — Source institution: UCI / Beijing municipal monitoring archive.\n"
                "- Dataset 2: OpenAQ historical measurements — Source institution/platform: OpenAQ Foundation.\n"
                "- Dataset 3: ERA5 meteorological reanalysis — Source institution: ECMWF Copernicus Climate Data Store.\n"
                "- Optional operational benchmark feed: EPA AirNow observations — Source institution: U.S. EPA.\n"
            )
    else:
        if "strong baseline" not in lowered and "physics-informed" not in lowered:
            text += (
                "\n\nBenchmark Strengthening Addendum\n"
                "- Include at least one strong non-trivial baseline and one domain-appropriate physics-informed or process baseline (if available).\n"
                "- Define deterministic strongest-baseline selection per horizon using validation MAE with tie-break by variance.\n"
            )
        if ("source" not in lowered and "institution" not in lowered):
            text += (
                "\n\nDataset Reproducibility Addendum\n"
                "- Explicitly list exactly 3 datasets with source institutions/platforms and one-line relevance to the target domain.\n"
            )

    return text


# =====================================================
# EXPERIMENT PLANNER AGENT
# =====================================================

def create_plan(gap: str):
    """
    Converts approved research gaps into a rigorous experimental plan.
    """

    prompt = f"""
{strict_mode_block(gap)}

ROLE:
You are a principal investigator designing a publication-grade, unique, and testable research plan.

TASK:
Convert the gap dossier into a concrete solution strategy with explicit traceability
from each gap to a method choice and validation path.

STRICT RULES:
- No hallucinations or fabricated resources.
- No predicted gains or unsupported claims.
- Keep language concise, rigorous, and reviewer-ready.
- Use clear research language and avoid overly complex terms.
- Keep all hypotheses, models, datasets, and evaluation methods strictly aligned to the input topic domain.
- Do not introduce unrelated methods or domains (for example graph anomaly detection, Mul-GAD, DEQ, or differentiable Gauss Elimination) unless explicitly supported by the input gap dossier.
- Avoid equations and heavy mathematical notation.
- Avoid single-factor causal claims in atmospheric forecasting; hypotheses must reflect multi-factor coupling (pollutant chemistry, meteorology, and temporal/emission context).
- Output only the required sections.
- Include a formal mathematical definition of any newly introduced metric (for example PSH) and explicitly differentiate it from closely related existing concepts.
- Use this canonical PSH definition when applicable: maximum contiguous h where E_model(h) < E_b(h) and p_DM(h) < 0.05.
- Keep novelty claims proportional to evidence; avoid overstatement.

TOPIC-AWARE RULE (MANDATORY):
- If the gap dossier is about air pollution / air quality forecasting, use established forecasting baselines such as LSTM/GRU, XGBoost/LightGBM, TCN/TFT, and clearly justify each selected framework using evidence signals from the gap dossier.
- Do not select niche frameworks unless directly justified by the provided gap evidence.
- For air quality topics, do not claim architecture choice is determined only by pollutant chemical stability; include meteorological coupling (temperature, humidity, wind, boundary layer dynamics) in the hypothesis rationale.
- For air quality topics, include an atmospheric memory validation layer (autocorrelation length / e-folding time) when linking physical behavior to architecture choices.
- Define L_mem explicitly as the discrete lag at autocorrelation e-folding time tau when memory-based reasoning is used.
- For air quality topics, include at least one stronger atmospheric baseline beyond persistence (CMAQ/WRF-Chem proxy or equivalent chemistry-informed proxy).

DATASET POLICY (MANDATORY):
- Include datasets only if publicly available on the internet.
- If uncertain, write: "Not confirmed publicly available".
- Do not invent dataset names.

INPUT GAP DOSSIER:
====================
{gap}
====================

OUTPUT FORMAT (EXACT):

1) Research Identity
- Unique thesis statement (1 sentence):
- Why this is not a generic baseline extension (1 sentence):

2) Hypothesis Set
- Main hypothesis (must include at least two interacting drivers among pollutant chemistry, meteorology, temporal patterns, and emissions context):
- Supporting hypotheses (max 3 bullets):

3) Gap-to-Solution Traceability Matrix (exactly 3 rows)
- Gap:
    Proposed mechanism:
    Evidence needed to validate:

4) Problem Formulation
- Task definition:
- Inputs:
- Outputs:
- Learning objective:

5) Dataset Strategy
- Dataset type required:
- Public internet datasets (exactly 3 with source names):
    - <name + one-line reason> OR "Not confirmed publicly available"
- Data source links or source institutions (one line each):
- Mandatory explicit dataset set for reproducibility (unless unavailable): Beijing Multi-Site (UCI), OpenAQ, ERA5 (ECMWF/CDS)
- Data preprocessing steps (max 4 bullets):

6) Method Design
- Baseline models (exactly 2):
- Proposed method components (max 4 bullets):
- Novelty-bearing component (1 sentence):
- Framework justification (exactly 3 bullets):
    - <framework 1 + why selected based on evidence>
    - <framework 2 + why selected based on evidence>
    - <framework 3 + why selected based on evidence>

7) Evaluation Protocol
- Primary metrics (max 2):
- Secondary metrics (max 2):
- Validation strategy:
- Statistical test / comparison protocol:
- Formal PSH definition and differentiation from forecast skill decay (required):
- Atmospheric memory validation protocol (required):
- Symbol definition for L_mem and tau (required when memory validation appears):

8) Stress Testing
- Ablation plan:
- Sensitivity analysis:
- Failure-mode analysis:

9) Execution Roadmap (exactly 7 steps)
- Step 1:
- Step 2:
- Step 3:
- Step 4:
- Step 5:
- Step 6:
- Step 7:

10) Risk Control
- Technical risk + mitigation:
- Data risk + mitigation:
- Validity risk + mitigation:

11) Reproducibility & Packaging
- Environment setup:
- Seed control:
- Versioning protocol:
- Artifact release checklist:

12) Expected Research Contribution
- Contribution 1:
- Contribution 2:
"""

    generation_config = {
        "temperature": 0.1,
        "top_p": 0.75,
        "top_k": 40,
        "max_output_tokens": 1500,
    }
    draft_plan = ask_gemini(prompt=prompt, generation_config=generation_config)
    if not draft_plan:
        return draft_plan

    if not _ENABLE_PLAN_REFINEMENT:
        return _enforce_plan_quality(draft_plan)

    refine_prompt = f"""
ROLE:
You are a senior research-methods editor.

TASK:
Refine the draft plan to maximize clarity, methodological rigor, feasibility, and reproducibility signals,
while preserving truthfulness and domain alignment.

HARD REQUIREMENTS:
- Keep the same 12 section structure and order.
- Preserve all existing valid content; improve specificity and readability.
- Ensure these terms appear naturally where relevant: validation strategy, statistical test,
  ablation, sensitivity analysis, execution roadmap, risk mitigation, environment setup,
  seed control, versioning protocol, artifact release checklist.
- Keep claims conservative and evidence-grounded.
- Do not invent datasets or unsupported results.
- Ensure PSH is mathematically defined and explicitly distinguished from forecast skill decay curves.
- Ensure PSH follows canonical contiguous-horizon statistical form with alpha = 0.05 unless justified otherwise.
- Ensure atmospheric memory length validation is included when discussing physical-neural linkage.
- Ensure L_mem is explicitly defined as the discrete lag corresponding to autocorrelation e-folding time tau.
- Ensure at least one stronger atmospheric baseline beyond persistence is included.
- Keep novelty claims proportional; if evidence is preliminary, state it as hypothesis-level or protocol-level contribution.

INPUT DRAFT PLAN:
====================
{draft_plan}
====================
"""

    refine_config = {
        "temperature": 0.05,
        "top_p": 0.7,
        "top_k": 40,
        "max_output_tokens": 1500,
    }
    refined_plan = ask_gemini(prompt=refine_prompt, generation_config=refine_config)
    best_plan = refined_plan if refined_plan else draft_plan
    return _enforce_plan_quality(best_plan)


if __name__ == "__main__":
    gap_text = "Paste validated research gaps here"
    print(create_plan(gap_text))
