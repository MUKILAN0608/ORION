from __future__ import annotations

import re
from typing import Any, Dict, Iterable, List, Tuple

from config.orion_x_scientific_execution_core import resolve_domain_execution_profile
from orion_evidence_ledger import build_evidence_ledger


def _clean(text: Any, *, limit: int = 260) -> str:
    value = re.sub(r"\s+", " ", str(text or "")).strip()
    if len(value) <= limit:
        return value
    return value[: limit - 3].rstrip() + "..."


def _safe_float(value: Any, default: float = 0.0) -> float:
    try:
        parsed = float(value)
        if parsed != parsed or parsed in {float("inf"), float("-inf")}:
            return default
        return parsed
    except Exception:
        return default


def _safe_int(value: Any, default: int = 0) -> int:
    try:
        return int(float(value))
    except Exception:
        return default


def _dedupe(items: Iterable[str], *, limit: int = 12) -> List[str]:
    out: List[str] = []
    seen = set()
    for item in items:
        cleaned = _clean(item)
        key = cleaned.lower()
        if not cleaned or key in seen:
            continue
        seen.add(key)
        out.append(cleaned)
        if len(out) >= limit:
            break
    return out


def _norm_phrase(text: Any) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(text or "").strip().lower()).strip()


def _dedupe_text_sentences(text: Any, *, limit: int = 4, char_limit: int = 900) -> str:
    raw = _clean(text, limit=char_limit)
    if not raw:
        return ""
    pieces = re.split(r"(?<=[.!?])\s+", raw)
    kept: List[str] = []
    seen: List[str] = []
    for piece in pieces:
        cleaned = _clean(piece, limit=char_limit)
        normed = _norm_phrase(cleaned)
        if not cleaned or not normed:
            continue
        if any(normed == prior or normed in prior or prior in normed for prior in seen):
            continue
        seen.append(normed)
        kept.append(cleaned)
        if len(kept) >= limit:
            break
    return _clean(" ".join(kept) if kept else raw, limit=char_limit)


def _first_nonempty(*values: Any, fallback: str = "") -> str:
    for value in values:
        cleaned = _clean(value)
        if cleaned:
            return cleaned
    return fallback


def _infer_publisher(ref: Dict[str, Any]) -> str:
    blob = " ".join(
        [
            str(ref.get("venue") or ""),
            str(ref.get("journal") or ""),
            str(ref.get("url") or ""),
            str((ref.get("external_ids") or {}).get("DOI") or ""),
        ]
    ).lower()
    mapping = (
        ("ieee", "IEEE"),
        ("springer", "Springer"),
        ("elsevier", "Elsevier"),
        ("nature", "Nature"),
        ("acm", "ACM"),
        ("wiley", "Wiley"),
        ("mdpi", "MDPI"),
        ("sciencedirect", "ScienceDirect"),
        ("arxiv", "arXiv"),
    )
    for token, label in mapping:
        if token in blob:
            return label
    venue = str(ref.get("venue") or ref.get("journal") or "").strip()
    if "transactions" in venue.lower():
        return "IEEE"
    return venue[:60] or "Publisher pending"


def _paper_novelty(ref: Dict[str, Any]) -> str:
    title = _clean(ref.get("title"), limit=120)
    methodology = _first_nonempty(ref.get("methodology_family"), ref.get("methodology"), fallback="the proposed method")
    benchmark = _first_nonempty(ref.get("dominant_benchmark_family"), ref.get("benchmark_importance"), fallback="its benchmark setting")
    novelty = _first_nonempty(ref.get("novelty_role"), ref.get("benchmark_importance"))
    if novelty:
        return _dedupe_text_sentences(
            f"{title} is notable because it uses {methodology} to advance {novelty.lower()} within {benchmark}.",
            limit=2,
            char_limit=220,
        )
    return _dedupe_text_sentences(
        f"{title} differentiates itself by applying {methodology} under {benchmark} rather than relying on generic baseline reporting.",
        limit=2,
        char_limit=220,
    )


def _paper_contribution(ref: Dict[str, Any]) -> str:
    methodology = _first_nonempty(ref.get("methodology_family"), ref.get("methodology"), fallback="a mission-aligned method")
    benchmark = _first_nonempty(ref.get("dominant_benchmark_family"), ref.get("benchmark_importance"), fallback="a domain benchmark")
    deployment = ", ".join(list(ref.get("deployment_signals") or [])[:2])
    if deployment:
        return _dedupe_text_sentences(
            f"The paper contributes {methodology} evidence tied to {benchmark} and deployment considerations such as {deployment}.",
            limit=2,
            char_limit=220,
        )
    return _dedupe_text_sentences(
        f"The paper contributes evidence on {methodology} within the {benchmark} ecosystem.",
        limit=2,
        char_limit=220,
    )


def _score_from_breakdown(evaluation: Any, key: str, default: float) -> float:
    if not isinstance(evaluation, dict):
        return default
    if key in evaluation:
        return max(0.0, min(1.0, _safe_float(evaluation.get(key), default)))
    breakdown = evaluation.get("score_breakdown") or evaluation.get("breakdown") or {}
    if isinstance(breakdown, dict) and key in breakdown:
        return max(0.0, min(1.0, _safe_float(breakdown.get(key), default)))
    return default


def _paper_limitations(ref: Dict[str, Any]) -> List[str]:
    limitations: List[str] = []
    methodology = _first_nonempty(ref.get("methodology_family"), ref.get("methodology"), fallback="the reported approach")
    benchmark = _first_nonempty(ref.get("dominant_benchmark_family"), ref.get("benchmark_importance"), fallback="the benchmark setting")
    if float(ref.get("credibility_score", 0) or 0) < 0.55:
        limitations.append(f"Authority signal around {methodology} remains below the preferred evidence threshold.")
    if bool(ref.get("deployment_vague_only")):
        limitations.append(f"Deployment assumptions for {methodology} are underspecified in field conditions.")
    if float(ref.get("reproducibility_signal", 0) or 0) < 0.4:
        limitations.append(f"Reproducibility detail is limited for {benchmark}.")
    if not list(ref.get("reported_metrics") or []):
        limitations.append(f"Benchmark reporting is incomplete for {benchmark}.")
    return _dedupe(limitations, limit=3)


