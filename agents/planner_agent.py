from gemini_client import ask_gemini
from orion_evidence_ledger import build_methodology_plan_from_evidence
from orion_strict_mode import strict_mode_block, task_invokes_canonical_forecast_math
import os
import re


_ENABLE_PLAN_REFINEMENT = os.getenv("ORION_ENABLE_PLAN_REFINEMENT", "false").strip().lower() in {"1", "true", "yes", "on"}


def _task_forecasting_signals(blob: str) -> bool:
    """Single source of truth with orion_strict_mode (avoids NLP 'forecast' false positives)."""
    return task_invokes_canonical_forecast_math(blob or "")


def _task_atmospheric_air(blob: str) -> bool:
    b = (blob or "").lower()
    return (
        "air quality" in b
        or "air pollution" in b
        or "atmospheric" in b
        or "pm2.5" in b
        or "pm10" in b
        or "aqi" in b
        or "no2" in b
        or "o3" in b
    )


def _topic_focus_terms(blob: str, limit: int = 4) -> list[str]:
    terms: list[str] = []
    seen = set()
    for tok in re.findall(r"[a-z]{4,}", (blob or "").lower()):
        if tok in {"with", "using", "based", "study", "research", "model", "system", "framework", "driven"}:
            continue
        if tok in seen:
            continue
        seen.add(tok)
        terms.append(tok)
        if len(terms) >= limit:
            break
    return terms


def _method_depth_block(topic_or_gap: str) -> str:
    focus = " ".join(t.title() for t in _topic_focus_terms(topic_or_gap, 4)) or "Mission Focus"
    return (
        "METHOD DEPTH REQUIREMENTS (MANDATORY):\n"
        f"- Tie every method component back to the mission focus: {focus}.\n"
        "- Specify the end-to-end pipeline stages, not just model names.\n"
        "- Include data representation, modality handling, and feature/interface assumptions.\n"
        "- Include uncertainty, calibration, or confidence handling when decisions affect deployment.\n"
        "- Include benchmark baselines, error analysis, and failure cases linked to the gap dossier.\n"
        "- Include deployment interface details: inference path, operator/human review loop, and compute/runtime limits.\n"
        "- Do not stop at generic training/evaluation language; name the actual reasoning, scoring, and validation flow.\n"
    )


