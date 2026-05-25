"""
ORION X — Absolute Final Enterprise-Grade Core Refactor.
Orchestration-governance hub: fixes embedding-driven collapse by validator-first enforcement
across ontology lock, literature, clustering, methodology, benchmarks, deployment, and reports.
"""

from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional, Tuple

# Section 15 — final enterprise priority
ENTERPRISE_FINAL_PRIORITY: Tuple[str, ...] = (
    "mission_ontology",
    "methodology_lineage",
    "benchmark_lineage",
    "modality_lineage",
    "deployment_realism",
    "literature_credibility",
    "methodology_realism",
    "robustness_science",
    "operational_realism",
    "reproducibility",
    "semantic_similarity",
)

ENTERPRISE_LITERATURE_PRIORITY: Tuple[str, ...] = (
    "ontology_lineage",
    "methodology_lineage",
    "benchmark_lineage",
    "deployment_realism",
    "operational_similarity",
    "modality_similarity",
    "semantic_similarity",
)

_ORCHESTRATION_COLLAPSE_MARKERS = re.compile(
    r"\b(smart\s+systems?|general(?:ized)?\s+ai|embedding[- ]?driven|semantic\s+neighbor|"
    r"qipsr_embedding|latent[- ]?vector\s+cluster|template\s+recycl)\b",
    re.I,
)

_BENCHMARK_LEAK = re.compile(
    r"\b(bm25|dpr|bleu|rouge|recall@k|mrr@|ndcg@|dense\s+passage|reranker)\b",
    re.I,
)

_FORECAST_LEAK = re.compile(
    r"\b(era5|rolling[- ]?origin|persistence\s+baseline|diebold[- ]?mariano)\b",
    re.I,
)

_RL_LEAK = re.compile(r"\b(ppo|sac|td3|maddpg|multi[- ]?agent\s+rl)\b", re.I)

_DEPLOYMENT_VAGUE = re.compile(
    r"\b(real[- ]?time|edge\s+deploy|low\s+latency)\b",
    re.I,
)

_DEPLOYMENT_METRICS = re.compile(
    r"\b(p50|p95|fps|throughput|memory\s+footprint|quantization|int8|fp16|tops|watt)\b",
    re.I,
)


def enterprise_core_enabled() -> bool:
    val = os.getenv("ORION_X_ENTERPRISE_CORE", "").strip().lower()
    if val in {"0", "false", "no", "off"}:
        return False
    if val in {"1", "true", "yes", "on"}:
        return True
    try:
        from config.orion_x_production_stabilization import production_stabilization_enabled

        return production_stabilization_enabled()
    except ImportError:
        return True


def enterprise_binding_block(topic: str = "") -> str:
    if not enterprise_core_enabled():
        return ""
    anchor = (topic or "[unspecified]").strip()[:800]
    lit_p = " > ".join(ENTERPRISE_LITERATURE_PRIORITY)
    fin_p = " > ".join(ENTERPRISE_FINAL_PRIORITY)
    try:
        from config.orion_x_master_orchestration import orion_x_master_binding_block

        master = orion_x_master_binding_block(topic, compact=True)
    except ImportError:
        master = ""
    return f"""
[ORION X — ENTERPRISE CORE (ORCHESTRATION-GOVERNANCE STABILIZATION)]
ROOT FIX: Stop orchestration-governance collapse — NOT embedding-driven routing, NOT semantic-neighbor expansion,
NOT universal benchmark templates, NOT shallow literature, NOT latent cluster labels, NOT generic methodology scaffolds.

IMMUTABLE ONTOLOGY LOCK before retrieval/clustering/synthesis. On drift: halt, rollback retrieval, purge nodes, regenerate graph.
LITERATURE: ontology-native governance only; semantic similarity LAST. Every paper: methodology OR deployment OR robustness OR benchmark insight.
CLUSTERS: human-readable [Operational Objective] + [Methodology] + [Scientific Function] — NO embedding/buzzword labels.
METHODOLOGY: 10-step publication-grade systems blueprint (NOT collect/train/deploy).
BENCHMARK FIREWALL: mission-native metrics only. FORECAST/RL only if mission-central.
DEPLOYMENT: hardware, latency p50/p95, throughput, memory, compute, power — no fake real-time claims.
REPORT: IEEE/Nature tone; unique sections; end with # REFERENCES (ranked corpus only).

MISSION: {anchor}
LITERATURE PRIORITY: {lit_p}
FINAL PRIORITY: {fin_p}
{master}
""".strip()


def detect_orchestration_collapse(text: str) -> List[str]:
    violations: List[str] = []
    if _ORCHESTRATION_COLLAPSE_MARKERS.search(text or ""):
        violations.append("orchestration_collapse:embedding_or_buzzword_language")
    return violations


