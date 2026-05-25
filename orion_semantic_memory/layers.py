"""Hierarchical memory layers (L0/L1/L2) from pipeline artifacts."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from orion_semantic_memory.compression import adaptive_semantic_compress, _estimate_tokens
from orion_semantic_memory.models import MemoryLayer


def build_hierarchical_layers(
    *,
    topic: str,
    literature_summary: str,
    gap_dossier: str,
    plan_excerpt: str,
    ontology_registry_key: str = "",
    problem_statement: str = "",
    failure_memory_summary: str = "",
    methodology_signature: str = "",
    deployment_family: str = "",
    benchmark_family: str = "",
    uncertainty: float = 0.25,
    token_budget: int = 512,
) -> List[MemoryLayer]:
    """Construct L0 (raw-ish), L1 (compressed narrative), L2 (ontology pointer)."""
    raw_parts = [
        f"topic: {topic}",
        f"literature: {literature_summary[:2000]}",
        f"gap: {gap_dossier[:1600]}",
        f"plan: {plan_excerpt[:1400]}",
    ]
    if problem_statement:
        raw_parts.append(f"problem_statement: {problem_statement[:1000]}")
    if failure_memory_summary:
        raw_parts.append(f"failure_memory: {failure_memory_summary[:1000]}")
    if methodology_signature:
        raw_parts.append(f"methodology_signature: {methodology_signature[:200]}")
    if deployment_family:
        raw_parts.append(f"deployment_family: {deployment_family[:200]}")
    if benchmark_family:
        raw_parts.append(f"benchmark_family: {benchmark_family[:200]}")
    raw_blob = "\n".join(raw_parts)
    l0 = MemoryLayer(
        layer_id="L0",
        text=raw_blob[:8000],
        token_estimate=_estimate_tokens(raw_blob[:8000]),
        metadata={"role": "episodic_raw"},
    )
    l1_text = adaptive_semantic_compress(
        raw_blob,
        uncertainty=uncertainty,
        token_budget=max(96, token_budget),
        topic_hint=topic,
    )
    l1 = MemoryLayer(
        layer_id="L1",
        text=l1_text,
        token_estimate=_estimate_tokens(l1_text),
        metadata={"role": "semantic_compressed"},
    )
    l2_parts = [ontology_registry_key or "registry::unknown"]
    if methodology_signature:
        l2_parts.append(f"methodology_signature={methodology_signature[:32]}")
    if deployment_family:
        l2_parts.append(f"deployment_family={deployment_family[:64]}")
    if benchmark_family:
        l2_parts.append(f"benchmark_family={benchmark_family[:64]}")
    l2_line = " | ".join(l2_parts)
    l2 = MemoryLayer(
        layer_id="L2",
        text=f"ontology::{l2_line} | topic_anchor={topic[:200]}",
        token_estimate=_estimate_tokens(l2_line),
        metadata={"role": "ontology_pointer", "registry_key": ontology_registry_key},
    )
    return [l0, l1, l2]


def merge_layer_texts_for_context(layers: List[MemoryLayer], *, max_chars: int = 2400) -> str:
    parts: List[str] = []
    for layer in layers:
        tag = layer.layer_id
        parts.append(f"[{tag}] {layer.text}")
    blob = "\n".join(parts).strip()
    return blob[: max_chars - 3] + "..." if len(blob) > max_chars else blob