def _enforce_plan_quality(plan_text: str, topic_or_gap: str = "") -> str:
    """
    Ensure plan has strong structure, feasibility, and reproducibility signals
    even when model output omits parts of the requested template.
    """
    if not plan_text:
        return plan_text

    try:
        from config.orion_x_scientific_execution_core import (
            detect_generic_methodology_violations,
            execution_phase_contract_block,
            mission_native_methodology_binding_block,
            scientific_execution_core_enabled,
        )

        if scientific_execution_core_enabled():
            violations = detect_generic_methodology_violations(plan_text)
            if violations:
                return (
                    plan_text.strip()
                    + "\n\n[ORION X METHODOLOGY VALIDATOR]\n"
                    + "Generic ML lifecycle scaffold detected — replace with mission-native operational phases.\n"
                    + mission_native_methodology_binding_block(topic_or_gap, None)
                    + "\n\n"
                    + execution_phase_contract_block(topic_or_gap, None)
                    + "\n\n"
                    + _method_depth_block(topic_or_gap)
                )
            if "PHASE 0 — PREVIOUS-FAILURE MEMORY VALIDATION" not in plan_text.upper():
                return (
                    plan_text.strip()
                    + "\n\n"
                    + mission_native_methodology_binding_block(topic_or_gap, None)
                    + "\n\n"
                    + execution_phase_contract_block(topic_or_gap, None)
                    + "\n\n"
                    + _method_depth_block(topic_or_gap)
                )
            return plan_text.strip()
    except ImportError:
        pass

    text = plan_text.strip()
    signal_blob = f"{topic_or_gap}\n{text}"
    lowered = text.lower()
    is_air_quality_topic = _task_atmospheric_air(signal_blob)
    forecasting_task = _task_forecasting_signals(signal_blob)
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
        "9) ontology-native execution phases",
        "10) risk control",
        "11) reproducibility & packaging",
        "12) expected research contribution",
    ]

    missing_markers = [marker for marker in required_section_markers if marker not in lowered]
    if missing_markers:
        if forecasting_task:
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
                "9) Ontology-Native Execution Phases\n"
                "- Phase 0: previous-failure memory validation\n"
                "- Phase 1: mission ontology lock\n"
                "- Phase 2: scientific domain lock\n"
                "- Phase 3: problem statement extraction\n"
                "- Phase 4: scientific gap extraction\n"
                "- Phase 5: methodology family lock\n"
                "- Phase 6: benchmark family lock\n"
                "- Phase 7: deployment family lock\n"
                "- Phase 8: operational environment lock\n"
                "- Phase 9: universal template purge\n"
                "- Phase 10: forbidden contamination elimination\n"
                "- Phase 11: ontology-compatible retrieval whitelist\n"
                "- Phase 12: literature retrieval\n"
                "- Phase 13: literature intelligence extraction\n"
                "- Phase 14: problem-native methodology generation\n"
                "- Phase 15: benchmark generation\n"
                "- Phase 16: scientific writing\n"
                "- Phase 17: ontology-native cluster generation\n"
                "- Phase 18: validator audit\n\n"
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
        else:
            additions.append(
                "\n\nQuality Completion Block\n"
                "7) Evaluation Protocol\n"
                "- Primary metrics: choose max (2) from benchmark-native scores (for example accuracy, F1, BLEU/ROUGE, "
                "retrieval Recall@k, MRR, or task-specific ranking metrics).\n"
                "- Secondary metrics: choose max (2) complementary diagnostics (latency, calibration, OOD robustness).\n"
                "- Validation strategy: protocol-aligned split (chronological, stratified, or document-level) with leakage checks.\n"
                "- Statistical test: appropriate paired or bootstrap comparison for the metric family; "
                "do not default to Diebold–Mariano unless the task is forecast comparison across horizons.\n\n"
                "8) Stress Testing\n"
                "- Ablation plan: remove one evidence channel at a time (retrieval, encoder depth, supervision signal).\n"
                "- Sensitivity analysis: subgroup, domain-shift, and perturbation slices relevant to the ontology.\n"
                "- Failure-mode analysis: edge cases named in the gap dossier plus benchmark stress splits.\n\n"
                "9) Ontology-Native Execution Phases\n"
                "- Phase 0: previous-failure memory validation\n"
                "- Phase 1: mission ontology lock\n"
                "- Phase 2: scientific domain lock\n"
                "- Phase 3: problem statement extraction\n"
                "- Phase 4: scientific gap extraction\n"
                "- Phase 5: methodology family lock\n"
                "- Phase 6: benchmark family lock\n"
                "- Phase 7: deployment family lock\n"
                "- Phase 8: operational environment lock\n"
                "- Phase 9: universal template purge\n"
                "- Phase 10: forbidden contamination elimination\n"
                "- Phase 11: ontology-compatible retrieval whitelist\n"
                "- Phase 12: literature retrieval\n"
                "- Phase 13: literature intelligence extraction\n"
                "- Phase 14: problem-native methodology generation\n"
                "- Phase 15: benchmark generation\n"
                "- Phase 16: scientific writing\n"
                "- Phase 17: ontology-native cluster generation\n"
                "- Phase 18: validator audit\n\n"
                "10) Risk Control\n"
                "- Technical risk + mitigation: compute and stability controls\n"
                "- Data risk + mitigation: versioning, contamination, and annotation noise\n"
                "- Validity risk + mitigation: leakage and over-claiming relative to evidence\n\n"
                "11) Reproducibility & Packaging\n"
                "- Environment setup: pinned requirements and runtime configuration file\n"
                "- Seed control: fixed random seeds for splits and training\n"
                "- Versioning protocol: data/model/config tags per run\n"
                "- Artifact release checklist: dataset snapshot, code commit hash, metrics table, and run logs\n"
            )

    critical_terms = [
        "validation strategy",
        "statistical test",
        "ablation",
        "sensitivity analysis",
        "ontology-native execution phases",
        "risk mitigation",
        "environment setup",
        "seed control",
        "versioning protocol",
        "artifact release checklist",
        "uncertainty",
        "calibration",
        "failure-mode analysis",
        "data representation",
        "deployment interface",
    ]
    if any(term not in lowered for term in critical_terms):
        sens = (
            "horizon, season, and perturbation sensitivity checks."
            if forecasting_task
            else "subgroup, shift, and perturbation sensitivity checks aligned to the benchmark family."
        )
        additions.append(
            "\n\nMethod Rigor Addendum\n"
            "- Validation strategy: leakage-safe split appropriate to the task class.\n"
            "- Statistical test: paired or bootstrap testing matched to primary metrics (not generic forecast tests unless applicable).\n"
            "- Ablation: controlled component-removal study.\n"
            f"- Sensitivity analysis: {sens}\n"
            "- Data representation: explicitly define the modality, features, or state representation consumed by the model.\n"
            "- Deployment interface: explain how predictions are surfaced to the downstream operator, workflow, or system.\n"
            "- Uncertainty and calibration: specify how model confidence is estimated, calibrated, or stress-tested.\n"
            "- Ontology-native execution phases: preserve the immutable phase order from ontology lock through validator audit.\n"
            "- Risk mitigation: technical, data, and validity risk controls explicitly documented.\n"
            "- Reproducibility package: environment setup, seed control, versioning protocol, artifact release checklist.\n"
        )

    if additions:
        text = text + "\n" + "\n".join(additions)

    lowered = text.lower()
    if forecasting_task and ("predictive superiority horizon" not in lowered or "psh" not in lowered):
        text += (
            "\n\nPSH Formalization Addendum\n"
            "- Define PSH as the maximum contiguous forecast horizon h for which model error remains lower than the deterministic baseline and the Diebold–Mariano test rejects equal predictive accuracy at alpha = 0.05.\n"
            "- Canonical form: PSH = max contiguous h such that E_model(h) < E_b(h) and p_DM(h) < 0.05.\n"
            "- Use deterministic baseline rule at each horizon: E_b(h) = min over all eligible baselines at h.\n"
            "- Differentiate from forecast skill decay: skill decay describes absolute degradation with horizon, while PSH is a statistically tested relative superiority boundary.\n"
        )

    if is_air_quality_topic and forecasting_task and "atmospheric memory" not in lowered and "autocorrelation" not in lowered:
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
            )
            if forecasting_task:
                text += "- Define deterministic strongest-baseline selection per horizon using validation MAE with tie-break by variance.\n"
        if ("source" not in lowered and "institution" not in lowered):
            text += (
                "\n\nDataset Reproducibility Addendum\n"
                "- Explicitly list exactly 3 datasets with source institutions/platforms and one-line relevance to the target domain.\n"
            )

    return text