def build_research_gap_contract(result: Dict[str, Any]) -> Dict[str, Any]:
    gap_intelligence = result.get("gap_intelligence") or {}
    topic = str(result.get("topic") or "")
    deployment = result.get("deployment_family_lock") or {}
    benchmark = result.get("benchmark_family_lock") or {}

    current_limitation = _dedupe_text_sentences(_first_nonempty(
        ((gap_intelligence.get("unresolved_scientific_bottlenecks") or [""])[:1] or [""])[0],
        result.get("gap_dossier"),
        fallback=f"Current evidence for {topic} still leaves mission-critical weaknesses unresolved.",
    ), limit=2, char_limit=320)
    operational_consequence = _dedupe_text_sentences(_first_nonempty(
        ((gap_intelligence.get("operational_instability") or [""])[:1] or [""])[0],
        ((gap_intelligence.get("deployment_weaknesses") or [""])[:1] or [""])[0],
        fallback="Operational adoption remains risky because failure handling and service reliability are not yet fully specified.",
    ), limit=2, char_limit=320)
    scientific_weakness = _dedupe_text_sentences(_first_nonempty(
        ((gap_intelligence.get("robustness_weaknesses") or [""])[:1] or [""])[0],
        ((gap_intelligence.get("reproducibility_gaps") or [""])[:1] or [""])[0],
        fallback="The literature base does not yet converge on a robust, reproducible methodology for the mission.",
    ), limit=2, char_limit=320)
    deployment_impact = _dedupe_text_sentences(_first_nonempty(
        ((gap_intelligence.get("deployment_weaknesses") or [""])[:1] or [""])[0],
        _clean(deployment.get("family") or deployment.get("deployment_family")),
        fallback="Deployment-readiness remains constrained by field integration and maintenance uncertainty.",
    ), limit=2, char_limit=320)
    unresolved_challenge = _dedupe_text_sentences(_first_nonempty(
        ((gap_intelligence.get("literature_contradictions") or [""])[:1] or [""])[0],
        ((gap_intelligence.get("benchmark_limitations") or [""])[:1] or [""])[0],
        fallback="Existing studies do not yet close the gap between benchmark performance and mission-grade deployment realism.",
    ), limit=2, char_limit=320)

    literature_failure_evidence = _dedupe(
        list(gap_intelligence.get("literature_contradictions") or [])
        + list(gap_intelligence.get("benchmark_limitations") or [])
        + list(gap_intelligence.get("reproducibility_gaps") or []),
        limit=6,
    )
    severity = min(
        1.0,
        (
            len(list(gap_intelligence.get("deployment_weaknesses") or []))
            + len(list(gap_intelligence.get("benchmark_limitations") or []))
            + len(list(gap_intelligence.get("literature_contradictions") or []))
            + len(list(gap_intelligence.get("robustness_weaknesses") or []))
        )
        / 12.0,
    )
    summary = _dedupe_text_sentences(
        f"The principal research gap for {topic} is the absence of a method that simultaneously resolves "
        f"{current_limitation.lower()} This weakness produces the operational consequence that "
        f"{operational_consequence.lower()} The remaining challenge is therefore to design a domain-native "
        f"approach with credible evaluation under {_clean(benchmark.get('family') or 'mission-compatible benchmarks').lower()} "
        f"and deployment conditions aligned with {_clean(deployment.get('family') or 'the target environment').lower()}.",
        limit=4,
        char_limit=900,
    )
    return {
        "current_limitation": current_limitation,
        "operational_consequence": operational_consequence,
        "scientific_weakness": scientific_weakness,
        "deployment_impact": deployment_impact,
        "unresolved_challenge": unresolved_challenge,
        "literature_failure_evidence": literature_failure_evidence,
        "benchmark_limitations": _dedupe(gap_intelligence.get("benchmark_limitations") or [], limit=5),
        "severity_score": round(severity, 3),
        "summary": summary,
        "visual_emphasis": "critical" if severity >= 0.66 else "elevated" if severity >= 0.4 else "moderate",
    }


_METHODOLOGY_STOPWORDS = {
    "the",
    "and",
    "for",
    "with",
    "from",
    "into",
    "under",
    "across",
    "using",
    "based",
    "system",
    "systems",
    "framework",
    "analysis",
    "intelligence",
    "research",
    "study",
    "current",
    "existing",
    "approach",
    "approaches",
    "method",
    "methods",
    "fail",
    "fails",
    "failed",
    "remain",
    "remains",
    "limited",
    "weak",
    "weakness",
}

_UPPER_METHOD_TOKENS = {"ai", "ml", "mri", "ct", "eeg", "ecg", "soc", "ids", "ips", "edr", "xdr", "pmu", "scada", "nlp", "rl"}


def _humanize_label(text: Any) -> str:
    cleaned = re.sub(r"[_-]+", " ", str(text or "")).strip()
    if not cleaned:
        return ""
    return re.sub(r"\s+", " ", cleaned).strip().title()


def _focus_phrase(*texts: Any, fallback: str = "Mission", max_words: int = 4) -> str:
    words: List[str] = []
    seen = set()
    for text in texts:
        for token in re.findall(r"[a-zA-Z0-9][a-zA-Z0-9+-]*", str(text or "")):
            key = token.lower()
            if len(key) < 3 or key in _METHODOLOGY_STOPWORDS or key in seen:
                continue
            seen.add(key)
            words.append(token.upper() if key in _UPPER_METHOD_TOKENS else token.capitalize())
            if len(words) >= max_words:
                return " ".join(words)
    return fallback


def _context_snippet(*values: Any, fallback: str = "", limit: int = 180) -> str:
    for value in values:
        cleaned = _clean(value, limit=limit)
        if cleaned:
            return cleaned
    return fallback


def _contains_any(text: str, phrases: Iterable[str]) -> bool:
    lowered = str(text or "").lower()
    return any(str(phrase).lower() in lowered for phrase in phrases)


def _methodology_signal_map(
    topic: str,
    domain: Dict[str, Any],
    gap_contract: Dict[str, Any],
    benchmark_lock: Dict[str, Any],
    deployment_lock: Dict[str, Any],
    benchmark_intelligence: Dict[str, Any],
    environment_lock: Dict[str, Any],
    infra_lock: Dict[str, Any],
    refs: List[Dict[str, Any]],
    problem_statement: str,
) -> Dict[str, bool]:
    blob = " ".join(
        [
            topic,
            problem_statement,
            str(domain.get("scientific_domain") or ""),
            str(domain.get("subdomain") or ""),
            " ".join(list(domain.get("modality_labels") or [])[:8]),
            str(gap_contract.get("current_limitation") or ""),
            str(gap_contract.get("scientific_weakness") or ""),
            str(gap_contract.get("operational_consequence") or ""),
            str(gap_contract.get("unresolved_challenge") or ""),
            str(benchmark_lock.get("family") or ""),
            str(deployment_lock.get("family") or ""),
            " ".join(list(benchmark_intelligence.get("mandatory_baselines") or [])[:8]),
            " ".join(list(environment_lock.get("robustness_constraints") or [])[:8]),
            " ".join(list(infra_lock.get("assumptions") or [])[:8]),
            " ".join(
                [
                    str(ref.get("methodology_family") or ref.get("methodology") or "")
                    for ref in refs[:4]
                ]
            ),
        ]
    ).lower()
    modality_count = len(list(domain.get("modality_labels") or []))
    return {
        "temporal": _contains_any(blob, ("temporal", "time series", "stream", "streaming", "sequence", "trajectory", "forecast", "event", "longitudinal", "propagation", "telemetry")),
        "graph": _contains_any(blob, ("graph", "network", "node", "edge", "relational", "topology", "citation", "knowledge graph", "attack path", "propagation")),
        "multimodal": modality_count >= 3 or _contains_any(blob, ("multimodal", "fusion", "multi-sensor", "multi view", "cross-modal", "multichannel")),
        "spatial": _contains_any(blob, ("image", "video", "vision", "segmentation", "lesion", "mri", "ct", "ultrasound", "geospatial", "spatial", "localization")),
        "real_time": _contains_any(blob, ("latency", "real-time", "real time", "stream processing", "online", "p99", "throughput", "bounded response time")),
        "uncertainty": _contains_any(blob, ("uncertainty", "confidence", "calibration", "risk", "abstention", "diagnostic", "trust", "probability")),
        "human_review": _contains_any(blob, ("human", "review", "analyst", "operator", "clinician", "counsel", "triage", "escalation")),
        "governance": _contains_any(blob, ("regulatory", "compliance", "privacy", "audit", "traceability", "policy", "safety code")),
        "resource_limited": _contains_any(blob, ("memory", "power", "edge", "compute budget", "gpu", "device", "runtime", "throughput", "latency")),
        "generalization": _contains_any(blob, ("multi-site", "multisite", "cross-site", "site shift", "domain shift", "generalization", "ood", "out-of-distribution", "cross-jurisdiction", "cross-dataset")),
        "safety_critical": _contains_any(blob, ("clinical", "patient safety", "safety", "mission-critical", "incident response", "grid", "command", "security")),
        "control_loop": _contains_any(blob, ("control", "dispatch", "policy", "actuation", "closed loop", "controller", "decision support", "response workflow")),
    }


