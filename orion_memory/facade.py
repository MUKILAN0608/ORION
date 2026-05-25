"""ORION Professional Memory — unified retrieve, store, and health across all tiers."""

from __future__ import annotations

import asyncio
import logging
import time
from typing import Any, Dict, List, Optional

from orion_memory.config import UnifiedMemoryConfig, get_unified_memory_config
from orion_memory.models import (
    MemoryHealthReport,
    MemoryLayerContribution,
    MemoryRetrievalResult,
    MemoryStoreResult,
    MemoryTier,
)

logger = logging.getLogger("orion.unified_memory")


class OrionProfessionalMemory:
    """
    Production memory orchestrator.

    Tier model:
      L0 — Pinecone validated scientific (shared long-term vectors)
      L1 — ADSM episodic (Redis, FAISS, Chroma, optional Pinecone episodes)
      L2 — HGFC graph cognition (NetworkX + Neo4j Aura)
      L3 — HGFC novelty quarantine (Redis only; never auto-promoted to L0)
      L4 — Swarm ephemeral (Redis TTL)
    """

    def __init__(self, cfg: Optional[UnifiedMemoryConfig] = None) -> None:
        self.cfg = cfg or get_unified_memory_config()

    def _header(self, tier: MemoryTier, subtitle: str) -> str:
        if not self.cfg.professional_headers:
            return f"\n\n--- {subtitle} ---\n"
        return (
            f"\n\n{'=' * 72}\n"
            f"ORION Professional Memory · {tier.value}\n"
            f"{subtitle}\n"
            f"{'=' * 72}\n"
        )

    async def retrieve(
        self,
        *,
        topic: str,
        user_id: str = "",
        workflow_id: str = "",
        top_k: Optional[int] = None,
        ranked_refs: Optional[List[Dict[str, Any]]] = None,
        qipsr_analysis: Optional[Dict[str, Any]] = None,
    ) -> MemoryRetrievalResult:
        """L0 Pinecone → L2/L1 HGFC or ADSM augmentation (never L3 novelty)."""
        t0 = time.perf_counter()
        layers: List[MemoryLayerContribution] = []
        parts: List[str] = []
        k = top_k or self.cfg.pinecone_top_k_default

        # --- L0: Validated scientific (Pinecone) ---
        t_l0 = time.perf_counter()
        l0_text = await asyncio.to_thread(
            self._retrieve_l0_pinecone, topic, k, user_id
        )
        l0_ms = (time.perf_counter() - t_l0) * 1000
        if l0_text:
            parts.append(
                self._header(
                    MemoryTier.L0_VALIDATED_SCIENTIFIC,
                    "Validated research memory (semantic similarity · domain-scoped)",
                )
                + l0_text
            )
            layers.append(
                MemoryLayerContribution(
                    tier=MemoryTier.L0_VALIDATED_SCIENTIFIC.value,
                    source="pinecone",
                    token_estimate=len(l0_text.split()),
                    hit_count=1,
                    latency_ms=round(l0_ms, 2),
                )
            )

        existing = "\n".join(parts).strip()

        # --- L2 + L1: HGFC preferred, ADSM fallback ---
        if self.cfg.unified_enabled and self.cfg.use_hgfc_pipeline:
            t_hgfc = time.perf_counter()
            try:
                from orion_semantic_cognition.integration import get_hgfc_engine

                eng = get_hgfc_engine()
                if eng is not None:
                    ol = (qipsr_analysis or {}).get("ontology_lock") if qipsr_analysis else None
                    bundle = await eng.hybrid_retrieve_context(
                        topic=topic,
                        user_id=user_id,
                        workflow_id=workflow_id,
                        ranked_refs=ranked_refs,
                        qipsr_analysis=qipsr_analysis,
                        ontology_lock=ol,
                    )
                    augmented = (existing + "\n\n" + bundle.context_text).strip() if bundle.context_text else existing
                else:
                    from orion_semantic_cognition.integration import hgfc_augment_memory_context

                    augmented = await hgfc_augment_memory_context(
                        existing=existing,
                        topic=topic,
                        user_id=user_id,
                        workflow_id=workflow_id,
                        ranked_refs=ranked_refs,
                        qipsr_analysis=qipsr_analysis,
                    )
                hgfc_ms = (time.perf_counter() - t_hgfc) * 1000
                if augmented and augmented != existing:
                    delta = augmented[len(existing) :].strip() if existing else augmented
                    layers.append(
                        MemoryLayerContribution(
                            tier=MemoryTier.L2_GRAPH_COGNITION.value,
                            source="hgfc_hybrid",
                            token_estimate=len(delta.split()),
                            hit_count=1,
                            latency_ms=round(hgfc_ms, 2),
                            metadata={"graph_native": True},
                        )
                    )
                    existing = augmented
            except Exception as exc:
                logger.warning("HGFC memory layer skipped: %s", exc)

        elif self.cfg.unified_enabled and self.cfg.use_adsm_pipeline and workflow_id:
            t_adsm = time.perf_counter()
            try:
                from orion_semantic_memory.integration import augment_vnext_memory_context

                augmented = await augment_vnext_memory_context(
                    existing=existing,
                    topic=topic,
                    user_id=user_id,
                    workflow_id=workflow_id,
                    qipsr_analysis=qipsr_analysis,
                )
                adsm_ms = (time.perf_counter() - t_adsm) * 1000
                if augmented and augmented != existing:
                    delta = augmented[len(existing) :].strip() if existing else augmented
                    layers.append(
                        MemoryLayerContribution(
                            tier=MemoryTier.L1_EPISODIC_DISTRIBUTED.value,
                            source="adsm",
                            token_estimate=len(delta.split()),
                            hit_count=1,
                            latency_ms=round(adsm_ms, 2),
                        )
                    )
                    existing = augmented
            except Exception as exc:
                logger.debug("ADSM memory layer skipped: %s", exc)

        total_ms = (time.perf_counter() - t0) * 1000
        return MemoryRetrievalResult(
            context_text=existing,
            layers=layers,
            total_latency_ms=round(total_ms, 2),
            workflow_id=workflow_id,
            user_id=user_id,
        )

    def _retrieve_l0_pinecone(self, topic: str, top_k: int, user_id: str) -> str:
        try:
            from memmory.vector_store import retrieve_context

            return retrieve_context(topic, top_k=top_k, user_id=user_id or None) or ""
        except Exception as exc:
            logger.warning("L0 Pinecone retrieve failed: %s", exc)
            return ""

    async def store_validated_cycle(
        self,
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
        """
        Persist validated research output.
        L0 Pinecone + L1 ADSM episode — never writes unvalidated novelty to L0.
        """
        result = MemoryStoreResult(ok=False)
        errors: List[str] = []

        # L0
        try:
            from memmory.vector_store import store_research_cycle

            ok = await asyncio.to_thread(
                store_research_cycle,
                topic,
                report,
                plan,
                evaluation,
                literature_summary,
                gap_dossier,
                user_id or None,
            )
            result.pinecone_stored = bool(ok)
            if ok:
                result.tiers_written.append(MemoryTier.L0_VALIDATED_SCIENTIFIC.value)
        except Exception as exc:
            errors.append(f"L0: {exc}")

        # L1 episodic + replay
        if workflow_id and self.cfg.use_adsm_pipeline:
            try:
                from orion_semantic_memory.integration import record_vnext_episode

                await record_vnext_episode(
                    workflow_id=workflow_id,
                    user_id=user_id,
                    topic=topic,
                    literature_summary=literature_summary,
                    gap_dossier=gap_dossier,
                    plan_excerpt=plan,
                    ontology_registry_key=ontology_registry_key,
                    qipsr_analysis=qipsr_analysis or {},
                    profiling_stages=profiling_stages,
                    problem_native_locks=problem_native_locks,
                )
                result.episode_recorded = True
                result.tiers_written.append(MemoryTier.L1_EPISODIC_DISTRIBUTED.value)
            except Exception as exc:
                errors.append(f"L1: {exc}")

        result.ok = result.pinecone_stored or result.episode_recorded
        result.errors = errors
        return result

    async def health(self) -> MemoryHealthReport:
        """Aggregate health across all memory tiers."""
        tiers: Dict[str, Dict[str, Any]] = {}
        recommendations: List[str] = []
        neo4j: Dict[str, Any] = {}
        metrics: Dict[str, Any] = {}
        degraded = False

        # L0 Pinecone
        try:
            from memmory.vector_store import get_pinecone_memory_status

            l0 = get_pinecone_memory_status()
        except Exception:
            try:
                l0 = {"available": bool(__import__("os").getenv("PINECONE_API_KEY"))}
            except Exception:
                l0 = {"available": False}
        tiers["L0_validated_scientific"] = {
            "technology": "Pinecone",
            "role": "Long-term validated research vectors",
            **l0,
        }
        if not l0.get("available") and not l0.get("index_ready"):
            recommendations.append("Configure PINECONE_API_KEY for L0 validated scientific memory.")
            degraded = True

        # L1 ADSM
        from orion_semantic_memory.config import get_semantic_memory_config

        adsm_cfg = get_semantic_memory_config()
        if adsm_cfg.enabled:
            eng = None
            try:
                from orion_semantic_memory.integration import get_semantic_memory_engine

                eng = get_semantic_memory_engine()
                if eng:
                    probe = await eng.health_check()
                    tiers["L1_episodic_distributed"] = {
                        "technology": "Redis + FAISS + optional Chroma/Pinecone episodes",
                        "role": "Workflow episodes, replay, swarm shared state",
                        **probe,
                    }
                    metrics["adsm"] = probe.get("metrics", {})
                    if probe.get("redis_configured") and not probe.get("redis_ping"):
                        degraded = True
                        recommendations.append("Redis unreachable — L1 episodic memory degraded.")
                    neo4j = probe.get("neo4j") or neo4j
            except Exception as exc:
                tiers["L1_episodic_distributed"] = {"enabled": True, "error": str(exc)[:200]}
                degraded = True
        else:
            tiers["L1_episodic_distributed"] = {"enabled": False}

        # L2/L3 HGFC
        from orion_semantic_cognition.config import get_hgfc_config

        hgfc_cfg = get_hgfc_config()
        if hgfc_cfg.enabled:
            try:
                from orion_semantic_cognition.integration import get_hgfc_engine

                eng = get_hgfc_engine()
                if eng:
                    probe = await eng.health_check()
                    tiers["L2_graph_cognition"] = {
                        "technology": "NetworkX + Neo4j + hybrid retrieval",
                        "role": "Scientific topology, graph-native context",
                        **probe.get("graph", {}),
                        "neo4j_connected": probe.get("backends", {}).get("neo4j_connected"),
                    }
                    tiers["L3_novelty_quarantine"] = {
                        "technology": "Redis quarantine + FAISS collision",
                        "role": "Generated novelty isolation (never auto L0)",
                        "isolate_novelty": hgfc_cfg.isolate_generated_novelty,
                    }
                    metrics["hgfc"] = probe.get("metrics", {})
                    if probe.get("neo4j") and not probe["neo4j"].get("connected"):
                        if hgfc_cfg.use_neo4j_scientific:
                            recommendations.append("Neo4j configured but not connected for L2 graph.")
            except Exception as exc:
                tiers["L2_graph_cognition"] = {"enabled": True, "error": str(exc)[:200]}
        else:
            tiers["L2_graph_cognition"] = {"enabled": False}
            tiers["L3_novelty_quarantine"] = {"enabled": False}

        if not neo4j:
            try:
                from orion_semantic_memory.backends.neo4j_client import ping_neo4j

                neo4j = await ping_neo4j()
            except Exception:
                pass

        status = "degraded" if degraded else "ok"
        if not adsm_cfg.enabled and not hgfc_cfg.enabled and not l0.get("available"):
            status = "disabled"

        return MemoryHealthReport(
            status=status,
            architecture_version=self.cfg.schema_version,
            tiers=tiers,
            neo4j=neo4j,
            metrics=metrics,
            recommendations=recommendations or ["Professional memory stack operational."],
        )

    def architecture_overview(self) -> Dict[str, Any]:
        """Static architecture description for APIs and operators."""
        return {
            "name": "ORION Professional Memory",
            "version": self.cfg.schema_version,
            "tiers": [
                {
                    "id": MemoryTier.L0_VALIDATED_SCIENTIFIC.value,
                    "stores": ["Pinecone"],
                    "writes": "Validated research cycles only",
                    "reads": "All vNext retrieval (domain-scoped)",
                },
                {
                    "id": MemoryTier.L1_EPISODIC_DISTRIBUTED.value,
                    "stores": ["Redis", "FAISS", "Chroma (optional)", "Pinecone episodes (optional)"],
                    "writes": "Per-workflow episodes, replay snapshots",
                    "reads": "Same-workflow auxiliary context",
                },
                {
                    "id": MemoryTier.L2_GRAPH_COGNITION.value,
                    "stores": ["NetworkX (live)", "Neo4j Aura (durable)"],
                    "writes": "Papers, concepts, citations, methodology links",
                    "reads": "Graph expansion, interdisciplinary bridges",
                },
                {
                    "id": MemoryTier.L3_NOVELTY_QUARANTINE.value,
                    "stores": ["Redis"],
                    "writes": "Generated gap/novelty fingerprints after governance",
                    "reads": "Collision detection only — never merged into L0",
                },
                {
                    "id": MemoryTier.L4_SWARM_EPHEMERAL.value,
                    "stores": ["Redis TTL"],
                    "writes": "Swarm pass results (ephemeral)",
                    "reads": "Active swarm coordination only",
                },
            ],
            "governance": [
                "Generated novelty never auto-ingests Pinecone L0",
                "Cross-user novelty isolated by namespace",
                "HGFC collision + quarantine before gap synthesis reuse",
            ],
        }
