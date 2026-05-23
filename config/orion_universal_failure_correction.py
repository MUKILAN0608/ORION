"""
UNIVERSAL ORION FAILURE-CORRECTION DIRECTIVE
Global cross-domain stabilization rules — ontology-native, validator-first.
"""

from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Tuple

# ---------------------------------------------------------------------------
# Canonical priority (mission ontology first; semantic similarity last)
# ---------------------------------------------------------------------------

UNIVERSAL_ROUTING_PRIORITY: Tuple[str, ...] = (
    "mission_ontology",
    "benchmark_lineage",
    "modality_lineage",
    "deployment_lineage",
    "operational_realism",
    "scientific_evidence",
    "semantic_similarity",
)

UNIVERSAL_FINAL_PRIORITY: Tuple[str, ...] = (
    "mission_ontology",
    "ontology_lineage",
    "benchmark_lineage",
    "modality_lineage",
    "deployment_realism",
    "robustness_science",
    "literature_credibility",
    "operational_realism",
    "reproducibility",
    "semantic_similarity",
)

UNIVERSAL_FAILURE_CORRECTION_COMPACT = r"""
UNIVERSAL ORION FAILURE-CORRECTION DIRECTIVE (BINDING)

1. ONTOLOGY SUPERCLASS COLLAPSE — FORBIDDEN: generalized AI, smart systems, real-time AI,
autonomous systems, environmental AI, monitoring systems, predictive AI, anomaly-detection ecosystems.
MANDATORY: mission ontology identity overrides semantic similarity; no ontology reassignment.

2. EMBEDDING ROUTING CONTAMINATION — ROUTING PRIORITY: mission ontology > benchmark lineage >
modality lineage > deployment lineage > operational realism > scientific evidence > semantic similarity.
FORBIDDEN: embedding-first routing, semantic-neighbor expansion, buzzword traversal.

3. BENCHMARK TEMPLATE INHERITANCE — Benchmarks ONLY from mission ontology, benchmark family,
modality family, deployment context. FORBIDDEN cross-domain: BM25, DPR, Recall@k, MRR, BLEU/ROUGE,
PPO reward metrics, forecast metrics, rerankers unless mission-native. Validate BEFORE synthesis.

4. FORECAST TEMPLATE LEAKAGE — Forecast governance ONLY for forecasting-native / time-series missions.
FORBIDDEN horizon metrics, persistence baselines, rolling-forecast vocabulary on vision, robotics,
classification, anomaly, behavioral missions.

5. RL / CONTROL CONTAMINATION — RL ONLY if sequential decision optimization is mission-central,
policy learning is scientifically necessary, action-state formalism is benchmark-supported.
FORBIDDEN: PPO default, MARL novelty inflation, RL buzzword stacking.

6. LITERATURE OVER-EXPANSION — Prioritize ontology alignment, modality/benchmark compatibility,
deployment realism, venue quality. FORBIDDEN: embedding-only, title-overlap, buzzword retrieval,
generic AI surveys. Remove semantically adjacent but operationally invalid papers.

7. MODALITY-FAMILY COLLAPSE — Preserve modality-native reasoning. FORBIDDEN environmental↔drone,
robotics↔AV, monitoring↔surveillance, detection↔anomaly, edge-AI↔IoT crossover.

8. GENERIC EXECUTION BOILERPLATE — Plans MUST be ontology-conditioned, lifecycle-aware,
deployment-aware. FORBIDDEN identical "finalize dataset / implement baselines / train / validate" only.

9. SHALLOW GAP GENERATION — FORBIDDEN: lack of automation, low accuracy, limited monitoring,
lack of AI integration. REQUIRED: measurable robustness, deployment-grounded, benchmark-grounded gaps
(calibration instability, OOD failure, distribution shift, latency instability, environmental drift).

10. NOVELTY INFLATION — VALID novelty: operational robustness, deployment realism, uncertainty modeling,
compute-aware optimization, reproducibility. FORBIDDEN: acronym invention, architecture stacking,
"AI-powered" wording, buzzword recombination.

11. WEAK ONTOLOGY LOCKING — Ontology lock BEFORE retrieval, synthesis, benchmark selection,
evaluation, novelty. Immutable globally.

12. LITERATURE CREDIBILITY — Prioritize top-tier venues, benchmark-native papers, operational validation.
FORBIDDEN weak surveys and low-tier spam. Enforce minimum credibility thresholds.

13. VALIDATOR-FIRST — Validator authority overrides generation. HALT on contamination, ontology drift,
benchmark mismatch, literature contamination. FORBIDDEN hallucinated publication synthesis.

14. SCIENTIFIC WRITING — FORBIDDEN: cutting-edge, revolutionary, next-generation, AI-powered inflation.
MANDATORY: publication-grade, deployment-aware, benchmark-aligned, uncertainty-aware, reproducibility-focused.

15. TARGET STATE — Fully ontology-native, validator-first, contamination-resistant routing,
benchmark-lineage enforcement, modality-isolated reasoning, deployment-aware planning,
publication-grade synthesis across all domains.
""".strip()