def _make_method_step(
    step_id: str,
    title: str,
    kind: str,
    subtitle: str,
    *,
    inputs: Iterable[str] = (),
    checks: Iterable[str] = (),
    outputs: Iterable[str] = (),
    rationale: str = "",
    failure_modes: Iterable[str] = (),
    literature_basis: Iterable[str] = (),
    validation_focus: Iterable[str] = (),
) -> Dict[str, Any]:
    return {
        "id": step_id,
        "title": _clean(title, limit=80),
        "kind": kind,
        "subtitle": _clean(subtitle, limit=220),
        "inputs": _dedupe(inputs, limit=5),
        "checks": _dedupe(checks, limit=5),
        "outputs": _dedupe(outputs, limit=4),
        "rationale": _clean(rationale or subtitle, limit=220),
        "failure_modes": _dedupe(failure_modes, limit=4),
        "literature_basis": _dedupe(literature_basis, limit=4),
        "validation_focus": _dedupe(validation_focus, limit=4),
    }


def _problem_native_methodology_steps(
    family: str,
    topic: str,
    result: Dict[str, Any],
) -> Tuple[List[Dict[str, Any]], List[Tuple[str, str, str]]]:
    profile = resolve_domain_execution_profile(topic, result.get("ontology_lock"))
    domain = result.get("domain_intelligence") or {}
    gap_contract = result.get("research_gap_contract") or {}
    benchmark_lock = result.get("benchmark_family_lock") or {}
    deployment_lock = result.get("deployment_family_lock") or {}
    problem_lock = result.get("problem_statement_lock") or {}
    benchmark_intelligence = result.get("benchmark_intelligence") or {}
    environment_lock = result.get("operational_environment_lock") or {}
    infra_lock = result.get("infrastructure_assumptions_lock") or {}
    refs = list(result.get("ranked_references") or [])[:4]

    problem_statement = _context_snippet(problem_lock.get("statement"), topic, fallback=topic)
    current_limitation = _context_snippet(
        gap_contract.get("current_limitation"),
        result.get("gap_dossier"),
        fallback=f"Current evidence for {topic} remains insufficient.",
    )
    scientific_weakness = _context_snippet(
        gap_contract.get("scientific_weakness"),
        ((result.get("gap_intelligence") or {}).get("robustness_weaknesses") or [""])[0],
        fallback="Robustness, calibration, and reproducibility are not yet adequately resolved.",
    )
    operational_consequence = _context_snippet(
        gap_contract.get("operational_consequence"),
        gap_contract.get("deployment_impact"),
        fallback="Operational adoption remains risky without a reliable failure-handling path.",
    )
    unresolved_challenge = _context_snippet(
        gap_contract.get("unresolved_challenge"),
        fallback="Benchmark performance and field deployment realism remain disconnected.",
    )
    benchmark_family = _context_snippet(
        benchmark_lock.get("family"),
        profile.get("evaluation_family"),
        fallback=f"{family.replace('_', ' ')} benchmark suite",
    )
    deployment_family = _context_snippet(
        deployment_lock.get("family"),
        profile.get("deployment_family"),
        fallback="mission deployment workflow",
    )
    methodology_family = _context_snippet(
        profile.get("methodology_family"),
        domain.get("secondary_domain"),
        fallback="domain-native reasoning architecture",
    )

    problem_focus = _focus_phrase(problem_statement, topic, fallback=_humanize_label(domain.get("scientific_domain") or family))
    evidence_focus = _focus_phrase(
        domain.get("subdomain"),
        " ".join(list(domain.get("exact_keyword_hits") or [])[:6]),
        topic,
        fallback="Mission Evidence",
    )
    methodology_focus = _focus_phrase(methodology_family, domain.get("secondary_domain"), fallback="Domain Reasoning")
    benchmark_focus = _focus_phrase(
        benchmark_family,
        fallback="Benchmark",
    )
    deployment_focus = _focus_phrase(
        deployment_family,
        domain.get("application_domain"),
        fallback="Deployment",
    )
    robustness_focus = "Robustness And Calibration"
    uncertainty_focus = "Decision Policy"
    governance_focus = "Operational Oversight"
    recovery_focus = "Recovery"

    mandatory_baselines = _dedupe(benchmark_intelligence.get("mandatory_baselines") or [], limit=4)
    robustness_constraints = _dedupe(environment_lock.get("robustness_constraints") or [], limit=4)
    infra_assumptions = _dedupe(infra_lock.get("assumptions") or [], limit=4)
    anchor_methods = _dedupe(
        [str(ref.get("methodology_family") or ref.get("methodology") or "") for ref in refs],
        limit=3,
    )
    anchor_titles = _dedupe([str(ref.get("title") or "") for ref in refs], limit=2)
    signals = _methodology_signal_map(
        topic,
        domain,
        gap_contract,
        benchmark_lock,
        deployment_lock,
        benchmark_intelligence,
        environment_lock,
        infra_lock,
        refs,
        problem_statement,
    )

    graph_focus = _focus_phrase(domain.get("secondary_domain"), benchmark_family, fallback="Graph")
    temporal_focus = _focus_phrase(problem_statement, fallback="Temporal")
    fusion_focus = "Multimodal" if signals["multimodal"] else "Spatial"

    steps: List[Dict[str, Any]] = [
        _make_method_step(
            "problem_frame",
            f"{problem_focus} Problem Framing",
            "modeling",
            f"Formalize {problem_statement} as a {methodology_family.lower()} objective while directly targeting {current_limitation.lower()} and the unresolved challenge that {unresolved_challenge.lower()}.",
            inputs=[problem_focus, domain.get("scientific_domain"), topic],
            checks=[current_limitation, unresolved_challenge],
            outputs=[methodology_family, benchmark_family],
            rationale=f"The methodology starts by converting the mission text into an explicit research objective so later stages remain accountable to the stated scientific gap and benchmark context.",
            failure_modes=[current_limitation, unresolved_challenge],
            literature_basis=anchor_titles + anchor_methods[:2],
            validation_focus=mandatory_baselines[:2],
        ),
        _make_method_step(
            "evidence_protocol",
                f"{evidence_focus} Evidence Protocol",
            "data",
            f"Acquire and curate the mission evidence stack around {', '.join(list(domain.get('exact_keyword_hits') or [])[:4]) or topic}, preserving benchmark coverage, labeling fidelity, and failure cases exposed by the gap analysis.",
            inputs=list(domain.get("exact_keyword_hits") or []) + anchor_titles,
            checks=[current_limitation] + mandatory_baselines[:2],
            outputs=[evidence_focus, problem_focus],
            rationale=f"The evidence protocol is expanded to preserve the exact failure patterns the literature says are currently under-modeled.",
            failure_modes=[current_limitation, scientific_weakness],
            literature_basis=anchor_titles,
            validation_focus=mandatory_baselines[:2],
        ),
        _make_method_step(
            "measurement_design",
                f"{benchmark_focus} Measurement Design",
            "processing",
            f"Define annotation, segmentation, event, or outcome targets so the evidence protocol remains measurable under {benchmark_family.lower()} and does not hide the weakness that {scientific_weakness.lower()}.",
            inputs=[benchmark_family] + mandatory_baselines + list(domain.get("modality_labels") or [])[:2],
            checks=[scientific_weakness, current_limitation],
            outputs=[benchmark_focus, methodology_focus],
            rationale=f"Measurement design ensures the problem is scored with task-native targets instead of generic aggregate metrics that would obscure the real gap.",
            failure_modes=[scientific_weakness, unresolved_challenge],
            literature_basis=anchor_methods,
            validation_focus=[benchmark_family] + mandatory_baselines,
        ),
        _make_method_step(
            "representation_alignment",
                "Representation Alignment",
            "processing",
            f"Harmonize signals, schemas, and modality interactions so the pipeline preserves the problem structure in {problem_statement.lower()} under {deployment_family.lower()}.",
            inputs=list(domain.get("modality_labels") or []) + infra_assumptions,
            checks=robustness_constraints + infra_assumptions,
            outputs=[evidence_focus, deployment_focus],
            rationale=f"Representation alignment prevents the downstream model from collapsing important modality, temporal, or structural information needed by the deployment setting.",
            failure_modes=robustness_constraints + infra_assumptions,
            literature_basis=anchor_titles,
            validation_focus=robustness_constraints[:2],
        ),
        _make_method_step(
            "reasoning_design",
            f"{methodology_focus} Reasoning Design",
            "modeling",
            f"Design a {methodology_family.lower()} that closes {current_limitation.lower()} and is informed by anchor literature such as {', '.join(anchor_methods) or 'the strongest mission-aligned evidence'}.",
            inputs=[methodology_family] + anchor_methods + [problem_focus],
            checks=[scientific_weakness, unresolved_challenge],
            outputs=[methodology_focus, robustness_focus],
            rationale=f"This stage defines the central reasoning mechanism and ties it explicitly to the literature-backed methodology families most relevant to the problem.",
            failure_modes=[scientific_weakness, unresolved_challenge],
            literature_basis=anchor_titles + anchor_methods,
            validation_focus=mandatory_baselines[:2],
        ),
    ]
    if signals["graph"] or signals["temporal"] or signals["control_loop"]:
        specialization_title = (
            "Propagation Modeling"
            if signals["graph"] and signals["temporal"]
            else "Relational Modeling"
            if signals["graph"]
            else "Temporal Dynamics"
        )
        specialization_subtitle = (
            f"Model dependencies, propagation paths, and temporal evolution so the reasoning layer captures how {problem_statement.lower()} unfolds under mission conditions."
            if signals["graph"] or signals["temporal"]
            else f"Model the dynamic control structure required by {problem_statement.lower()}."
        )
        steps.append(
            _make_method_step(
                "structural_dynamics",
                specialization_title,
                "modeling",
                specialization_subtitle,
                inputs=[problem_statement] + anchor_methods,
                checks=robustness_constraints + [unresolved_challenge],
                outputs=[specialization_title, methodology_family],
                rationale=f"This specialization stage is activated because the text signals dynamic or dependency-heavy behavior that cannot be captured by a static predictor alone.",
                failure_modes=robustness_constraints + [unresolved_challenge],
                literature_basis=anchor_methods,
                validation_focus=mandatory_baselines[:2],
            )
        )
    if signals["multimodal"] or signals["spatial"]:
        steps.append(
            _make_method_step(
                "fusion_design",
                f"{fusion_focus} Fusion Design",
                "processing",
                f"Fuse complementary modalities and spatial cues from {', '.join(list(domain.get('modality_labels') or [])[:4]) or 'the mission evidence stack'} so decision quality does not depend on a single brittle signal source.",
                inputs=list(domain.get("modality_labels") or []) + list(domain.get("exact_keyword_hits") or [])[:2],
                checks=[scientific_weakness] + robustness_constraints[:2],
                outputs=[fusion_focus, evidence_focus],
                rationale=f"Fusion is introduced because the mission evidence indicates multiple informative modalities or spatial cues that should be reconciled before reasoning.",
                failure_modes=[scientific_weakness] + robustness_constraints[:2],
                literature_basis=anchor_titles,
                validation_focus=robustness_constraints[:2],
            )
        )
    steps.extend(
        [
            _make_method_step(
                "constraint_optimization",
                "Constraint-Aware Optimization",
                "modeling",
                f"Optimize the methodology under infrastructure and deployment constraints including {', '.join(infra_assumptions[:3]) or deployment_family}, while preventing the operational consequence that {operational_consequence.lower()}.",
                inputs=infra_assumptions + [deployment_family],
                checks=robustness_constraints + [operational_consequence],
                outputs=[deployment_focus, methodology_focus],
                rationale=f"The optimization stage enforces compute, latency, workflow, and reliability constraints so the proposal does not drift into an academically strong but operationally unusable design.",
                failure_modes=robustness_constraints + [operational_consequence],
                literature_basis=anchor_methods,
                validation_focus=infra_assumptions + robustness_constraints[:2],
            ),
            _make_method_step(
                "benchmark_protocol",
                "Benchmark And Stress-Test Protocol",
                "validation",
                f"Construct a benchmark plan around {benchmark_family.lower()} with mandatory baselines such as {', '.join(mandatory_baselines) or 'mission-native baselines'} so evaluation directly addresses the stated gap.",
                inputs=[benchmark_family] + mandatory_baselines,
                checks=mandatory_baselines + [unresolved_challenge],
                outputs=[benchmark_focus, benchmark_family],
                rationale=f"This benchmark protocol is explicitly gap-driven: it is designed to falsify weak claims under the baselines and stress conditions most relevant to the mission.",
                failure_modes=[unresolved_challenge] + mandatory_baselines,
                literature_basis=anchor_titles,
                validation_focus=[benchmark_family] + mandatory_baselines,
            ),
            _make_method_step(
                "ablation_protocol",
                "Ablation Protocol",
                "validation",
                f"Run controlled ablations over representation, reasoning, and constraint-handling choices so the contribution is attributable rather than a generic aggregation of components.",
                inputs=anchor_methods + [methodology_family, benchmark_family],
                checks=[current_limitation, scientific_weakness] + mandatory_baselines[:2],
                outputs=[methodology_focus, uncertainty_focus],
                rationale=f"Ablation is required to distinguish genuine methodological contribution from gains caused by data leakage, feature stacking, or benchmark artifacts.",
                failure_modes=[current_limitation, scientific_weakness],
                literature_basis=anchor_methods,
                validation_focus=mandatory_baselines[:2],
            ),
            _make_method_step(
                "robustness_calibration",
                robustness_focus,
                "validation",
                f"Stress test the system against {', '.join(robustness_constraints[:3]) or scientific_weakness.lower()} and quantify uncertainty where the literature still shows that {scientific_weakness.lower()}.",
                inputs=robustness_constraints + [scientific_weakness],
                checks=[scientific_weakness, current_limitation, unresolved_challenge],
                outputs=[robustness_focus, benchmark_focus],
                rationale=f"This stage directly targets the scientific weakness identified by the gap analysis, rather than treating robustness as an optional post-processing step.",
                failure_modes=[scientific_weakness, current_limitation, unresolved_challenge],
                literature_basis=anchor_titles,
                validation_focus=robustness_constraints + mandatory_baselines[:1],
            ),
        ]
    )
    if signals["uncertainty"] or signals["safety_critical"]:
        steps.append(
            _make_method_step(
                "decision_policy",
                "Decision Policy And Escalation",
                "validation",
                f"Translate confidence, calibration, and abstention behavior into a decision policy that is safe under {deployment_family.lower()} and explicit about the residual risk that {operational_consequence.lower()}.",
                inputs=[deployment_family, scientific_weakness] + robustness_constraints[:2],
                checks=[operational_consequence, unresolved_challenge],
                outputs=[uncertainty_focus, deployment_focus],
                rationale=f"When the mission is safety-sensitive or uncertainty-laden, the model output must be converted into an explicit escalation policy rather than a raw score.",
                failure_modes=[operational_consequence, unresolved_challenge],
                literature_basis=anchor_titles,
                validation_focus=robustness_constraints[:2],
            )
        )
    if signals["generalization"]:
        steps.append(
            _make_method_step(
                "transfer_validation",
                "Transfer Validation",
                "validation",
                f"Validate site, institution, environment, or regime transfer so the methodology demonstrates generalization beyond the narrow conditions criticized in the current literature.",
                inputs=robustness_constraints + list(domain.get("exact_keyword_hits") or [])[:2],
                checks=[scientific_weakness, unresolved_challenge],
                outputs=[robustness_focus, evidence_focus],
                rationale=f"Transfer validation is activated because the topic text or gap analysis indicates cross-site, cross-regime, or cross-jurisdiction deployment pressure.",
                failure_modes=[scientific_weakness, unresolved_challenge],
                literature_basis=anchor_titles,
                validation_focus=robustness_constraints[:3],
            )
        )
    if signals["human_review"] or signals["governance"]:
        steps.append(
            _make_method_step(
                "oversight_traceability",
                "Operational Oversight And Traceability",
                "deployment",
                f"Embed analyst, operator, clinician, or reviewer checkpoints with traceable evidence paths so deployment remains auditable and recoverable under {deployment_family.lower()}.",
                inputs=[deployment_family] + anchor_titles + infra_assumptions[:2],
                checks=[operational_consequence, unresolved_challenge],
                outputs=[governance_focus, recovery_focus],
                rationale=f"This stage ensures the methodology remains human-governable when the deployment setting requires review, accountability, or post-hoc audit.",
                failure_modes=[operational_consequence, unresolved_challenge],
                literature_basis=anchor_titles,
                validation_focus=infra_assumptions[:2],
            )
        )
    steps.extend(
        [
            _make_method_step(
                "deployment_integration",
                f"{deployment_focus} Deployment Integration",
                "deployment",
                f"Integrate the methodology into {deployment_family.lower()} with explicit workflow, communication, and compute assumptions so the proposal remains deployment-feasible.",
                inputs=[deployment_family] + infra_assumptions,
                checks=[operational_consequence] + infra_assumptions[:2],
                outputs=[deployment_focus, governance_focus],
                rationale=f"The integration stage maps the research design into the actual deployment workflow and makes the operational assumptions visible.",
                failure_modes=[operational_consequence] + infra_assumptions[:2],
                literature_basis=anchor_titles,
                validation_focus=infra_assumptions + robustness_constraints[:1],
            ),
            _make_method_step(
                "recovery_audit",
                "Recovery Audit",
                "deployment",
                f"Define fallback, audit, and adaptation logic for the residual risk that {operational_consequence.lower()} while continuously monitoring the unresolved challenge that {unresolved_challenge.lower()}.",
                inputs=[operational_consequence, unresolved_challenge],
                checks=[unresolved_challenge, scientific_weakness] + anchor_titles,
                outputs=[recovery_focus, uncertainty_focus],
                rationale=f"The final stage formalizes what happens when the methodology fails so deployment realism includes recovery, monitoring, and corrective adaptation.",
                failure_modes=[operational_consequence, unresolved_challenge, scientific_weakness],
                literature_basis=anchor_titles,
                validation_focus=robustness_constraints[:2],
            ),
        ]
    )
    edges = [(steps[index]["id"], steps[index + 1]["id"], "next stage") for index in range(len(steps) - 1)]
    step_ids = {step["id"] for step in steps}
    if "structural_dynamics" in step_ids:
        edges.append(("reasoning_design", "structural_dynamics", "dependency modeling"))
        edges.append(("structural_dynamics", "constraint_optimization", "dynamic constraints"))
    if "fusion_design" in step_ids:
        edges.append(("representation_alignment", "fusion_design", "cross-modal fusion"))
        edges.append(("fusion_design", "constraint_optimization", "fusion constraints"))
    if "decision_policy" in step_ids:
        edges.append(("robustness_calibration", "decision_policy", "calibrated actions"))
        edges.append(("decision_policy", "deployment_integration", "runtime escalation"))
    if "oversight_traceability" in step_ids:
        edges.append(("benchmark_protocol", "oversight_traceability", "audit evidence"))
        edges.append(("oversight_traceability", "deployment_integration", "human review"))
    if "transfer_validation" in step_ids:
        edges.append(("benchmark_protocol", "transfer_validation", "cross-domain validation"))
        edges.append(("transfer_validation", "deployment_integration", "generalization gate"))
    edges = list(dict.fromkeys(edges))
    return steps, edges


