"""
Deep scientific literature intelligence — per-paper depth schema and credibility enforcement.
"""

from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional, Tuple

_DEPTH_FIELDS = (
    "scientific_objective",
    "architecture_reasoning",
    "representation_learning",
    "optimization_strategy",
    "benchmark_protocol",
    "evaluation_methodology",
    "deployment_context",
    "hardware_constraints",
    "computational_tradeoffs",
    "robustness_characteristics",
    "calibration_characteristics",
    "failure_modes",
    "strengths",
    "limitations",
    "scientific_relevance",
    "remaining_research_gap",
    "operational_survivability",
    "scalability_characteristics",
)

_SHALLOW_PATTERNS = re.compile(
    r"^(this paper|the authors|we propose|not specified|not inferable|n/a|unknown)\b",
    re.I,
)


def deep_literature_enabled() -> bool:
    try:
        from config.orion_x_enterprise_core import enterprise_core_enabled

        return enterprise_core_enabled()
    except ImportError:
        pass
    try:
        from config.orion_x_production_stabilization import production_stabilization_enabled

        return production_stabilization_enabled()
    except ImportError:
        return False


def _text_blob(ref: Dict[str, Any]) -> str:
    parts = [
        ref.get("title"),
        ref.get("summary"),
        ref.get("abstract"),
        ref.get("snippet"),
        ref.get("literature_depth_summary"),
    ]
    return " ".join(str(p) for p in parts if p).lower()


def score_paper_depth(ref: Dict[str, Any]) -> float:
    """0–1 depth score from abstract text and enriched fields."""
    blob = _text_blob(ref)
    if len(blob) < 40:
        return 0.1
    score = 0.0
    checks = [
        (r"\b(dataset|benchmark|metric|f1|accuracy|map|auc|rmse|latency|edge|deploy)\b", 0.15),
        (r"\b(architecture|model|network|transformer|cnn|gnn|fusion|encoder)\b", 0.12),
        (r"\b(limitation|failure|ood|robust|uncertain|calibrat|scalab)\b", 0.12),
        (r"\b(train|optim|loss|learning rate|ablation|baseline)\b", 0.10),
        (r"\b(sensor|modality|temporal|spatial|signal|pipeline)\b", 0.10),
    ]
    for pat, w in checks:
        if re.search(pat, blob):
            score += w
    for key in _DEPTH_FIELDS:
        val = str(ref.get(key) or "").strip()
        if len(val) > 24 and not _SHALLOW_PATTERNS.match(val):
            score += 0.08
    return round(min(1.0, score), 4)


def paper_contributes_insight(ref: Dict[str, Any], topic: str) -> bool:
    """Paper must contribute methodology, deployment, robustness, or benchmark insight."""
    blob = _text_blob(ref)
    tl = (topic or "").lower()
    insight_markers = (
        r"\b(method|architecture|pipeline|optimization|loss)\b",
        r"\b(deploy|edge|latency|throughput|hardware|inference|quantiz)\b",
        r"\b(robust|ood|adversarial|calibrat|uncertain)\b",
        r"\b(benchmark|dataset|metric|baseline|ablation|protocol)\b",
    )
    if not any(re.search(m, blob) for m in insight_markers):
        return False
    align = len(_tokens(topic).intersection(_tokens(blob))) / max(len(_tokens(topic)), 1)
    return align >= 0.08 or float(ref.get("ontology_alignment_score", 0) or 0) >= 0.45


def _tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z]{4,}", (text or "").lower()))