_ONTOLOGY_SUPERCLASS = re.compile(
    r"\b(generalized\s+ai|general\s+ai|smart\s+systems?|real[- ]?time\s+ai|autonomous\s+systems?|"
    r"environmental\s+ai|monitoring\s+systems?|predictive\s+ai|anomaly\s+detection\s+ecosystems?|"
    r"predictive\s+systems?|intelligent\s+systems?)\b",
    re.I,
)

_MARKETING_HYPE = re.compile(
    r"\b(cutting[- ]edge|revolutionary|next[- ]generation|game[- ]changing|paradigm[- ]shifting|"
    r"state[- ]of[- ]the[- ]art\s+without\s+evidence|ai[- ]?powered\s+solution)\b",
    re.I,
)

_SHALLOW_GAP = re.compile(
    r"\b(lack\s+of\s+automation|low\s+accuracy|limited\s+monitoring|lack\s+of\s+ai\s+integration|"
    r"need\s+more\s+ai|insufficient\s+automation|manual\s+process(?:ing)?\s+only)\b",
    re.I,
)

_GENERIC_EXECUTION = re.compile(
    r"(?:finalize\s+dataset|implement\s+baselines?|train\s+(?:the\s+)?model|run\s+validation)",
    re.I,
)

_BENCHMARK_CONTAMINATION = re.compile(
    r"\b(bm25|dense\s+passage\s+retriev|dpr\b|recall@\d|mrr\b|bleu\b|rouge\b|"
    r"ppo\s+reward|policy\s+gradient\s+reward)\b",
    re.I,
)

_EMBEDDING_ROUTING_LEAK = re.compile(
    r"\b(embedding[- ]first|semantic[- ]neighbor|similarity[- ]only\s+retriev|"
    r"nearest[- ]neighbor\s+literature|vector\s+similarity\s+routing)\b",
    re.I,
)

_VALID_GAP_SIGNALS = re.compile(
    r"\b(calibration\s+instabilit|distribution\s+shift|ood\s+robust|deployment\s+degrad|"
    r"latency\s+instabilit|uncertainty\s+propagat|environmental\s+drift|cross[- ]domain\s+generalization)\b",
    re.I,
)


def universal_failure_correction_enabled() -> bool:
    val = os.getenv("ORION_UNIVERSAL_FAILURE_CORRECTION", "").strip().lower()
    if val in {"0", "false", "no", "off"}:
        return False
    if val in {"1", "true", "yes", "on"}:
        return True
    try:
        from config.orion_x_orchestration import orion_x_enterprise_enabled

        return orion_x_enterprise_enabled()
    except ImportError:
        return True


def universal_failure_correction_binding_block(topic: str = "", *, compact: bool = True) -> str:
    if not universal_failure_correction_enabled():
        return ""
    anchor = (topic or "[unspecified]").strip()[:700]
    routing = " > ".join(UNIVERSAL_ROUTING_PRIORITY)
    final = " > ".join(UNIVERSAL_FINAL_PRIORITY)
    body = f"""
{UNIVERSAL_FAILURE_CORRECTION_COMPACT}

MISSION ANCHOR: {anchor}
ROUTING PRIORITY: {routing}
FINAL PRIORITY: {final}
""".strip()
    if not compact and os.getenv("ORION_UNIVERSAL_FAILURE_CORRECTION_VERBOSE", "").lower() in {
        "1",
        "true",
        "yes",
        "on",
    }:
        return body
    return body


def detect_ontology_superclass_collapse(text: str, topic: str = "") -> List[str]:
    if not text:
        return []
    tl = (topic or "").lower()
    issues: List[str] = []
    for m in _ONTOLOGY_SUPERCLASS.finditer(text):
        phrase = m.group(0).lower()
        if phrase not in tl:
            issues.append(f"ontology_superclass:{phrase[:48]}")
    return issues[:8]