def build_methodology_blueprint(result: Dict[str, Any]) -> Dict[str, Any]:
    topic = str(result.get("topic") or "")
    domain = result.get("domain_intelligence") or {}
    family = str(domain.get("canonical_family") or "unresolved_domain")
    plan = _clean(result.get("plan"), limit=600)
    benchmark_lock = result.get("benchmark_family_lock") or {}
    deployment_lock = result.get("deployment_family_lock") or {}
    gap_contract = result.get("research_gap_contract") or {}
    profile = resolve_domain_execution_profile(topic, result.get("ontology_lock"))
    refs = list(result.get("ranked_references") or [])[:18]
    steps, edge_defs = _problem_native_methodology_steps(family, topic, result)

    nodes: List[Dict[str, Any]] = []
    for index, step in enumerate(steps):
        nodes.append(
            {
                "id": step["id"],
                "title": step["title"],
                "subtitle": step["subtitle"],
                "kind": step["kind"],
                "order": index + 1,
                "inputs": _dedupe(
                    list(step.get("inputs") or [])
                    + list((result.get("problem_statement_lock") or {}).get("problem_tokens") or [])
                    + list((domain.get("exact_keyword_hits") or [])[:4]),
                    limit=6,
                ),
                "outputs": _dedupe(
                    list(step.get("outputs") or [])
                    + [
                        step["title"],
                        str((deployment_lock or {}).get("family") or ""),
                        str((benchmark_lock or {}).get("family") or ""),
                    ],
                    limit=4,
                ),
                "checks": _dedupe(
                    list(step.get("checks") or [])
                    + list((result.get("benchmark_intelligence") or {}).get("mandatory_baselines") or [])
                    + list((result.get("operational_environment_lock") or {}).get("robustness_constraints") or []),
                    limit=5,
                ),
                "rationale": _clean(step.get("rationale"), limit=220),
                "failure_modes": _dedupe(step.get("failure_modes") or [], limit=4),
                "literature_basis": _dedupe(step.get("literature_basis") or [], limit=4),
                "validation_focus": _dedupe(step.get("validation_focus") or [], limit=4),
            }
        )
    edges = [{"source": src, "target": dst, "label": label} for src, dst, label in edge_defs]
    evaluation_checks = _dedupe(
        list((result.get("benchmark_intelligence") or {}).get("mandatory_baselines") or [])
        + list((benchmark_lock or {}).get("allowed_metrics") or []),
        limit=8,
    )
    deployment_touchpoints = _dedupe(
        list((result.get("operational_environment_lock") or {}).get("robustness_constraints") or [])
        + list((result.get("infrastructure_assumptions_lock") or {}).get("assumptions") or []),
        limit=8,
    )
    anchor_titles = _dedupe([str(ref.get("title") or "") for ref in refs], limit=4)
    design_principles = _dedupe(
        [
            str(profile.get("methodology_family") or ""),
            str(profile.get("scientific_domain") or ""),
            str(gap_contract.get("current_limitation") or ""),
            str(gap_contract.get("scientific_weakness") or ""),
            str(gap_contract.get("operational_consequence") or ""),
            str((benchmark_lock or {}).get("family") or ""),
            str((deployment_lock or {}).get("family") or ""),
        ],
        limit=8,
    )
    methodology_narrative = _clean(
        f"This blueprint is problem-native: it starts from {topic}, targets the gap that {str(gap_contract.get('current_limitation') or '').lower()}, "
        f"evaluates under {str((benchmark_lock or {}).get('family') or 'mission benchmarks').lower()}, and deploys through "
        f"{str((deployment_lock or {}).get('family') or 'the target workflow').lower()}.",
        limit=400,
    )
    return {
        "title": f"{_clean(domain.get('scientific_domain') or topic, limit=120)} Methodology Blueprint",
        "diagram_title": f"{_clean(topic, limit=140)} Scientific Workflow",
        "family": family,
        "steps": nodes,
        "edges": edges,
        "evaluation_checks": evaluation_checks,
        "deployment_touchpoints": deployment_touchpoints,
        "review_nodes": [node["id"] for node in nodes if node["kind"] in {"validation", "deployment"}],
        "anchor_papers": anchor_titles,
        "plan_context": plan,
        "design_principles": design_principles,
        "methodology_narrative": methodology_narrative,
        "problem_trace": _dedupe(
            [
                str((result.get("problem_statement_lock") or {}).get("statement") or topic),
                str(gap_contract.get("current_limitation") or ""),
                str(gap_contract.get("scientific_weakness") or ""),
            ],
            limit=5,
        ),
        "constraint_trace": _dedupe(
            list((result.get("operational_environment_lock") or {}).get("robustness_constraints") or [])
            + list((result.get("infrastructure_assumptions_lock") or {}).get("assumptions") or []),
            limit=8,
        ),
        "literature_alignment": _dedupe(
            [str(ref.get("title") or "") for ref in refs[:4]]
            + [str(ref.get("methodology_family") or ref.get("methodology") or "") for ref in refs[:4]],
            limit=8,
        ),
    }


