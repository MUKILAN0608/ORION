"""Central performance profile for ORION vNext (env-driven)."""

from __future__ import annotations

import os


def _env_bool(name: str, default: str = "false") -> bool:
    return os.getenv(name, default).strip().lower() in {"1", "true", "yes", "on"}


def pipeline_fast_mode() -> bool:
    return _env_bool("ORION_FAST_MODE", "false")


def pipeline_skip_expansion() -> bool:
    if not pipeline_fast_mode():
        return False
    return _env_bool("ORION_FAST_SKIP_EXPANSION", "true")


def pipeline_skip_swarm() -> bool:
    if not pipeline_fast_mode():
        return False
    return _env_bool("ORION_FAST_SKIP_SWARM", "true")


def pipeline_skip_hgfc() -> bool:
    if not pipeline_fast_mode():
        return False
    return _env_bool("ORION_FAST_SKIP_HGFC", "true")


def pipeline_skip_mission_layers() -> bool:
    """Skip heavy SaaS / universal stabilization on ontology lock."""
    if not pipeline_fast_mode():
        return False
    return _env_bool("ORION_FAST_SKIP_MISSION_LAYERS", "true")


def pipeline_skip_second_memory() -> bool:
    if not pipeline_fast_mode():
        return False
    return _env_bool("ORION_FAST_SKIP_SECOND_MEMORY", "true")


def pipeline_skip_methodology_qipsr() -> bool:
    if not pipeline_fast_mode():
        return False
    return _env_bool("ORION_FAST_SKIP_METHODOLOGY_QIPSR", "false")


def literature_bundle_k() -> int:
    if pipeline_fast_mode():
        return int(os.getenv("ORION_VNEXT_LITERATURE_BUNDLE_K_FAST", "36"))
    return int(os.getenv("ORION_VNEXT_LITERATURE_BUNDLE_K", "80"))


def semantic_scholar_bundle_target() -> int:
    if pipeline_fast_mode():
        return int(os.getenv("ORION_SS_BUNDLE_TARGET_FAST", "36"))
    return int(os.getenv("ORION_SS_BUNDLE_TARGET", "70"))


def literature_summary_cap() -> int:
    if pipeline_fast_mode():
        return int(os.getenv("ORION_LITERATURE_SUMMARY_MAX_FAST", "10"))
    return int(os.getenv("ORION_LITERATURE_SUMMARY_MAX", "15"))


def memory_retrieve_top_k() -> int:
    if pipeline_fast_mode():
        return int(os.getenv("ORION_MEMORY_RETRIEVE_TOP_K_FAST", "2"))
    return int(os.getenv("ORION_MEMORY_RETRIEVE_TOP_K", "4"))
