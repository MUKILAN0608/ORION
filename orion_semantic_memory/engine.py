"""Distributed semantic memory engine — orchestrates Redis, Pinecone, FAISS, Chroma, Neo4j, Kafka."""

from __future__ import annotations

import json
import logging
import time
import uuid
from contextlib import ExitStack, asynccontextmanager
from typing import Any, AsyncIterator, Dict, List, Optional

from orion_semantic_memory.backends.chroma_layer import ChromaLayerStore
from orion_semantic_memory.backends.faiss_shard import FaissEpisodeIndex
from orion_semantic_memory.backends.redis_store import RedisSemanticIndex
from orion_semantic_memory.backends.temporal_graph import TemporalMemoryGraph
from orion_semantic_memory.config import SemanticMemoryConfig, get_semantic_memory_config
from orion_semantic_memory.layers import build_hierarchical_layers
from orion_semantic_memory.models import EpisodicRecord, TemporalEdge
from orion_semantic_memory.propagation import qipsr_uncertainty
from orion_semantic_memory.replay import build_snapshot, persist_replay
from orion_semantic_memory.resilience import retry_async
from orion_semantic_memory.telemetry import MemoryTelemetrySink

logger = logging.getLogger("orion.semmem.engine")


def adaptive_join(parts: List[str], max_words: int) -> str:
    blob = "\n".join(p for p in parts if p).strip()
    words = blob.split()
    if len(words) <= max_words:
        return blob
    return " ".join(words[: max_words - 1]) + "…"


