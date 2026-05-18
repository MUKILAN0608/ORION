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
    uncertainty: float = 0.25,
    token_budget: int = 512,
) -> List[MemoryLayer]:
    """Construct L0 (raw-ish), L1 (compressed narrative), L2 (ontology pointer)."""
    raw_blob = "\n".join(
        [
            f"topic: {topic}",
            f"literature: {literature_summary[:2000]}",
            f"gap: {gap_dossier[:1600]}",
            f"plan: {plan_excerpt[:1400]}",
        ]
    )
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
    l2_line = ontology_registry_key or "registry::unknown"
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
