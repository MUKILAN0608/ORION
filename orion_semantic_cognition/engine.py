"""Hybrid Graph-Centric Federated Semantic Cognition — production orchestrator."""

from __future__ import annotations

import logging
import os
import time
from typing import Any, Dict, List, Optional

from orion_semantic_cognition.analytics import field_saturation_index, governance_dashboard
from orion_semantic_cognition.config import HGFCConfig, get_hgfc_config
from orion_semantic_cognition.exploration.sparse_topology import sparse_exploration_plan
from orion_semantic_cognition.federation.quarantine import QuarantineStore
from orion_semantic_cognition.graph.scientific_graph import ScientificCognitionGraph
from orion_semantic_cognition.graph.topology import graph_topology_metrics
from orion_semantic_cognition.models import GovernanceVerdict, HybridRetrievalBundle, NoveltyFingerprint
from orion_semantic_cognition.novelty.contamination import ContaminationFilter
from orion_semantic_cognition.novelty.fingerprint import build_fingerprint
from orion_semantic_cognition.novelty.governance import NoveltyGovernanceEngine
from orion_semantic_cognition.pipeline import HGFCPipelineTrace, StageTimer
from orion_semantic_cognition.retrieval.hybrid_retriever import HybridGraphRetriever
from orion_semantic_cognition.swarm.working_memory import SwarmWorkingMemory
from orion_semantic_cognition.telemetry import HGFCTelemetrySink
from orion_semantic_cognition.temporal.evolution import evolution_analytics

logger = logging.getLogger("orion.hgfc.engine")


