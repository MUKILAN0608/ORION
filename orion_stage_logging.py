"""
Structured per-stage logging for ORION vNext (12-step pipeline).

Enable: ORION_VNEXT_DETAILED_STAGE_LOGS=true (default on)
View:   docker logs -f orion-backend 2>&1 | grep -E 'ORION STAGE|ORION SUB'
"""

from __future__ import annotations

import logging
import os
import time
from typing import Any, Dict, Optional

_LOG = logging.getLogger("orion.vnext.stages")

STAGE_CATALOG: Dict[int, Dict[str, str]] = {
    1: {
        "key": "mission_and_routing",
        "title": "Mission & ontology routing",
        "purpose": "Lock mission ontology, benchmark lineage, domain agents, immutable execution graph.",
    },
    2: {
        "key": "memory_web_quantum",
        "title": "Memory, literature retrieval & QIPSR",
        "purpose": "Retrieve papers, stabilize corpus, ontology-native clusters, semantic session analysis.",
    },
    3: {
        "key": "core_semantic_graph_agents",
        "title": "Core / semantic / graph intelligence",
        "purpose": "Web signals, citation trends, semantic alignment (compressed or specialist agents).",
    },
    4: {
        "key": "goal_and_literature",
        "title": "Goal & literature synthesis",
        "purpose": "Research goal understanding and literature digest for gap/novelty (pipeline reuse when enabled).",
    },
    5: {
        "key": "gap_and_novelty",
        "title": "Gap analysis & novelty",
        "purpose": "Scientific gap dossier, novelty assessment, ontology-native methodology context.",
    },
    6: {
        "key": "domain_experts",
        "title": "Domain expert briefs",
        "purpose": "Routed domain specialists produce mission-aligned expert summaries.",
    },
    7: {
        "key": "fusion_and_hypotheses",
        "title": "Fusion & hypotheses",
        "purpose": "Interdisciplinary fusion and testable hypothesis generation.",
    },
    8: {
        "key": "plan_evaluate_reflect",
        "title": "Plan, evaluate & reflect",
        "purpose": "Mission-native methodology plan, evaluation metrics, reflection loop.",
    },
    9: {
        "key": "integrity_and_hallucination",
        "title": "Integrity & hallucination checks",
        "purpose": "Research integrity, hallucination prevention, scientific council (or power-mode skip).",
    },
    10: {
        "key": "report_and_governor",
        "title": "Report generation & governor",
        "purpose": "Final scientific report, benchmark-native governor, validator-first gates.",
    },
    11: {
        "key": "publication_agents",
        "title": "Publication readiness",
        "purpose": "Publication / impact / scopus agents (optional in power execution).",
    },
    12: {
        "key": "memory_store",
        "title": "Memory store & finalize",
        "purpose": "Persist research cycle to memory tiers; attach profiling and API payload.",
    },
}


def detailed_stage_logs_enabled() -> bool:
    val = os.getenv("ORION_VNEXT_DETAILED_STAGE_LOGS", "true").strip().lower()
    return val not in {"0", "false", "no", "off"}


def _banner(char: str = "=", width: int = 78) -> str:
    return char * width


def log_pipeline_banner(topic: str, *, agent_mode: str = "", profile: str = "") -> None:
    if not detailed_stage_logs_enabled():
        return
    _LOG.info(_banner())
    _LOG.info("[ORION PIPELINE] START — 12-stage vNext scientific orchestration")
    _LOG.info("[ORION PIPELINE] topic=%s", (topic or "")[:200])
    if agent_mode:
        _LOG.info("[ORION PIPELINE] agent_mode=%s profile=%s", agent_mode, profile or "default")
    _LOG.info(_banner())


def log_pipeline_complete(
    *,
    total_sec: float,
    stage_seconds: Optional[Dict[str, Any]] = None,
    warnings_count: int = 0,
    ranked_refs: int = 0,
) -> None:
    if not detailed_stage_logs_enabled():
        return
    _LOG.info(_banner())
    _LOG.info("[ORION PIPELINE] COMPLETE total=%.2fs ranked_refs=%d warnings=%d", total_sec, ranked_refs, warnings_count)
    if stage_seconds:
        for name, sec in sorted(stage_seconds.items(), key=lambda kv: (-float(kv[1] or 0), str(kv[0]))):
            if name == "total":
                continue
            _LOG.info("[ORION PIPELINE]   stage %-28s %.2fs", name, float(sec or 0))
    _LOG.info(_banner())


def stage_start(step_no: int, name: Optional[str] = None, **details: Any) -> float:
    """Log stage START; returns monotonic clock for duration."""
    started = time.perf_counter()
    if not detailed_stage_logs_enabled():
        return started
    meta = STAGE_CATALOG.get(step_no, {})
    key = name or meta.get("key", "unknown")
    title = meta.get("title", key.replace("_", " ").title())
    purpose = meta.get("purpose", "")
    _LOG.info(_banner("-"))
    _LOG.info(
        "[ORION STAGE %02d/12] %s — START",
        step_no,
        key.upper(),
    )
    _LOG.info("[ORION STAGE %02d] title: %s", step_no, title)
    if purpose:
        _LOG.info("[ORION STAGE %02d] purpose: %s", step_no, purpose)
    for k, v in details.items():
        if v is not None and str(v) != "":
            _LOG.info("[ORION STAGE %02d] %s=%s", step_no, k, v)
    return started


def stage_sub(step_no: int, sub_name: str, **details: Any) -> None:
    """Log a substage milestone within the current step."""
    if not detailed_stage_logs_enabled():
        return
    parts = [f"[ORION SUB {step_no:02d}] {sub_name}"]
    if details:
        detail_str = " | ".join(f"{k}={v}" for k, v in details.items() if v is not None)
        if detail_str:
            parts.append(detail_str)
    _LOG.info(" ".join(parts))


def stage_end(
    step_no: int,
    name: str,
    started: float,
    *,
    profile: Optional[Dict[str, Any]] = None,
    **metrics: Any,
) -> float:
    """Log stage DONE; update profile stage_seconds; return elapsed seconds."""
    elapsed = time.perf_counter() - started
    if profile is not None:
        profile["stage_seconds"] = profile.get("stage_seconds") or {}
        profile["stage_seconds"][name] = round(elapsed, 4)
    if not detailed_stage_logs_enabled():
        logging.getLogger("orion.vnext").info(
            "[STEP %02d] %s completed in %.2fs", step_no, name, elapsed
        )
        return elapsed
    _LOG.info(
        "[ORION STAGE %02d/12] %s — DONE (%.2fs)",
        step_no,
        name.upper(),
        elapsed,
    )
    for k, v in metrics.items():
        if v is not None:
            _LOG.info("[ORION STAGE %02d] result %s=%s", step_no, k, v)
    _LOG.info(_banner("-"))
    logging.getLogger("orion.vnext").info(
        "[STEP %02d] %s completed in %.2fs", step_no, name, elapsed
    )
    return elapsed
