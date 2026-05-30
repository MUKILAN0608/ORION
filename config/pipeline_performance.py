"""
ORION vNext performance profiles.

ORION_POWER_EXECUTION (recommended): full scientific/governance power with only
redundant layers removed (expansion, swarm, second memory pass). Faster than
legacy full pipeline, same ontology/methodology/literature/cluster quality.

ORION_FAST_MODE + ORION_PERF_LITE: maximum speed; may skip mission layers / QIPSR stub.
"""

from __future__ import annotations

import os
from typing import Dict


def _env_bool(name: str, default: str = "false") -> bool:
    return os.getenv(name, default).strip().lower() in {"1", "true", "yes", "on"}


def pipeline_power_execution() -> bool:
    """Power + efficient: keep governance/methodology/clusters; skip optional infra only."""
    return _env_bool("ORION_POWER_EXECUTION", "false")


def pipeline_fast_mode() -> bool:
    return _env_bool("ORION_FAST_MODE", "false")


def pipeline_perf_lite() -> bool:
    if pipeline_power_execution():
        return True
    if pipeline_fast_mode():
        return True
    return _env_bool("ORION_PERF_LITE", "false")


def _perf_on() -> bool:
    return pipeline_fast_mode() or pipeline_perf_lite() or pipeline_power_execution()


def _aggressive_fast() -> bool:
    """True only when fast mode without power execution (may weaken core)."""
    return _perf_on() and not pipeline_power_execution()


def pipeline_skip_expansion() -> bool:
    if _env_bool("ORION_SKIP_EXPANSION_ON_VNEXT", "false"):
        return True
    if pipeline_power_execution():
        return _env_bool("ORION_POWER_SKIP_EXPANSION", "true")
    if not _perf_on():
        return False
    return _env_bool("ORION_FAST_SKIP_EXPANSION", "true")


def pipeline_skip_swarm() -> bool:
    if _env_bool("ORION_SKIP_SWARM_ON_VNEXT", "false"):
        return True
    if pipeline_power_execution():
        return _env_bool("ORION_POWER_SKIP_SWARM", "true")
    if not _perf_on():
        return False
    return _env_bool("ORION_FAST_SKIP_SWARM", "true")


def pipeline_skip_hgfc() -> bool:
    if pipeline_power_execution():
        return _env_bool("ORION_POWER_SKIP_HGFC", "true")
    if not _perf_on():
        return False
    return _env_bool("ORION_FAST_SKIP_HGFC", "true")


def pipeline_skip_mission_layers() -> bool:
    if pipeline_power_execution():
        return False
    if _env_bool("ORION_SKIP_SAAS_UNIVERSAL_LAYERS", "false"):
        return True
    if not _perf_on():
        return False
    return _env_bool("ORION_FAST_SKIP_MISSION_LAYERS", "true")


def pipeline_skip_second_memory() -> bool:
    if pipeline_power_execution():
        return _env_bool("ORION_POWER_SKIP_SECOND_MEMORY", "true")
    if _env_bool("ORION_SKIP_SECOND_MEMORY", "false"):
        return True
    if not _perf_on():
        return False
    return _env_bool("ORION_FAST_SKIP_SECOND_MEMORY", "true")


def pipeline_skip_methodology_qipsr() -> bool:
    if pipeline_power_execution():
        return False
    if not _perf_on():
        return False
    return _env_bool("ORION_FAST_SKIP_METHODOLOGY_QIPSR", "false")


def pipeline_skip_qipsr_preload() -> bool:
    if pipeline_power_execution():
        return False
    if _env_bool("ORION_SKIP_QIPSR_PRELOAD", "false"):
        return True
    if not _perf_on():
        return False
    return _env_bool("ORION_FAST_SKIP_QIPSR_PRELOAD", "true")


def pipeline_skip_qipsr_prime() -> bool:
    if pipeline_power_execution():
        return False
    if _env_bool("ORION_SKIP_QIPSR_PRIME", "false"):
        return True
    if not _perf_on():
        return False
    return _env_bool("ORION_FAST_SKIP_QIPSR_PRIME", "true")


def pipeline_skip_mid_governance_audits() -> bool:
    if pipeline_power_execution():
        return False
    if _env_bool("ORION_SKIP_MID_GOVERNANCE_AUDITS", "false"):
        return True
    if not _aggressive_fast():
        return False
    return _env_bool("ORION_FAST_SKIP_MID_GOVERNANCE_AUDITS", "true")