def build_literature_graph_contract(result: Dict[str, Any]) -> Dict[str, Any]:
    topic = str(result.get("topic") or "")
    refs = list(result.get("ranked_references") or result.get("literature_references") or [])[:32]
    evidence_rows = {
        str(row.get("title") or "").strip().lower(): row
        for row in list((result.get("evidence_ledger") or {}).get("evidence_rows") or [])
        if str(row.get("title") or "").strip()
    }
    nodes: List[Dict[str, Any]] = [{"id": "mission", "type": "mission", "label": _clean(topic, limit=90)}]
    edges: List[Dict[str, Any]] = []
    clusters: Dict[str, str] = {}
    for index, ref in enumerate(refs, start=1):
        evidence_row = evidence_rows.get(str(ref.get("title") or "").strip().lower(), {})
        cluster = _first_nonempty(
            evidence_row.get("cluster_label"),
            ref.get("methodology_family"),
            ref.get("methodology"),
            ref.get("dominant_benchmark_family"),
            fallback="Mission-Aligned Evidence",
        )
        cluster_id = clusters.setdefault(cluster, f"cluster-{len(clusters)+1}")
        if not any(node["id"] == cluster_id for node in nodes):
            nodes.append({"id": cluster_id, "type": "cluster", "label": _clean(cluster, limit=80)})
            edges.append({"source": "mission", "target": cluster_id, "type": "cluster-membership"})
        paper_id = f"paper-{index}"
        url = _first_nonempty(ref.get("url"), ref.get("doi_url"), ref.get("paper_url"))
        novelty_role = _first_nonempty(
            ref.get("novelty_role"),
            ref.get("benchmark_importance"),
            fallback="Anchor evidence for the mission-aligned literature cluster.",
        )
        nodes.append(
            {
                "id": paper_id,
                "type": "paper",
                "label": _clean(ref.get("title"), limit=110),
                "title": _clean(ref.get("title"), limit=180),
                "venue": _clean(ref.get("venue") or ref.get("journal"), limit=100),
                "publisher": _infer_publisher(ref),
                "url": url,
                "year": _safe_int(ref.get("year") or ref.get("published")),
                "citations": _safe_int(ref.get("citations")),
                "relevance_score": round(max(0.0, min(1.0, _safe_float(ref.get("relevance_score"), 0.0))), 3),
                "novelty_contribution": _paper_novelty(ref),
                "methodology": _first_nonempty(ref.get("methodology_family"), ref.get("methodology")),
                "limitations": _paper_limitations(ref),
                "benchmark_ecosystem": _first_nonempty(ref.get("dominant_benchmark_family"), ref.get("benchmark_importance")),
                "deployment_realism": _first_nonempty(
                    ", ".join(list(ref.get("deployment_signals") or [])[:3]),
                    "Deployment detail remains limited.",
                ),
                "scientific_contribution": _paper_contribution(ref),
                "cluster": cluster_id,
            }
        )
        edges.append({"source": cluster_id, "target": paper_id, "type": "paper-membership"})
    sorted_refs = sorted(
        [node for node in nodes if node.get("type") == "paper"],
        key=lambda node: (-_safe_int(node.get("citations")), -_safe_float(node.get("relevance_score"))),
    )
    for idx in range(len(sorted_refs) - 1):
        source = sorted_refs[idx]
        target = sorted_refs[idx + 1]
        if source.get("cluster") != target.get("cluster"):
            edges.append({"source": source["id"], "target": target["id"], "type": "cross-cluster-citation"})
    return {
        "nodes": nodes,
        "edges": edges,
        "cluster_count": len(clusters),
        "paper_count": len(refs),
    }