class DistributedSemanticMemoryEngine:
    """
    Advanced Distributed Semantic Memory (ADSM).

    Integrates episodic records, temporal graph edges, hierarchical layers,
    semantic replay snapshots, Redis shared swarm state, adaptive compression,
    and Kafka semantic.memory.* events — with retries, validation, and optional OTEL.
    """

    def __init__(self, cfg: Optional[SemanticMemoryConfig] = None) -> None:
        self.cfg = cfg or get_semantic_memory_config()
        self._redis = RedisSemanticIndex(self.cfg)
        self._graph = TemporalMemoryGraph(self.cfg)
        self._faiss = FaissEpisodeIndex(self.cfg)
        self._chroma = ChromaLayerStore(self.cfg)
        self._telemetry = MemoryTelemetrySink(self.cfg)
        self._last_episode_id = ""

    @asynccontextmanager
    async def _trace(self, name: str, workflow_id: Optional[str] = None) -> AsyncIterator[None]:
        stack = ExitStack()
        try:
            if self.cfg.otel_spans:
                try:
                    from orion_distributed_core.telemetry.tracing import span as otel_span

                    stack.enter_context(otel_span(f"orion.semmem.{name}", workflow_id=workflow_id))
                except Exception:
                    pass
            stack.enter_context(self._telemetry.span(name, {"workflow_id": workflow_id or ""}))
            yield
        finally:
            stack.close()

    def _bump_error(self, exc: BaseException) -> None:
        self._telemetry.metrics.errors_total += 1
        self._telemetry.metrics.last_error = str(exc)[:500]

    async def close(self) -> None:
        await self._redis.close()
        await self._graph.close()

    def _validate_workflow_id(self, workflow_id: str) -> bool:
        w = (workflow_id or "").strip()
        if not w or len(w) > 256:
            return False
        return True

    async def health_check(self) -> Dict[str, Any]:
        """SRE-oriented readiness: backends probed without mutating user data."""
        out: Dict[str, Any] = {
            "enabled": self.cfg.enabled,
            "schema_version": self.cfg.schema_version,
            "redis_configured": bool(self.cfg.redis_url),
            "redis_ping": False,
            "backends": {
                "redis": bool(self.cfg.redis_url) and self.cfg.use_redis_shared,
                "pinecone_episodes": self.cfg.use_pinecone_episodes,
                "faiss": self.cfg.use_faiss_local,
                "chroma": self.cfg.use_chroma_layer,
                "neo4j_temporal": self.cfg.use_neo4j_temporal,
            },
            "metrics": self.metrics_snapshot(),
        }
        if self.cfg.redis_url and self.cfg.use_redis_shared:
            try:
                out["redis_ping"] = await retry_async(
                    self._redis.ping,
                    max_retries=self.cfg.max_retries,
                    backoff_ms=self.cfg.retry_backoff_ms,
                    label="redis.ping",
                )
            except Exception as exc:
                out["redis_ping"] = False
                out["redis_error"] = str(exc)[:200]
        if self.cfg.use_neo4j_temporal and self.cfg.neo4j_password:
            try:
                from orion_semantic_memory.backends.neo4j_client import ping_neo4j

                neo = await ping_neo4j()
                out["neo4j"] = neo
                out["neo4j_connected"] = bool(neo.get("connected"))
            except Exception as exc:
                out["neo4j_connected"] = False
                out["neo4j_error"] = str(exc)[:200]
        return out

    async def augment_context(
        self,
        *,
        topic: str,
        user_id: str,
        workflow_id: str,
        pinecone_context: str = "",
        qipsr_analysis: Optional[Dict[str, Any]] = None,
        token_budget: Optional[int] = None,
    ) -> str:
        if not self.cfg.enabled:
            return ""
        if not self._validate_workflow_id(workflow_id):
            return ""
        _ = pinecone_context
        t0 = time.perf_counter()
        self._telemetry.metrics.augment_calls += 1
        async with self._trace("augment_context", workflow_id):
            try:
                u = qipsr_uncertainty(qipsr_analysis or {})
                budget = token_budget or self.cfg.token_budget_default

                redis_l1 = ""
                if self.cfg.redis_url and self.cfg.use_redis_shared:
                    ids = await retry_async(
                        lambda: self._redis.list_episode_ids(workflow_id, limit=8),
                        max_retries=self.cfg.max_retries,
                        backoff_ms=self.cfg.retry_backoff_ms,
                        label="redis.list_episode_ids",
                    )
                    parts: List[str] = []
                    for eid in ids[-5:]:
                        ep = await self._redis.get_episode(eid)
                        if not ep:
                            continue
                        for layer in ep.get("layers") or []:
                            if layer.get("layer_id") == "L1":
                                parts.append(str(layer.get("text", "")))
                    redis_l1 = adaptive_join(parts, budget // 3)

                chroma_hits: List[str] = []
                if self.cfg.use_chroma_layer:
                    for row in self._chroma.query(topic, n=4):
                        chroma_hits.append(str(row.get("document", "")))

                max_chars = int(600 + 1400 * u)
                aux_parts = [p for p in [redis_l1, "\n".join(chroma_hits).strip()] if p]
                merged = "\n\n".join(aux_parts).strip()[:max_chars]
                words = merged.split()
                if len(words) > budget:
                    merged = " ".join(words[: budget - 1]) + "…"
                result = merged.strip()
                self._telemetry.metrics.last_operation_ms = round((time.perf_counter() - t0) * 1000, 3)
                logger.info(
                    "semmem.augment ok workflow=%s aux_chars=%s u=%.3f",
                    workflow_id[:48],
                    len(result),
                    u,
                )
                return result
            except Exception as exc:
                self._bump_error(exc)
                logger.warning("semmem.augment failed workflow=%s: %s", workflow_id[:48], exc)
                return ""

    async def _emit_semantic_events(
        self,
        workflow_id: str,
        user_id: str,
        events: List[tuple[str, Dict[str, Any]]],
    ) -> None:
        try:
            from orion_distributed_core.integrations.memory.bridge import emit_semantic_memory_event
        except Exception:
            return
        base = {"schema_version": self.cfg.schema_version, "source": "orion_semantic_memory"}
        for event_type, payload in events:
            try:
                merged = {**base, **payload}
                await emit_semantic_memory_event(
                    workflow_id,
                    event_type,
                    user_id=user_id or "",
                    payload=merged,
                )
                self._telemetry.metrics.kafka_events += 1
            except Exception as exc:
                logger.debug("semmem.kafka_emit %s: %s", event_type, exc)

    async def record_episode(
        self,
        *,
        workflow_id: str,
        user_id: str,
        topic: str,
        literature_summary: str,
        gap_dossier: str,
        plan_excerpt: str,
        ontology_registry_key: str,
        qipsr_analysis: Optional[Dict[str, Any]],
        extra_payload: Optional[Dict[str, Any]] = None,
    ) -> str:
        if not self.cfg.enabled:
            return ""
        if not self._validate_workflow_id(workflow_id):
            logger.warning("semmem.record_episode rejected: invalid workflow_id")
            return ""
        t0 = time.perf_counter()
        async with self._trace("record_episode", workflow_id):
            try:
                u = qipsr_uncertainty(qipsr_analysis or {})
                payload = dict(extra_payload or {})
                locks = dict(payload.get("problem_native_locks") or {})
                failure_lock = dict(locks.get("failure_memory_lock") or {})
                layers = build_hierarchical_layers(
                    topic=topic,
                    literature_summary=literature_summary,
                    gap_dossier=gap_dossier,
                    plan_excerpt=plan_excerpt,
                    ontology_registry_key=ontology_registry_key,
                    problem_statement=str((locks.get("problem_statement_lock") or {}).get("statement") or ""),
                    failure_memory_summary="; ".join(
                        list(failure_lock.get("matched_signatures") or [])[:6]
                        + list(failure_lock.get("blocked_terms") or [])[:6]
                    )[:1000],
                    methodology_signature=str((locks.get("methodology_signature_lock") or {}).get("methodology_signature") or ""),
                    deployment_family=str((locks.get("deployment_family_lock") or {}).get("family") or ""),
                    benchmark_family=str((locks.get("benchmark_family_lock") or {}).get("family") or ""),
                    uncertainty=u,
                    token_budget=self.cfg.token_budget_default,
                )
                eid = f"ep-{uuid.uuid4().hex[:16]}"
                now = time.time()
                record = EpisodicRecord(
                    episode_id=eid,
                    workflow_id=workflow_id,
                    user_id=user_id or "",
                    topic=topic,
                    layers=layers,
                    qipsr_uncertainty=u,
                    ontology_registry_key=ontology_registry_key,
                    created_ts=now,
                    payload_refs={"keys": list(payload.keys())[:40]},
                )
                self._last_episode_id = eid

                if self.cfg.redis_url and self.cfg.use_redis_shared:
                    ok = await retry_async(
                        lambda: self._redis.append_episode(
                            json.dumps(record.to_dict(), default=str), workflow_id, eid
                        ),
                        max_retries=self.cfg.max_retries,
                        backoff_ms=self.cfg.retry_backoff_ms,
                        label="redis.append_episode",
                    )
                    if ok:
                        self._telemetry.metrics.redis_ops += 1

                if self.cfg.use_pinecone_episodes:
                    try:
                        from memmory.vector_store import upsert_semantic_memory_vector, embed_memory_text

                        l1 = next(
                            (L.text for L in layers if L.layer_id == "L1"),
                            layers[1].text if len(layers) > 1 else topic,
                        )
                        meta = {
                            "memory_kind": "orion_semantic_episode",
                            "episode_id": eid,
                            "workflow_id": workflow_id,
                            "topic": topic[:1200],
                            "layer": "L1",
                            "ontology_registry_key": ontology_registry_key[:200],
                            "qipsr_uncertainty": u,
                            "stored_at": int(now),
                            "schema_version": self.cfg.schema_version,
                        }
                        if upsert_semantic_memory_vector(
                            eid, l1, meta, user_id or None, topic_for_scope=topic
                        ):
                            self._telemetry.metrics.pinecone_ops += 1
                        vec = embed_memory_text(l1)
                        self._faiss.add(eid, vec)
                        self._telemetry.metrics.faiss_ops += 1
                    except Exception as exc:
                        logger.debug("Pinecone/FAISS episode upsert skipped: %s", exc)

                if self.cfg.use_chroma_layer:
                    self._chroma.upsert(
                        ids=[eid],
                        documents=[layers[1].text if len(layers) > 1 else topic],
                        metadatas=[
                            {
                                "workflow_id": workflow_id,
                                "topic": topic[:500],
                                "u": u,
                                "schema_version": self.cfg.schema_version,
                            }
                        ],
                    )
                    self._telemetry.metrics.chroma_ops += 1

                tail: Optional[str] = None
                if self.cfg.redis_url and self.cfg.use_redis_shared:
                    tail = await retry_async(
                        lambda: self._redis.get_workflow_tail(workflow_id),
                        max_retries=self.cfg.max_retries,
                        backoff_ms=self.cfg.retry_backoff_ms,
                        label="redis.get_workflow_tail",
                    )
                await self._graph.add_edge(
                    TemporalEdge(
                        src_id=str(tail or f"wf-root:{workflow_id}"),
                        dst_id=eid,
                        relation="episode_follows",
                        ts_unix=now,
                        weight=max(0.05, 1.0 - u),
                        uncertainty=u,
                    )
                )
                self._telemetry.metrics.graph_writes += 1
                if self.cfg.redis_url and self.cfg.use_redis_shared:
                    await retry_async(
                        lambda: self._set_tail_safe(workflow_id, eid),
                        max_retries=self.cfg.max_retries,
                        backoff_ms=self.cfg.retry_backoff_ms,
                        label="redis.set_workflow_tail",
                    )

                await self._emit_semantic_events(
                    workflow_id,
                    user_id,
                    [
                        ("semantic.memory.graph", {"edge_to": eid, "relation": "episode_follows"}),
                        (
                            "semantic.memory.episode",
                            {
                                "episode_id": eid,
                                "uncertainty": u,
                                "registry_key": ontology_registry_key,
                                "layer_preview": layers[1].text[:400] if len(layers) > 1 else "",
                            },
                        ),
                    ],
                )

                self._telemetry.metrics.episodes_written += 1
                self._telemetry.metrics.last_operation_ms = round((time.perf_counter() - t0) * 1000, 3)
                logger.info(
                    "semmem.episode workflow=%s episode=%s u=%.3f registry=%s",
                    workflow_id[:48],
                    eid,
                    u,
                    (ontology_registry_key or "")[:64],
                )
                return eid
            except Exception as exc:
                self._bump_error(exc)
                logger.exception("semmem.record_episode failed workflow=%s", workflow_id[:48])
                return ""

    async def _set_tail_safe(self, workflow_id: str, episode_id: str) -> bool:
        await self._redis.set_workflow_tail(workflow_id, episode_id)
        return True

    async def record_swarm_shared(
        self,
        *,
        workflow_id: str,
        swarm_workflow_id: str,
        swarm_result: Dict[str, Any],
    ) -> None:
        if not self.cfg.enabled or not self.cfg.redis_url or not self.cfg.use_redis_shared:
            return
        async with self._trace("record_swarm_shared", workflow_id):
            try:
                blob = {
                    "swarm_workflow_id": swarm_workflow_id,
                    "mean_confidence": (swarm_result.get("collaborative_reasoning") or {}).get(
                        "mean_confidence"
                    ),
                    "ts": time.time(),
                    "schema_version": self.cfg.schema_version,
                }
                await retry_async(
                    lambda: self._redis.set_swarm_shared(workflow_id, blob),
                    max_retries=self.cfg.max_retries,
                    backoff_ms=self.cfg.retry_backoff_ms,
                    label="redis.set_swarm_shared",
                )
                await self._emit_semantic_events(
                    workflow_id,
                    "",
                    [("semantic.memory.sync", {"swarm": blob})],
                )
            except Exception as exc:
                self._bump_error(exc)
                logger.warning("semmem.record_swarm_shared: %s", exc)

    async def save_replay_snapshot(
        self,
        *,
        workflow_id: str,
        topic: str,
        stages: List[Dict[str, Any]],
        uncertainty_trace: List[float],
        compressed_bundle: str,
    ) -> str:
        if not self.cfg.enabled or not self._validate_workflow_id(workflow_id):
            return ""
        async with self._trace("save_replay_snapshot", workflow_id):
            try:
                snap = build_snapshot(
                    workflow_id=workflow_id,
                    topic=topic,
                    stages=stages,
                    final_episode_id=self._last_episode_id,
                    compressed_bundle=compressed_bundle,
                    uncertainty_trace=uncertainty_trace,
                )
                await persist_replay(snap, self._redis if self.cfg.use_redis_shared else None, self.cfg)
                await self._emit_semantic_events(
                    workflow_id,
                    "",
                    [("semantic.memory.replay", {"snapshot_id": snap.snapshot_id})],
                )
                return snap.snapshot_id
            except Exception as exc:
                self._bump_error(exc)
                logger.warning("semmem.save_replay_snapshot: %s", exc)
                return ""

    async def temporal_neighbors(self, node_id: str, limit: int = 12) -> List[Dict[str, Any]]:
        pairs = await self._graph.neighbors(node_id, limit=limit)
        return [{"node_id": nid, "edge": meta} for nid, meta in pairs]

    async def load_replay(self, snapshot_id: str) -> Optional[Dict[str, Any]]:
        from orion_semantic_memory.replay import load_replay

        return await load_replay(snapshot_id, self._redis if self.cfg.use_redis_shared else None)

    def metrics_snapshot(self) -> Dict[str, Any]:
        m = self._telemetry.metrics
        return {
            "schema_version": self.cfg.schema_version,
            "episodes_written": m.episodes_written,
            "augment_calls": m.augment_calls,
            "graph_writes": m.graph_writes,
            "redis_ops": m.redis_ops,
            "neo4j_ops": m.neo4j_ops,
            "chroma_ops": m.chroma_ops,
            "faiss_ops": m.faiss_ops,
            "pinecone_ops": m.pinecone_ops,
            "kafka_events": m.kafka_events,
            "errors_total": m.errors_total,
            "last_operation_ms": m.last_operation_ms,
            "last_error": m.last_error,
        }