def pipeline_literature_minimal_providers() -> bool:
    if pipeline_power_execution():
        return _env_bool("ORION_POWER_LITERATURE_MINIMAL", "false")
    if _env_bool("ORION_LITERATURE_MINIMAL_PROVIDERS", "false"):
        return True
    if not _aggressive_fast():
        return False
    return _env_bool("ORION_FAST_LITERATURE_MINIMAL", "true")


def pipeline_literature_balanced_providers() -> bool:
    """Optional provider subset mode; default power execution should still query all configured sources."""
    if pipeline_literature_minimal_providers():
        return False
    return _env_bool("ORION_POWER_LITERATURE_BALANCED", "false")


def pipeline_skip_duplicate_lit_stabilize() -> bool:
    if pipeline_power_execution():
        return _env_bool("ORION_POWER_SKIP_DUPLICATE_LIT_STABILIZE", "true")
    if not _perf_on():
        return False
    return _env_bool("ORION_FAST_SKIP_DUPLICATE_LIT_STABILIZE", "true")


def pipeline_parallel_qipsr_and_literature() -> bool:
    return pipeline_power_execution() or _env_bool("ORION_PARALLEL_QIPSR_LITERATURE", "true")


def pipeline_reuse_step2_literature() -> bool:
    """Step 4 must not re-fetch papers or call Gemini again (biggest wall-time saver)."""
    off = os.getenv("ORION_REUSE_PIPELINE_LITERATURE", "").strip().lower()
    if off in {"0", "false", "no", "off"}:
        return False
    if pipeline_power_execution():
        return _env_bool("ORION_POWER_REUSE_LITERATURE", "true")
    return _env_bool("ORION_REUSE_PIPELINE_LITERATURE", "true")


def pipeline_compress_step3_agents() -> bool:
    """Skip redundant semantic/graph/debate agent Gemini rounds in step 3."""
    if pipeline_power_execution():
        return _env_bool("ORION_POWER_COMPRESS_STEP3", "true")
    return _env_bool("ORION_COMPRESS_STEP3", "false")


def pipeline_skip_step9_integrity_swarm() -> bool:
    if pipeline_power_execution():
        return _env_bool("ORION_POWER_SKIP_INTEGRITY_SWARM", "true")
    return False


def pipeline_skip_step11_publication_agents() -> bool:
    if pipeline_power_execution():
        return _env_bool("ORION_POWER_SKIP_PUBLICATION_AGENTS", "true")
    return False


def pipeline_max_domain_experts() -> int:
    if pipeline_power_execution():
        return int(os.getenv("ORION_POWER_MAX_DOMAIN_EXPERTS", "4"))
    return int(os.getenv("ORION_MAX_DOMAIN_EXPERTS", "10"))


def pipeline_agent_timeout_sec() -> float:
    if pipeline_power_execution():
        return float(os.getenv("ORION_POWER_AGENT_TIMEOUT_SEC", "50"))
    return float(os.getenv("ORION_AGENT_TIMEOUT_SEC", "90"))


def literature_bundle_k() -> int:
    if pipeline_power_execution():
        return int(os.getenv("ORION_POWER_LITERATURE_BUNDLE_K", "55"))
    if _aggressive_fast():
        return int(os.getenv("ORION_VNEXT_LITERATURE_BUNDLE_K_FAST", "32"))
    if _perf_on():
        return int(os.getenv("ORION_VNEXT_LITERATURE_BUNDLE_K_FAST", "36"))
    return int(os.getenv("ORION_VNEXT_LITERATURE_BUNDLE_K", "80"))


def semantic_scholar_bundle_target() -> int:
    if pipeline_power_execution():
        return int(os.getenv("ORION_POWER_SS_BUNDLE_TARGET", "42"))
    if _aggressive_fast():
        return int(os.getenv("ORION_SS_BUNDLE_TARGET_FAST", "32"))
    if _perf_on():
        return int(os.getenv("ORION_SS_BUNDLE_TARGET_FAST", "36"))
    return int(os.getenv("ORION_SS_BUNDLE_TARGET", "70"))


def pipeline_skip_paginated_ss_bundle() -> bool:
    """Avoid multi-page SS client when orchestrator already fetches SS (saves 10–20s)."""
    if _env_bool("ORION_SKIP_PAGINATED_SS_BUNDLE", "false"):
        return True
    if pipeline_power_execution():
        return _env_bool("ORION_POWER_SKIP_PAGINATED_SS", "true")
    if _perf_on():
        return _env_bool("ORION_PERF_SKIP_PAGINATED_SS", "true")
    return False