def enrich_reference_depth_fields(ref: Dict[str, Any], topic: str) -> Dict[str, Any]:
    """Attach structured depth placeholders derived from abstract (deterministic extractive)."""
    out = dict(ref)
    abstract = str(ref.get("abstract") or ref.get("summary") or "").strip()
    if not abstract or len(abstract) < 50:
        out.setdefault("literature_depth_status", "metadata_only")
        return out
    out["literature_depth_status"] = "abstract_present"
    out["scientific_objective"] = out.get("scientific_objective") or _extract_objective(abstract, topic)
    arch = out.get("architecture_reasoning") or out.get("methodology_depth")
    out["architecture_reasoning"] = arch or _extract_methodology(abstract)
    out["optimization_strategy"] = out.get("optimization_strategy") or _extract_optimization(abstract)
    out["representation_learning"] = out.get("representation_learning") or _extract_representation(abstract)
    bench = out.get("benchmark_protocol") or out.get("benchmark_structure")
    out["benchmark_protocol"] = bench or _extract_benchmarks(abstract)
    out["evaluation_methodology"] = out.get("evaluation_methodology") or _extract_evaluation_methodology(abstract)
    out["deployment_context"] = out.get("deployment_context") or _extract_deployment(abstract)
    out["hardware_constraints"] = out.get("hardware_constraints") or _extract_hardware_constraints(abstract)
    out["strengths"] = out.get("strengths") or _extract_strengths(abstract)
    out["limitations"] = out.get("limitations") or _extract_limitations(abstract)
    out["failure_modes"] = out.get("failure_modes") or _extract_failure_modes(abstract)
    out["computational_tradeoffs"] = out.get("computational_tradeoffs") or _extract_compute_tradeoffs(abstract)
    out["robustness_characteristics"] = out.get("robustness_characteristics") or _extract_robustness(abstract)
    out["calibration_characteristics"] = out.get("calibration_characteristics") or _extract_calibration(abstract)
    rel = out.get("scientific_relevance") or out.get("research_relevance")
    out["scientific_relevance"] = rel or _extract_relevance(abstract, topic)
    out["remaining_research_gap"] = out.get("remaining_research_gap") or _extract_research_gap(abstract, topic)
    out["operational_survivability"] = out.get("operational_survivability") or _extract_operational_survivability(abstract)
    out["scalability_characteristics"] = out.get("scalability_characteristics") or _extract_scalability(abstract)
    out["literature_depth_score"] = score_paper_depth(out)
    return out


def _extract_objective(text: str, topic: str) -> str:
    s = text[:400].strip()
    return f"Operational focus aligned to mission '{topic[:80]}': {s[:220]}..."


def _extract_methodology(text: str) -> str:
    for pat in (
        r"(we propose[^.]+\.)",
        r"(our (?:method|approach|framework|model)[^.]+\.)",
        r"(using ([^.]+(?:network|model|architecture)[^.]*)\.)",
    ):
        m = re.search(pat, text, re.I)
        if m:
            return m.group(1)[:280]
    return "Architecture/pipeline details require full-text verification from abstract signals."


def _extract_evaluation_methodology(text: str) -> str:
    m = re.search(
        r"((?:cross[- ]?validation|holdout|train/test|ablation|statistical|bootstrap|reader study)[^.]{8,120}\.)",
        text,
        re.I,
    )
    return m.group(1)[:260] if m else "Evaluation methodology (splits, testing) not explicit in abstract."


def _extract_hardware_constraints(text: str) -> str:
    m = re.search(
        r"((?:gpu|tpu|fpga|edge device|embedded|memory|vram|latency|throughput)[^.]{8,100}\.)",
        text,
        re.I,
    )
    return m.group(1)[:240] if m else "Hardware constraints not explicit in abstract."


def _extract_calibration(text: str) -> str:
    m = re.search(r"((?:calibrat|ece|brier|reliability|uncertain)[^.]{8,120}\.)", text, re.I)
    return m.group(1)[:240] if m else "Calibration characteristics not explicit in abstract."


def _extract_benchmarks(text: str) -> str:
    m = re.search(
        r"((?:dataset|benchmark|metric|accuracy|f1|map|auc|rmse)[^.]{10,120}\.)",
        text,
        re.I,
    )
    return m.group(1)[:280] if m else "Benchmark/dataset signals not explicit in abstract."


def _extract_deployment(text: str) -> str:
    m = re.search(r"((?:edge|cloud|real[- ]?time|latency|embedded|on-device)[^.]{8,100}\.)", text, re.I)
    return m.group(1)[:240] if m else "Deployment context not explicit; assume lab-scale unless stated."


def _extract_strengths(text: str) -> str:
    m = re.search(r"((?:outperform|state-of-the-art|robust|efficient|accurate)[^.]{8,120}\.)", text, re.I)
    return m.group(1)[:240] if m else "Strengths inferred from reported comparative claims in abstract."


def _extract_limitations(text: str) -> str:
    m = re.search(r"((?:limitation|however|future work|constraint)[^.]{8,140}\.)", text, re.I)
    return m.group(1)[:260] if m else "Limitations not explicitly stated in abstract."