def detect_marketing_language(text: str) -> List[str]:
    if not text:
        return []
    return [f"marketing_hype:{m.group(0)[:40]}" for m in _MARKETING_HYPE.finditer(text)][:6]


def detect_shallow_gaps(text: str) -> List[str]:
    if not text:
        return []
    hits = _SHALLOW_GAP.findall(text)
    valid = _VALID_GAP_SIGNALS.search(text or "")
    if hits and not valid:
        return [f"shallow_gap:{h[:48]}" for h in hits[:6]]
    return [f"shallow_gap:{h[:48]}" for h in hits[:4]]


def detect_generic_execution_boilerplate(plan: str) -> List[str]:
    if not plan:
        return []
    matches = _GENERIC_EXECUTION.findall(plan)
    if len(matches) >= 3 and len(plan) < 1200:
        return ["generic_execution_boilerplate:identical_template_detected"]
    if len(matches) >= 4:
        return [f"generic_execution_boilerplate:{len(matches)}_generic_steps"]
    return []


def detect_benchmark_template_contamination(topic: str, text: str) -> List[str]:
    from orion_strict_mode import task_invokes_canonical_forecast_math

    if not text:
        return []
    tl = (topic or "").lower()
    blob = f"{topic}\n{text}"
    fc = task_invokes_canonical_forecast_math(blob)
    retrieval = any(k in tl for k in ("retrieval", "rag", "ranking", "mrr", "ndcg"))
    issues: List[str] = []
    for m in _BENCHMARK_CONTAMINATION.finditer(text):
        token = m.group(0).lower()
        if token in ("bleu", "rouge") and ("generat" in tl or "summar" in tl):
            continue
        if token in ("bm25", "dpr", "dense passage retriev", "mrr", "recall@") and retrieval:
            continue
        if "ppo" in token and any(k in tl for k in ("reinforcement", "rl ", " policy")):
            continue
        issues.append(f"benchmark_contamination:{token[:32]}")
    if not fc and re.search(r"\bhorizon[- ]wise|persistence\s+baseline|rolling\s+forecast", text, re.I):
        issues.append("forecast_leakage:non_forecast_mission")
    return issues[:10]


def detect_embedding_routing_language(text: str) -> List[str]:
    if not text:
        return []
    return [f"embedding_routing:{m.group(0)[:40]}" for m in _EMBEDDING_ROUTING_LEAK.finditer(text)][:4]


def run_universal_failure_correction_audit(
    *,
    topic: str = "",
    plan: str = "",
    gap_text: str = "",
    report_text: str = "",
    ontology_lock: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Deterministic audit for the 15 universal failure-correction rules."""
    blob = "\n".join(filter(None, [topic, plan, gap_text, report_text]))
    violations: List[str] = []
    violations.extend(detect_ontology_superclass_collapse(blob, topic))
    violations.extend(detect_marketing_language(blob))
    violations.extend(detect_shallow_gaps(gap_text or blob))
    violations.extend(detect_generic_execution_boilerplate(plan))
    violations.extend(detect_benchmark_template_contamination(topic, blob))
    violations.extend(detect_embedding_routing_language(blob))

    try:
        from config.orion_x_orchestration import (
            detect_semantic_superclass_drift,
            detect_undergraduate_gaps,
        )

        violations.extend(detect_undergraduate_gaps(gap_text or blob))
        violations.extend(detect_semantic_superclass_drift(blob, topic))
    except ImportError:
        pass

    if ontology_lock is not None:
        reg = str(ontology_lock.get("registry_key", ""))
        if reg in {"general_ml", "generic_ai", "general_ai", "smart systems", ""}:
            violations.append("ontology_lock:weak_or_generic_registry")

    critical = {
        "ontology_superclass",
        "benchmark_contamination",
        "forecast_leakage",
        "ontology_lock",
        "shallow_gap",
    }
    critical_hits = [v for v in violations if any(v.startswith(c) for c in critical)]

    return {
        "enabled": universal_failure_correction_enabled(),
        "violations": violations[:24],
        "violation_count": len(violations),
        "critical_violations": critical_hits,
        "passed": len(critical_hits) == 0,
        "routing_priority": list(UNIVERSAL_ROUTING_PRIORITY),
        "final_priority": list(UNIVERSAL_FINAL_PRIORITY),
    }