# =====================================================
# EXPERIMENT PLANNER AGENT
# =====================================================

def create_plan(
    gap: str,
    topic: str = "",
    *,
    evidence_ledger: dict | None = None,
    problem_statement_lock: dict | None = None,
    operational_environment_lock: dict | None = None,
    infrastructure_assumptions_lock: dict | None = None,
    benchmark_family_lock: dict | None = None,
    deployment_family_lock: dict | None = None,
):
    """
    Converts approved research gaps into a rigorous experimental plan.
    """
    if evidence_ledger:
        return build_methodology_plan_from_evidence(
            topic or gap,
            evidence_ledger,
            problem_statement_lock=problem_statement_lock,
            operational_environment_lock=operational_environment_lock,
            infrastructure_assumptions_lock=infrastructure_assumptions_lock,
            benchmark_family_lock=benchmark_family_lock,
            deployment_family_lock=deployment_family_lock,
        )
    mission_blob = (topic or "").strip() or gap
    signal_blob = f"{gap}\n{topic}"
    forecasting_task = _task_forecasting_signals(signal_blob)
    is_air = _task_atmospheric_air(signal_blob)

    if forecasting_task:
        metric_rules = (
            "- Include a formal mathematical definition of any newly introduced forecast metric (for example PSH) "
            "and differentiate it from closely related concepts.\n"
            "- Use the canonical PSH form only when the gap targets comparative multi-horizon forecasting: "
            "maximum contiguous h where E_model(h) < E_b(h) and p_DM(h) < 0.05.\n"
        )
    else:
        metric_rules = (
            "- Do not import PSH, horizon-wise Diebold–Mariano machinery, or RL/PPO formalisms unless the gap "
            "explicitly requires them and cites that evaluation protocol.\n"
            "- Define metrics and tests that match the task ontology (for example classification, ranking, "
            "retrieval, generation, or segmentation benchmarks).\n"
        )

    if is_air and forecasting_task:
        topic_aware = """TOPIC-AWARE RULE (MANDATORY):
- Use established air-quality forecasting baselines such as LSTM/GRU, XGBoost/LightGBM, TCN/TFT, justified with gap evidence.
- Do not select niche frameworks unless directly justified by the provided gap evidence.
- Include meteorological coupling (temperature, humidity, wind, boundary layer dynamics) in the hypothesis rationale.
- Include an atmospheric memory validation layer (autocorrelation length / e-folding time) when linking physical behavior to architecture choices.
- Define L_mem explicitly as the discrete lag at autocorrelation e-folding time tau when memory-based reasoning is used.
- Include at least one stronger atmospheric baseline beyond persistence (CMAQ/WRF-Chem proxy or equivalent chemistry-informed proxy).
"""
    elif forecasting_task:
        topic_aware = """TOPIC-AWARE RULE (MANDATORY):
- Select baselines and metrics standard in the geophysical forecasting literature referenced by the gap (for example hydrology vs air).
- Avoid importing unrelated-domain datasets or benchmarks.
"""
    else:
        topic_aware = """TOPIC-AWARE RULE (MANDATORY):
- Anchor baselines, splits, and metrics to the benchmark family implied by the gap (for example NLP, vision, tabular, or retrieval).
- Do not default to Beijing/OpenAQ/ERA5 triplets unless the gap explicitly targets those sources.
"""

    if is_air and forecasting_task:
        hyp_main = (
            "- Main hypothesis (must include at least two interacting drivers among pollutant chemistry, "
            "meteorology, temporal patterns, and emissions context):"
        )
    else:
        hyp_main = "- Main hypothesis (explicitly tied to gap evidence and benchmark scope):"

    if forecasting_task and is_air:
        eval_tail = (
            "- Formal PSH definition and differentiation from forecast skill decay (required for multi-horizon forecast claims):\n"
            "- Atmospheric memory validation protocol (required when physical-neural linkage is claimed):\n"
            "- Symbol definition for L_mem and tau (required when memory validation appears):\n"
        )
    elif forecasting_task:
        eval_tail = (
            "- Formal PSH definition and differentiation from forecast skill decay (required for multi-horizon forecast claims):\n"
            "- Omit atmospheric L_mem / chemistry addenda unless the gap explicitly couples pollutants and memory.\n"
        )
    else:
        eval_tail = (
            "- Omit PSH/DM horizon scaffolding unless the gap explicitly defines multi-horizon forecast comparison.\n"
            "- State primary/secondary metrics that are native to the declared task and benchmarks.\n"
        )

    if is_air and forecasting_task:
        dataset_repro = (
            "- Mandatory explicit dataset set for reproducibility (unless unavailable): "
            "Beijing Multi-Site (UCI), OpenAQ, ERA5 (ECMWF/CDS)\n"
        )
    else:
        dataset_repro = "- Three publicly documented datasets or corpora with institutions/sources, or \"Not confirmed publicly available\".\n"

    meth_structure = ""
    execution_contract = ""
    ox_binding = ""
    try:
        from config.orion_x_validator_first import orion_x_stage_binding_block

        ox_binding = orion_x_stage_binding_block(topic, compact=True)
    except ImportError:
        pass
    try:
        from config.orion_x_scientific_execution_core import mission_native_methodology_binding_block
        from config.orion_x_scientific_execution_core import execution_phase_contract_block

        native_meth = mission_native_methodology_binding_block(topic)
        if native_meth:
            meth_structure = native_meth
        execution_contract = execution_phase_contract_block(topic)
    except ImportError:
        pass
    if not meth_structure:
        try:
            from config.orion_x_research_document_quality import orion_x_methodology_structure_block

            meth_structure = orion_x_methodology_structure_block()
        except ImportError:
            pass
    prompt = f"""
{strict_mode_block(mission_blob)}
{ox_binding}
{meth_structure}
{execution_contract}
{_method_depth_block(mission_blob)}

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
- Avoid single-factor causal claims in atmospheric forecasting; hypotheses must reflect multi-factor coupling (pollutant chemistry, meteorology, and temporal/emission context) when the gap is atmospheric.
- Output only the required sections.
{metric_rules}
- Keep novelty claims proportional to evidence; avoid overstatement.

{topic_aware}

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
{hyp_main}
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
{dataset_repro}
- Data preprocessing steps (max 4 bullets):

6) Method Design
- Baseline models (exactly 2):
- Proposed method components (max 5 bullets):
- Data representation / modality handling:
- Training or inference stages (max 4 bullets):
- Uncertainty / calibration strategy:
- Deployment interface or decision loop:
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
- Baseline comparison rationale:
- External validity / transfer check:
{eval_tail}
8) Stress Testing
- Ablation plan:
- Sensitivity analysis:
- Failure-mode analysis:
- Ontology-drift check:
- Confidence-failure handling:

9) Ontology-Native Execution Phases
- Phase 0 — Previous-Failure Memory Validation:
- Phase 1 — Mission Ontology Lock:
- Phase 2 — Scientific Domain Lock:
- Phase 3 — Problem Statement Extraction:
- Phase 4 — Scientific Gap Extraction:
- Phase 5 — Methodology Family Lock:
- Phase 6 — Benchmark Family Lock:
- Phase 7 — Deployment Family Lock:
- Phase 8 — Operational Environment Lock:
- Phase 9 — Universal Template Purge:
- Phase 10 — Forbidden Contamination Elimination:
- Phase 11 — Ontology-Compatible Retrieval Whitelist:
- Phase 12 — Literature Retrieval:
- Phase 13 — Literature Intelligence Extraction:
- Phase 14 — Problem-Native Methodology Generation:
- Phase 15 — Benchmark Generation:
- Phase 16 — Scientific Writing:
- Phase 17 — Ontology-Native Cluster Generation:
- Phase 18 — Validator Audit:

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
        "max_output_tokens": 2400,
    }
    draft_plan = ask_gemini(prompt=prompt, generation_config=generation_config)
    if not draft_plan:
        return draft_plan

    if not _ENABLE_PLAN_REFINEMENT:
        return _enforce_plan_quality(draft_plan, mission_blob)

    if forecasting_task:
        refine_metric = (
            "- Ensure PSH is mathematically defined and explicitly distinguished from forecast skill decay curves when used.\n"
            "- Ensure PSH follows canonical contiguous-horizon statistical form with alpha = 0.05 unless justified otherwise.\n"
            "- Ensure atmospheric memory length validation is included when discussing physical-neural linkage in atmospheric gaps.\n"
            "- Ensure L_mem is explicitly defined as the discrete lag corresponding to autocorrelation e-folding time tau when used.\n"
            "- Ensure at least one stronger atmospheric baseline beyond persistence is included when the gap is air-quality forecasting.\n"
        )
    else:
        refine_metric = (
            "- Do not add PSH, horizon-wise Diebold–Mariano, or RL/PPO blocks unless already explicitly required by the draft gap.\n"
            "- Ensure metrics and statistical tests match the task class described in the draft.\n"
        )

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
- Deepen the method design: keep concrete pipeline stages, data representation, uncertainty handling,
  deployment interface, and error analysis tied directly to the gap dossier.
- Keep claims conservative and evidence-grounded.
- Do not invent datasets or unsupported results.
{refine_metric}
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
        "max_output_tokens": 2400,
    }
    refined_plan = ask_gemini(prompt=refine_prompt, generation_config=refine_config)
    best_plan = refined_plan if refined_plan else draft_plan
    return _enforce_plan_quality(best_plan, mission_blob)


if __name__ == "__main__":
    gap_text = "Paste validated research gaps here"
    print(create_plan(gap_text))