def build_domain_testing_contract(result: Dict[str, Any]) -> Dict[str, Any]:
    topic = str(result.get("topic") or "")
    domain = result.get("domain_intelligence") or {}
    return {
        "input_text": topic,
        "resolved_family": str(domain.get("canonical_family") or ""),
        "resolved_scientific_domain": str(domain.get("scientific_domain") or ""),
        "routing_confidence": _safe_float(domain.get("routing_confidence"), 0.0),
        "routing_rationale": _clean(domain.get("routing_rationale"), limit=320),
        "top_family_candidates": list(domain.get("top_family_candidates") or [])[:5],
        "matched_aliases": list(domain.get("exact_keyword_hits") or [])[:8],
        "query_variants": list(domain.get("query_variants") or [])[:6],
        "blocked_families": list(domain.get("blocked_families") or [])[:5],
        "ambiguity_flag": bool(domain.get("ambiguity_flag")),
        "ambiguity_reason": _clean(domain.get("ambiguity_reason"), limit=220),
    }


def build_evidence_ledger_contract(result: Dict[str, Any]) -> Dict[str, Any]:
    return build_evidence_ledger(
        topic=str(result.get("topic") or ""),
        ranked_refs=list(result.get("ranked_references") or result.get("literature_references") or []),
        literature_intelligence=result.get("literature_intelligence") or {},
        benchmark_intelligence=result.get("benchmark_intelligence") or {},
        gap_intelligence=result.get("gap_intelligence") or {},
        problem_statement_lock=result.get("problem_statement_lock") or {},
        operational_environment_lock=result.get("operational_environment_lock") or {},
        infrastructure_assumptions_lock=result.get("infrastructure_assumptions_lock") or {},
        benchmark_family_lock=result.get("benchmark_family_lock") or {},
        deployment_family_lock=result.get("deployment_family_lock") or {},
        report_id=str(((result.get("report_runtime") or {}) if isinstance(result.get("report_runtime"), dict) else {}).get("report_id") or ""),
    )