def _extract_relevance(text: str, topic: str) -> str:
    return (
        f"Contributes evidence to mission ontology for '{topic[:90]}'; "
        f"benchmark/deployment alignment must be verified against locked ontology."
    )


def _extract_research_gap(text: str, topic: str) -> str:
    m = re.search(r"((?:future work|open problem|remain(?:s|ing)|gap|unsolved)[^.]{8,140}\.)", text, re.I)
    if m:
        return m.group(1)[:280]
    return (
        f"Remaining gap for '{topic[:70]}': full-text needed for OOD, calibration, and deployment transfer claims."
    )


def _extract_operational_survivability(text: str) -> str:
    m = re.search(
        r"((?:real[- ]?time|latency|edge|on-device|fault|degrad|sensor|operational)[^.]{8,120}\.)",
        text,
        re.I,
    )
    return m.group(1)[:260] if m else "Operational survivability under stress not explicit in abstract."


def _extract_scalability(text: str) -> str:
    m = re.search(r"((?:scalab|throughput|distributed|federated|large[- ]?scale)[^.]{8,120}\.)", text, re.I)
    return m.group(1)[:260] if m else "Scalability characteristics require systems-level validation beyond abstract."


def _extract_optimization(text: str) -> str:
    m = re.search(r"((?:optimiz|loss|learning rate|adam|sgd|scheduler)[^.]{8,120}\.)", text, re.I)
    return m.group(1)[:260] if m else "Optimization strategy not explicit in abstract."


def _extract_representation(text: str) -> str:
    m = re.search(r"((?:feature|embedding|representation|encoder|backbone)[^.]{8,120}\.)", text, re.I)
    return m.group(1)[:260] if m else "Representation learning logic not explicit in abstract."


def _extract_failure_modes(text: str) -> str:
    m = re.search(r"((?:fail|collapse|degrad|breakdown|instab)[^.]{8,120}\.)", text, re.I)
    return m.group(1)[:240] if m else "Failure modes not explicitly stated."


def _extract_compute_tradeoffs(text: str) -> str:
    m = re.search(r"((?:comput|latency|memory|flops|throughput|efficient)[^.]{8,120}\.)", text, re.I)
    return m.group(1)[:240] if m else "Computational tradeoffs require full-text verification."


def _extract_robustness(text: str) -> str:
    m = re.search(r"((?:robust|ood|adversarial|noise|shift|calibrat)[^.]{8,120}\.)", text, re.I)
    return m.group(1)[:240] if m else "Robustness characteristics not explicit in abstract."


def filter_shallow_and_noncontributing(
    refs: List[Dict[str, Any]],
    topic: str,
    *,
    min_depth: Optional[float] = None,
) -> Tuple[List[Dict[str, Any]], List[str]]:
    if not deep_literature_enabled():
        return list(refs or []), []
    threshold = min_depth if min_depth is not None else float(
        os.getenv("ORION_LIT_MIN_DEPTH_SCORE", "0.22")
    )
    kept: List[Dict[str, Any]] = []
    dropped: List[str] = []
    for ref in refs or []:
        enriched = enrich_reference_depth_fields(dict(ref), topic)
        depth = float(enriched.get("literature_depth_score", 0) or 0)
        if depth < threshold and enriched.get("literature_depth_status") != "metadata_only":
            if depth < threshold * 0.85:
                dropped.append(f"shallow_depth:{str(ref.get('title', ''))[:60]}")
                continue
        if not paper_contributes_insight(enriched, topic):
            dropped.append(f"no_insight:{str(ref.get('title', ''))[:60]}")
            continue
        kept.append(enriched)
    return kept, dropped


def validate_literature_corpus_depth(refs: List[Dict[str, Any]], topic: str) -> Dict[str, Any]:
    violations: List[str] = []
    if not refs:
        violations.append("literature_corpus_empty")
    shallow = 0
    for ref in refs or []:
        d = score_paper_depth(ref)
        if d < 0.2:
            shallow += 1
    if refs and shallow / max(len(refs), 1) > 0.65:
        violations.append(f"literature_shallow_corpus:{shallow}/{len(refs)}")
    return {
        "passed": not violations,
        "violations": violations,
        "mean_depth": round(
            sum(score_paper_depth(r) for r in refs) / max(len(refs), 1), 4
        )
        if refs
        else 0.0,
    }
