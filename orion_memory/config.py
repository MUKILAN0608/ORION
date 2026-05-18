"""Unified professional memory configuration."""

from __future__ import annotations

import os
from dataclasses import dataclass


def _env_bool(key: str, default: str = "false") -> bool:
    return os.getenv(key, default).strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class UnifiedMemoryConfig:
    """Master switches for ORION professional memory stack."""

    unified_enabled: bool
    pinecone_top_k_default: int
    use_hgfc_pipeline: bool
    use_adsm_pipeline: bool
    professional_headers: bool
    emit_layer_telemetry: bool
    schema_version: str

    @classmethod
    def from_env(cls) -> "UnifiedMemoryConfig":
        hgfc = _env_bool("ORION_HGFC_ENABLED", "false")
        adsm = _env_bool("ORION_SEMANTIC_MEMORY_ENABLED", "false")
        return cls(
            unified_enabled=_env_bool("ORION_UNIFIED_MEMORY_ENABLED", "true"),
            pinecone_top_k_default=int(os.getenv("ORION_MEMORY_RETRIEVE_TOP_K", "4")),
            use_hgfc_pipeline=hgfc,
            use_adsm_pipeline=adsm,
            professional_headers=_env_bool("ORION_MEMORY_PROFESSIONAL_HEADERS", "true"),
            emit_layer_telemetry=_env_bool("ORION_MEMORY_LAYER_TELEMETRY", "true"),
            schema_version=os.getenv("ORION_UNIFIED_MEMORY_SCHEMA", "2.0").strip() or "2.0",
        )


def get_unified_memory_config() -> UnifiedMemoryConfig:
    return UnifiedMemoryConfig.from_env()