class HybridSemanticCognitionEngine:
    """
    Advanced HGFC orchestrator:
    Layer 1 Vector | Layer 2 Graph | Layer 3 Novelty governance |
    Layer 4 Temporal evolution | Layer 5 Swarm working memory

    Includes telemetry, FAISS collision index, interdisciplinary bridges,
    and SRE-oriented health probes.
    """

    def __init__(self, cfg: Optional[HGFCConfig] = None) -> None:
        self.cfg = cfg or get_hgfc_config()
        redis_url = os.getenv("ORION_REDIS_URL", os.getenv("REDIS_URL", "")).strip()
        self._telemetry = HGFCTelemetrySink(
            enabled=self.cfg.telemetry_enabled,
            otel_spans=self.cfg.otel_spans,
        )
        self._graph = ScientificCognitionGraph(self.cfg)
        self._retriever = HybridGraphRetriever(self.cfg, self._graph)
        self._governance = NoveltyGovernanceEngine(self.cfg)
        self._quarantine = QuarantineStore(
            redis_url,
            max_retries=self.cfg.max_retries,
            backoff_ms=self.cfg.retry_backoff_ms,
        )
        self._contamination = ContaminationFilter(self._quarantine, self._governance)
        self._swarm_mem = SwarmWorkingMemory(redis_url, self.cfg.swarm_ttl_seconds)
        self._user_fps: Dict[str, List[NoveltyFingerprint]] = {}

    async def close(self) -> None:
        await self._graph.close()

    def metrics_snapshot(self) -> Dict[str, Any]:
        return self._telemetry.metrics.to_dict()

    async def health_check(self) -> Dict[str, Any]:
        """SRE readiness — backends, graph, quarantine, governance thresholds."""
        graph_stats = self._graph.stats()
        topo = graph_topology_metrics(self._graph._g)
        redis_ping = await self._quarantine.ping() if os.getenv("ORION_REDIS_URL") else False
        neo_status: Dict[str, Any] = {}
        if self.cfg.use_neo4j_scientific and self.cfg.neo4j_password:
            try:
                from orion_semantic_memory.backends.neo4j_client import ping_neo4j

                neo_status = await ping_neo4j()
            except Exception as exc:
                neo_status = {"connected": False, "error": str(exc)[:200]}
        self._graph._ensure_neo4j()
        return {
            "status": "ok",
            "enabled": self.cfg.enabled,
            "schema_version": self.cfg.schema_version,
            "graph": {**graph_stats, "topology": topo},
            "backends": {
                "redis_quarantine": bool(os.getenv("ORION_REDIS_URL")),
                "redis_ping": redis_ping,
                "neo4j_scientific": self.cfg.use_neo4j_scientific,
                "neo4j_connected": bool(neo_status.get("connected")),
                "neo4j_driver_active": graph_stats.get("neo4j", False),
                "sentence_transformers": self.cfg.use_sentence_transformers,
                "faiss_collision_index": self.cfg.use_faiss_collision_index,
            },
            "neo4j": neo_status,
            "governance": {
                "collision_threshold": self.cfg.collision_threshold,
                "recursive_risk_threshold": self.cfg.recursive_risk_threshold,
                "originality_min_score": self.cfg.originality_min_score,
                "isolate_generated_novelty": self.cfg.isolate_generated_novelty,
            },
            "metrics": self.metrics_snapshot(),
        }

    async def hybrid_retrieve_context(
        self,
        *,
        topic: str,
        user_id: str = "",
        workflow_id: str = "",
        ranked_refs: Optional[List[Dict[str, Any]]] = None,
        qipsr_analysis: Optional[Dict[str, Any]] = None,
        ontology_lock: Optional[Dict[str, Any]] = None,
    ) -> HybridRetrievalBundle:
        async with self._telemetry.trace("hybrid_retrieve", workflow_id=workflow_id):
            t0 = time.perf_counter()
            try:
                bundle = await self._retriever.retrieve(
                    topic=topic,
                    user_id=user_id,
                    workflow_id=workflow_id,
                    ranked_refs=ranked_refs,
                    qipsr_analysis=qipsr_analysis,
                    ontology_lock=ontology_lock,
                )
                self._telemetry.metrics.retrievals_total += 1
                if ranked_refs:
                    self._telemetry.metrics.graph_ingests += 1
                ms = (time.perf_counter() - t0) * 1000
                self._telemetry.metrics.record_latency("retrieval", ms)
                return bundle
            except Exception as exc:
                self._telemetry.metrics.errors_total += 1
                self._telemetry.metrics.last_error = str(exc)[:500]
                raise

    async def govern_novelty_output(
        self,
        *,
        novelty_text: str,
        user_id: str,
        workflow_id: str,
        ranked_refs: Optional[List[Dict[str, Any]]] = None,
        methodology_bundle: Optional[Dict[str, Any]] = None,
        literature_intelligence: Optional[Dict[str, Any]] = None,
        graph_expansion: Optional[List[Dict[str, Any]]] = None,
    ) -> Dict[str, Any]:
        trace = HGFCPipelineTrace(workflow_id=workflow_id or "hgfc-govern")
        async with self._telemetry.trace("govern_novelty", workflow_id=workflow_id):
            t0 = time.perf_counter()
            try:
                if graph_expansion is None:
                    t_ret = StageTimer()
                    bundle = await self.hybrid_retrieve_context(
                        topic=novelty_text[:500],
                        user_id=user_id,
                        workflow_id=workflow_id,
                        ranked_refs=ranked_refs,
                    )
                    graph_expansion = bundle.graph_expansion
                    trace.add("hybrid_retrieve_for_govern", True, t_ret.elapsed_ms())

                fp = build_fingerprint(
                    text=novelty_text,
                    user_id=user_id,
                    workflow_id=workflow_id,
                    graph_expansion=graph_expansion or [],
                    methodology_bundle=methodology_bundle,
                    use_transformers=self.cfg.use_sentence_transformers,
                )

                field_sat = field_saturation_index(
                    literature_intelligence=literature_intelligence,
                    graph_expansion=graph_expansion,
                    graph_nodes=max(1, self._graph.stats().get("nodes", 1)),
                )
                graph_sat = min(
                    1.0,
                    len(graph_expansion or [])
                    / max(20, self._graph.stats().get("nodes", 1) * 0.05),
                )

                uid = user_id or "anonymous"
                priors = list(self._user_fps.get(uid, []))
                recent_quarantine = await self._quarantine.list_recent(uid, limit=50)
                for d in recent_quarantine:
                    priors.append(
                        NoveltyFingerprint(
                            novelty_id=d.get("novelty_id", ""),
                            semantic_fingerprint=d.get("semantic_fingerprint", ""),
                            topology_signature=d.get("topology_signature", ""),
                            methodology_fingerprint=d.get("methodology_fingerprint", ""),
                            novelty_embedding=list(d.get("novelty_embedding") or []),
                            semantic_entropy=float(d.get("semantic_entropy", 0)),
                            probabilistic_hash=d.get("probabilistic_hash", ""),
                            temporal_id=d.get("temporal_id", ""),
                            user_id=d.get("user_id", ""),
                            workflow_id=d.get("workflow_id", ""),
                            collision_probability=float(d.get("collision_probability", 0)),
                            originality_score=float(d.get("originality_score", 0)),
                        )
                    )

                t_gov = StageTimer()
                verdict = self._governance.assess(
                    fp,
                    prior_fps=priors,
                    graph_saturation=graph_sat,
                    field_saturation=field_sat,
                )
                trace.add("governance_assess", True, t_gov.elapsed_ms(), tier=verdict.tier.value)

                quarantine_result = await self._contamination.ingest_generated(fp, verdict)
                self._telemetry.metrics.quarantine_writes += 1
                self._user_fps.setdefault(uid, []).append(fp)
                self._user_fps[uid] = self._user_fps[uid][-300:]

                evolution = evolution_analytics(self._user_fps.get(uid, []), self.cfg)
                sparse_plan = None
                if not verdict.accepted:
                    sparse_plan = sparse_exploration_plan(self._graph._g, verdict)
                    self._telemetry.metrics.sparse_explorations += 1

                await self._emit_novelty_event(workflow_id, user_id, fp, verdict)

                self._telemetry.metrics.governance_total += 1
                if verdict.accepted:
                    self._telemetry.metrics.governance_accepted += 1
                else:
                    self._telemetry.metrics.governance_rejected += 1
                ms = (time.perf_counter() - t0) * 1000
                self._telemetry.metrics.record_latency("governance", ms)

                analytics = governance_dashboard(
                    self._user_fps.get(uid, []),
                    self.cfg,
                    graph_metrics=graph_topology_metrics(self._graph._g),
                )

                return {
                    "novelty_id": fp.novelty_id,
                    "fingerprint": fp.to_dict(),
                    "verdict": verdict.to_dict(),
                    "quarantine": quarantine_result,
                    "temporal_evolution": evolution,
                    "field_analytics": analytics,
                    "sparse_exploration": sparse_plan,
                    "governance_block": not verdict.accepted,
                    "append_to_gap_input": self._governance_appendix(verdict, sparse_plan),
                    "pipeline_trace": trace.to_dict(),
                }
            except Exception as exc:
                self._telemetry.metrics.errors_total += 1
                self._telemetry.metrics.last_error = str(exc)[:500]
                raise

    def _governance_appendix(
        self,
        verdict: GovernanceVerdict,
        sparse_plan: Optional[Dict[str, Any]],
    ) -> str:
        lines = [
            "\n--- ORION HGFC · Advanced Novelty Governance ---",
            f"tier: {verdict.tier.value}",
            f"collision_probability: {verdict.collision_probability}",
            f"originality_score: {verdict.originality_score}",
            f"recursive_risk: {verdict.recursive_risk}",
            f"confidence_band: {verdict.confidence_band}",
            f"action: {verdict.action}",
        ]
        if verdict.nearest_prior_id:
            lines.append(
                f"nearest_prior: {verdict.nearest_prior_id} "
                f"(sim={verdict.nearest_prior_similarity})"
            )
        if verdict.reasons:
            lines.append("reasons: " + "; ".join(verdict.reasons))
        if sparse_plan and sparse_plan.get("directives"):
            lines.append("sparse_exploration_directives:")
            for d in sparse_plan["directives"][:6]:
                lines.append(f"  - {d}")
        return "\n".join(lines)

    async def _emit_novelty_event(
        self,
        workflow_id: str,
        user_id: str,
        fp: NoveltyFingerprint,
        verdict: GovernanceVerdict,
    ) -> None:
        try:
            from orion_distributed_core.integrations.memory.bridge import emit_semantic_memory_event

            await emit_semantic_memory_event(
                workflow_id or "hgfc",
                "semantic.memory.novelty.governance",
                user_id=user_id,
                payload={
                    "novelty_id": fp.novelty_id,
                    "verdict": verdict.to_dict(),
                    "tier": verdict.tier.value,
                    "schema_version": self.cfg.schema_version,
                    "metrics": self.metrics_snapshot(),
                },
            )
        except Exception:
            pass

    async def validate_and_integrate_novelty(self, novelty_id: str) -> Dict[str, Any]:
        """Explicit validation gate before any shared-memory integration."""
        ok = await self._contamination.validate_for_integration(novelty_id)
        return {
            "novelty_id": novelty_id,
            "validated": ok,
            "integrated_to_shared": False,
            "message": self._contamination.block_shared_ingest_message(),
        }

    async def record_swarm_ephemeral(
        self,
        workflow_id: str,
        state: Dict[str, Any],
    ) -> None:
        await self._swarm_mem.set_state(workflow_id, state)

    async def merge_context_for_vnext(
        self,
        existing: str,
        *,
        topic: str,
        user_id: str,
        workflow_id: str,
        ranked_refs: Optional[List[Dict[str, Any]]] = None,
        qipsr_analysis: Optional[Dict[str, Any]] = None,
    ) -> str:
        if not self.cfg.enabled:
            return existing
        ol = (qipsr_analysis or {}).get("ontology_lock") if qipsr_analysis else None
        bundle = await self.hybrid_retrieve_context(
            topic=topic,
            user_id=user_id,
            workflow_id=workflow_id,
            ranked_refs=ranked_refs,
            qipsr_analysis=qipsr_analysis,
            ontology_lock=ol,
        )
        if not bundle.context_text:
            return existing
        topo = bundle.topology_metrics or {}
        header = (
            "\n\n--- ORION HGFC · Advanced Graph-Centric Scientific Context ---\n"
            f"(vector+graph fusion | nodes={topo.get('nodes', 0)} | "
            f"bridges={len(bundle.interdisciplinary_bridges)} | "
            f"realm=shared_scientific_only)\n"
        )
        return (existing + header + bundle.context_text).strip()