def semantic_scholar_max_pages() -> int:
    if pipeline_power_execution():
        return max(1, min(int(os.getenv("ORION_POWER_S2_MAX_PAGES", "2")), 8))
    if _perf_on():
        return max(1, min(int(os.getenv("ORION_S2_MAX_PAGES", "2")), 8))
    return max(1, min(int(os.getenv("ORION_S2_MAX_PAGES", "4")), 12))


def semantic_scholar_page_gap_seconds() -> float:
    if pipeline_power_execution():
        return max(0.0, float(os.getenv("ORION_POWER_S2_PAGE_GAP_SECONDS", "0.15")))
    if _perf_on():
        return max(0.0, float(os.getenv("ORION_S2_PAGE_GAP_SECONDS", "0.25")))
    return max(0.0, float(os.getenv("ORION_S2_PAGE_GAP_SECONDS", "0.6")))


def literature_orchestrator_caps(max_results: int) -> Dict[str, int]:
    """Provider fetch caps for retrieve_evidence_bundle (parallel tier)."""
    k = max(8, int(max_results))
    if pipeline_power_execution():
        return {
            "openalex": int(os.getenv("ORION_POWER_OA_CAP", str(min(k + 8, 28)))),
            "arxiv": int(os.getenv("ORION_POWER_ARXIV_CAP", str(min(k + 4, 18)))),
            "semantic_scholar": int(os.getenv("ORION_POWER_SS_ORCH_CAP", str(min(k + 4, 20)))),
        }
    if _perf_on():
        return {
            "openalex": min(k + 12, 36),
            "arxiv": min(k + 6, 22),
            "semantic_scholar": min(k + 6, 22),
        }
    return {
        "openalex": max(12, min(k + 20, 50)),
        "arxiv": max(6, min(k + 8, 25)),
        "semantic_scholar": max(8, min(k + 10, 25)),
    }


def pipeline_methodology_ref_cap() -> int:
    """Cap the expensive literature methodology clustering pass."""
    if pipeline_power_execution():
        return int(os.getenv("ORION_POWER_METHODOLOGY_REF_CAP", "36"))
    if _perf_on():
        return int(os.getenv("ORION_METHODOLOGY_REF_CAP_FAST", "16"))
    return int(os.getenv("ORION_METHODOLOGY_REF_CAP", "48"))


def pipeline_literature_intelligence_ref_cap() -> int:
    """Cap evidence-intelligence synthesis to the strongest ranked references."""
    if pipeline_power_execution():
        return int(os.getenv("ORION_POWER_LITERATURE_INTELLIGENCE_REF_CAP", "32"))
    if _perf_on():
        return int(os.getenv("ORION_LITERATURE_INTELLIGENCE_REF_CAP_FAST", "14"))
    return int(os.getenv("ORION_LITERATURE_INTELLIGENCE_REF_CAP", "24"))


def literature_summary_cap() -> int:
    if pipeline_power_execution():
        return int(os.getenv("ORION_POWER_LITERATURE_SUMMARY_MAX", "18"))
    if _aggressive_fast():
        return int(os.getenv("ORION_LITERATURE_SUMMARY_MAX_FAST", "8"))
    if _perf_on():
        return int(os.getenv("ORION_LITERATURE_SUMMARY_MAX_FAST", "10"))
    return int(os.getenv("ORION_LITERATURE_SUMMARY_MAX", "15"))


def literature_max_clusters(n_papers: int = 0) -> int:
    """Target cluster count — prefer multiple papers per cluster, not 1:1."""
    cap = int(os.getenv("ORION_LITERATURE_MAX_CLUSTERS", "6"))
    if n_papers <= 0:
        return cap
    return max(2, min(cap, max(2, n_papers // 3)))


def literature_min_ranked_refs() -> int:
    if pipeline_power_execution():
        return int(os.getenv("ORION_POWER_LITERATURE_MIN_RANKED", "20"))
    if _perf_on():
        return int(os.getenv("ORION_LITERATURE_MIN_RANKED_FAST", "16"))
    return int(os.getenv("ORION_LITERATURE_MIN_RANKED", "24"))


def memory_retrieve_top_k() -> int:
    if pipeline_power_execution():
        return int(os.getenv("ORION_POWER_MEMORY_TOP_K", "3"))
    if _perf_on():
        return int(os.getenv("ORION_MEMORY_RETRIEVE_TOP_K_FAST", "2"))
    return int(os.getenv("ORION_MEMORY_RETRIEVE_TOP_K", "4"))