def build_literature_landscape_contract(result: Dict[str, Any]) -> Dict[str, Any]:
    refs = list(result.get("ranked_references") or result.get("literature_references") or [])[:28]
    methodologies = _dedupe(
        [str(ref.get("methodology_family") or ref.get("methodology") or "") for ref in refs],
        limit=6,
    )
    benchmarks = _dedupe(
        [str(ref.get("dominant_benchmark_family") or ref.get("benchmark_importance") or "") for ref in refs],
        limit=6,
    )
    deployments = _dedupe(
        [", ".join(list(ref.get("deployment_signals") or [])[:2]) for ref in refs if list(ref.get("deployment_signals") or [])],
        limit=6,
    )
    recurring_limitations = _dedupe(
        [item for ref in refs for item in _paper_limitations(ref)],
        limit=8,
    )
    consensus_parts = [
        f"Dominant methodologies center on {', '.join(methodologies[:3])}." if methodologies else "",
        f"Benchmark ecosystems are concentrated around {', '.join(benchmarks[:3])}." if benchmarks else "",
        f"Deployment evidence most often references {', '.join(deployments[:3])}." if deployments else "",
    ]
    consensus = _dedupe_text_sentences(" ".join(part for part in consensus_parts if part).strip(), limit=3, char_limit=280)
    paper_analysis = [
        {
            "title": _clean(ref.get("title"), limit=160),
            "publisher": _infer_publisher(ref),
            "methodology": _first_nonempty(ref.get("methodology_family"), ref.get("methodology")),
            "novelty": _paper_novelty(ref),
            "limitations": _paper_limitations(ref),
            "benchmark_ecosystem": _first_nonempty(ref.get("dominant_benchmark_family"), ref.get("benchmark_importance")),
            "deployment_realism": _first_nonempty(", ".join(list(ref.get("deployment_signals") or [])[:3]), "Deployment detail remains limited."),
            "scientific_contribution": _paper_contribution(ref),
            "credibility_score": round(_safe_float(ref.get("credibility_score"), 0.0), 3),
        }
        for ref in refs[:5]
    ]
    methodology_gaps = _dedupe(
        [f"Methodological coverage remains thin around {item}." for item in recurring_limitations[:3]],
        limit=4,
    )
    deployment_gaps = _dedupe(
        [str(item) for item in recurring_limitations if "deployment" in str(item).lower() or "field" in str(item).lower()],
        limit=4,
    )
    benchmark_gaps = _dedupe(
        [str(item) for item in recurring_limitations if "benchmark" in str(item).lower() or "reproducibility" in str(item).lower()],
        limit=4,
    )
    coverage_summary = _clean(
        f"The retrieved corpus covers {len(methodologies)} major methodology families, {len(benchmarks)} benchmark ecosystems, "
        f"and {len(deployments)} deployment signal groups across the strongest ranked references.",
        limit=220,
    )
    return {
        "scientific_trends": [
            consensus_parts[0],
            consensus_parts[1],
        ],
        "dominant_methodologies": methodologies,
        "benchmark_evolution": benchmarks,
        "deployment_ecosystems": deployments,
        "operational_bottlenecks": recurring_limitations[:4],
        "literature_consensus": consensus,
        "unresolved_challenges": recurring_limitations[4:] or recurring_limitations[:3],
        "paper_analysis": paper_analysis,
        "methodology_gaps": methodology_gaps,
        "benchmark_gaps": benchmark_gaps,
        "deployment_gaps": deployment_gaps,
        "coverage_summary": coverage_summary,
    }