def detect_benchmark_plan_leak(plan: str, ontology_lock: Optional[Dict[str, Any]]) -> List[str]:
    if not plan:
        return []
    mission = (ontology_lock or {}).get("mission_ontology") or {}
    violations: List[str] = []
    if _BENCHMARK_LEAK.search(plan) and not mission.get("retrieval_mission"):
        violations.append("benchmark_firewall:retrieval_metrics_in_non_retrieval_mission")
    if _FORECAST_LEAK.search(plan) and not mission.get("forecasting"):
        violations.append("forecast_leakage:forecast_template_in_non_forecast_mission")
    if _RL_LEAK.search(plan) and not mission.get("reinforcement_learning"):
        violations.append("rl_leakage:rl_formalism_without_rl_mission")
    return violations


def detect_deployment_unrealism(plan: str, report: str = "") -> List[str]:
    blob = f"{plan}\n{report}"
    if not _DEPLOYMENT_VAGUE.search(blob):
        return []
    if _DEPLOYMENT_METRICS.search(blob):
        return []
    if len(blob) < 200:
        return []
    return ["deployment_realism:vague_realtime_without_measurable_targets"]


def run_enterprise_orchestration_audit(
    *,
    topic: str = "",
    plan: str = "",
    gap_text: str = "",
    report_text: str = "",
    literature_summary: str = "",
    cluster_labels: Optional[List[str]] = None,
    ontology_lock: Optional[Dict[str, Any]] = None,
    ranked_refs: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Unified enterprise audit — orchestration governance over all subsystems."""
    violations: List[str] = []
    blob = "\n".join([plan, gap_text, report_text, literature_summary])
    violations.extend(detect_orchestration_collapse(blob))
    violations.extend(detect_benchmark_plan_leak(plan, ontology_lock))
    violations.extend(detect_deployment_unrealism(plan, report_text))

    if not ontology_lock or not ontology_lock.get("registry_key"):
        violations.append("ontology_lock:missing_registry_key")

    try:
        from config.orion_x_production_stabilization import run_production_stabilization_audit

        prod = run_production_stabilization_audit(
            topic=topic,
            plan=plan,
            gap_text=gap_text,
            report_text=report_text,
            cluster_labels=cluster_labels,
            ontology_lock=ontology_lock,
            ranked_refs=ranked_refs,
        )
        violations.extend(prod.get("violations") or [])
    except ImportError:
        pass

    try:
        from integrations.literature.deep_literature_intelligence import (
            validate_literature_corpus_depth,
        )

        depth = validate_literature_corpus_depth(list(ranked_refs or []), topic)
        violations.extend(depth.get("violations") or [])
    except ImportError:
        pass

    for lbl in cluster_labels or []:
        try:
            from config.orion_x_master_orchestration import is_forbidden_cluster_label

            if is_forbidden_cluster_label(lbl):
                violations.append(f"cluster_forbidden:{lbl[:48]}")
        except ImportError:
            pass

    critical_prefixes = (
        "ontology_lock",
        "benchmark_firewall",
        "forecast_leakage",
        "rl_leakage",
        "literature_corpus_empty",
        "literature_shallow",
        "report_missing_references",
        "cluster_forbidden",
        "orchestration_collapse",
    )
    critical = [v for v in violations if any(v.startswith(p) for p in critical_prefixes)]
    halt = bool(critical) and enterprise_core_enabled()
    if halt and os.getenv("ORION_HALT_ON_ORCHESTRATION_FAILURE", "true").strip().lower() not in {
        "1",
        "true",
        "yes",
        "on",
    }:
        halt = False
    return {
        "enabled": enterprise_core_enabled(),
        "passed": not violations,
        "violations": violations[:40],
        "critical_violations": critical[:20],
        "halt_recommended": halt,
        "final_priority": list(ENTERPRISE_FINAL_PRIORITY),
        "literature_priority": list(ENTERPRISE_LITERATURE_PRIORITY),
        "engine": "orion_x_enterprise_core",
    }


def orchestration_constraint_prefix(audit: Dict[str, Any]) -> str:
    if not audit or audit.get("passed", True):
        return ""
    fails = audit.get("critical_violations") or audit.get("violations") or []
    return (
        "[ORION X ENTERPRISE — ORCHESTRATION GOVERNANCE ACTIVE]\n"
        f"Violations: {', '.join(str(x) for x in fails[:10])}\n"
        "Regenerate using ontology-native reasoning only. Semantic similarity is LAST priority.\n"
        "Remove contaminated literature, purge invalid benchmarks, fix cluster labels, add deployment metrics.\n\n"
    )
