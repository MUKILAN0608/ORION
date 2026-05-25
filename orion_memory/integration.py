"""Singleton professional memory service — vNext / API entrypoints."""

from __future__ import annotations

import logging
import threading
from typing import Any, Dict, List, Optional

from orion_memory.config import get_unified_memory_config
from orion_memory.facade import OrionProfessionalMemory
from orion_memory.models import MemoryHealthReport, MemoryRetrievalResult, MemoryStoreResult

logger = logging.getLogger("orion.unified_memory.integration")

_service: Optional[OrionProfessionalMemory] = None
_lock = threading.Lock()


def get_professional_memory() -> OrionProfessionalMemory:
    global _service
    with _lock:
        if _service is None:
            _service = OrionProfessionalMemory(get_unified_memory_config())
        return _service


async def professional_retrieve_context(
    *,
    topic: str,
    user_id: str = "",
    workflow_id: str = "",
    top_k: Optional[int] = None,
    ranked_refs: Optional[List[Dict[str, Any]]] = None,
    qipsr_analysis: Optional[Dict[str, Any]] = None,
) -> MemoryRetrievalResult:
    return await get_professional_memory().retrieve(
        topic=topic,
        user_id=user_id,
        workflow_id=workflow_id,
        top_k=top_k,
        ranked_refs=ranked_refs,
        qipsr_analysis=qipsr_analysis,
    )


async def professional_store_cycle(
    *,
    topic: str,
    user_id: str,
    workflow_id: str,
    report: str,
    plan: str,
    evaluation: Any,
    literature_summary: str = "",
    gap_dossier: str = "",
    ontology_registry_key: str = "",
    qipsr_analysis: Optional[Dict[str, Any]] = None,
    profiling_stages: Optional[Dict[str, Any]] = None,
    problem_native_locks: Optional[Dict[str, Any]] = None,
) -> MemoryStoreResult:
    return await get_professional_memory().store_validated_cycle(
        topic=topic,
        user_id=user_id,
        workflow_id=workflow_id,
        report=report,
        plan=plan,
        evaluation=evaluation,
        literature_summary=literature_summary,
        gap_dossier=gap_dossier,
        ontology_registry_key=ontology_registry_key,
        qipsr_analysis=qipsr_analysis,
        profiling_stages=profiling_stages,
        problem_native_locks=problem_native_locks,
    )


async def professional_memory_health() -> MemoryHealthReport:
    return await get_professional_memory().health()