def build_dashboard_contract(result: Dict[str, Any]) -> Dict[str, Any]:
    refs = list(result.get("ranked_references") or [])[:24]
    evaluation = result.get("evaluation") or {}
    literature_cred = 0.55
    if refs:
        literature_cred = sum(float(ref.get("credibility_score", 0.55) or 0.55) for ref in refs) / len(refs)
    deployment_ready = min(
        1.0,
        0.4
        + 0.1 * min(len(list((result.get("operational_environment_lock") or {}).get("robustness_constraints") or [])), 4)
        + 0.1 * min(len(list((result.get("infrastructure_assumptions_lock") or {}).get("assumptions") or [])), 3),
    )
    novelty = _score_from_breakdown(evaluation, "novelty_score", 0.62)
    feasibility = _score_from_breakdown(evaluation, "feasibility_score", 0.58)
    risk = min(
        1.0,
        max(
            0.1,
            len(list(result.get("research_pipeline_warnings") or [])) / 18.0,
            _safe_float(((result.get("research_gap_contract") or {}).get("severity_score")), 0.3),
        ),
    )
    kpis = [
        {"id": "novelty", "label": "Novelty Score", "value": round(novelty, 3)},
        {"id": "feasibility", "label": "Feasibility Score", "value": round(feasibility, 3)},
        {"id": "literature", "label": "Literature Credibility", "value": round(literature_cred, 3)},
        {"id": "deployment", "label": "Deployment Readiness", "value": round(deployment_ready, 3)},
        {"id": "risk", "label": "Scientific Risk Level", "value": round(risk, 3)},
    ]
    radar = [
        {"subject": "Novelty", "value": round(novelty, 3)},
        {"subject": "Feasibility", "value": round(feasibility, 3)},
        {"subject": "Credibility", "value": round(literature_cred, 3)},
        {"subject": "Deployment", "value": round(deployment_ready, 3)},
        {"subject": "Risk Control", "value": round(1.0 - risk, 3)},
    ]
    benchmark_mix = _dedupe(
        [
            str(ref.get("dominant_benchmark_family") or "")
            for ref in refs
            if str(ref.get("dominant_benchmark_family") or "").strip()
        ],
        limit=6,
    )
    benchmark_bars = [
        {"name": name, "value": round(max(0.2, 1.0 - (idx * 0.1)), 3)}
        for idx, name in enumerate(benchmark_mix)
    ]
    blueprint = result.get("methodology_blueprint") or {}
    blueprint_steps = list(blueprint.get("steps") or [])
    blueprint_edges = list(blueprint.get("edges") or [])
    kind_diversity = len({str(step.get("kind") or "") for step in blueprint_steps if str(step.get("kind") or "").strip()})
    methodology_complexity = min(
        1.0,
        (
            len(blueprint_steps) / 14.0
            + len(blueprint_edges) / 24.0
            + kind_diversity / 10.0
            + len(list(blueprint.get("review_nodes") or [])) / 12.0
        )
        / 2.2,
    )
    return {
        "kpis": kpis,
        "radar": radar,
        "benchmark_bars": benchmark_bars,
        "methodology_complexity": methodology_complexity,
        "gap_heatmap": [
            {
                "label": label.replace("_", " ").title(),
                "value": min(1.0, len(list((result.get("gap_intelligence") or {}).get(label) or [])) / 4.0),
            }
            for label in (
                "benchmark_limitations",
                "deployment_weaknesses",
                "robustness_weaknesses",
                "literature_contradictions",
            )
        ],
    }


def build_overview_contract(result: Dict[str, Any]) -> Dict[str, Any]:
    domain = result.get("domain_intelligence") or {}
    gap_contract = result.get("research_gap_contract") or {}
    goals = result.get("goals")
    goal_items: List[str] = []
    if isinstance(goals, str) and goals.strip():
        goal_items.append(_clean(goals, limit=220))
    elif isinstance(goals, list):
        goal_items.extend(_dedupe([str(item) for item in goals], limit=4))
    goal_items.extend(list(gap_contract.get("benchmark_limitations") or [])[:2])
    return {
        "topic": _clean(result.get("topic"), limit=220),
        "problem_statement": _clean(((result.get("problem_statement_lock") or {}).get("statement") or result.get("mission")), limit=420),
        "domain_classification": {
            "primary_domain": str(domain.get("primary_domain") or domain.get("scientific_domain") or ""),
            "secondary_domain": str(domain.get("secondary_domain") or domain.get("scientific_domain") or ""),
            "subdomain": str(domain.get("subdomain") or domain.get("subdomain_profile") or ""),
            "application_domain": str(domain.get("application_domain") or result.get("topic") or ""),
        },
        "constraints": _dedupe(
            [str(item) for item in list((result.get("combined_constraints_profile") or {}).get("constraints") or [])]
            or [str(result.get("constraints") or "")],
            limit=6,
        ),
        "research_gap": _clean(gap_contract.get("summary") or result.get("gap_dossier"), limit=420),
        "objectives": _dedupe(goal_items, limit=4),
    }


def build_output_summary_contract(result: Dict[str, Any]) -> Dict[str, Any]:
    dashboard = result.get("dashboard_contract") or {}
    kpis = {str(item.get("id") or ""): _safe_float(item.get("value"), 0.0) for item in list(dashboard.get("kpis") or []) if isinstance(item, dict)}
    return {
        "conclusion_summary": _clean(
            ((result.get("research_gap_contract") or {}).get("summary") or result.get("executive_summary") or result.get("gap_dossier")),
            limit=420,
        ),
        "scientific_impact": _clean(result.get("impact_estimate"), limit=320),
        "deployment_readiness": round(kpis.get("deployment", 0.0), 3),
        "risk_outlook": round(kpis.get("risk", 0.0), 3),
        "future_scope": _clean(result.get("reflection"), limit=360),
        "commercialization_potential": _clean(result.get("publication_readiness"), limit=320),
    }


def build_publication_contracts(result: Dict[str, Any]) -> Dict[str, Any]:
    gap_contract = build_research_gap_contract(result)
    seeded = {**result, "research_gap_contract": gap_contract}
    evidence_ledger = build_evidence_ledger_contract(seeded)
    seeded = {**seeded, "evidence_ledger": evidence_ledger}
    methodology = build_methodology_blueprint(seeded)
    graph = build_literature_graph_contract(seeded)
    landscape = build_literature_landscape_contract({**seeded, "methodology_blueprint": methodology, "literature_graph": graph})
    dashboard = build_dashboard_contract({**seeded, "methodology_blueprint": methodology})
    seeded = {**seeded, "methodology_blueprint": methodology, "literature_graph": graph, "dashboard_contract": dashboard}
    overview = build_overview_contract({**seeded, "research_gap_contract": gap_contract})
    output_summary = build_output_summary_contract({**seeded, "research_gap_contract": gap_contract})
    domain_testing = build_domain_testing_contract(result)
    return {
        "evidence_ledger": evidence_ledger,
        "domain_testing_contract": domain_testing,
        "research_gap_contract": gap_contract,
        "methodology_blueprint": methodology,
        "literature_graph": graph,
        "literature_landscape": landscape,
        "dashboard_contract": dashboard,
        "overview_contract": overview,
        "output_summary_contract": output_summary,
    }
