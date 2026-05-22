"""ORION Expansion Layer — master orchestrator."""

from __future__ import annotations

import logging
import time
from typing import Any, Dict, List, Optional

from orion_expansion.analytics.engine import DistributedAnalyticsEngine
from orion_expansion.config import ExpansionConfig, expansion_enabled
from orion_expansion.domain_swarms.registry import match_domain_swarms
from orion_expansion.graph_native.engine import GraphNativeScientificEngine
from orion_expansion.multimodal.pipeline import MultimodalScientificPipeline
from orion_expansion.observability.telemetry import ExpansionTelemetryHub
from orion_expansion.orchestration.adaptive import AdaptiveOrchestrationEngine, OrchestrationTrace

logger = logging.getLogger("orion.expansion.engine")


class OrionExpansionEngine:
    """
    Advanced Autonomous Scientific Intelligence Expansion Layer.
    Integrates: MCP · Kafka · Swarm · HGFC · QIPSR · Analytics · Graph-native.
    """

    def __init__(self, cfg: Optional[ExpansionConfig] = None) -> None:
        self.cfg = cfg or ExpansionConfig.from_env()
        self.orchestration = AdaptiveOrchestrationEngine(self.cfg)
        self.multimodal = MultimodalScientificPipeline(self.cfg)
        self.telemetry = ExpansionTelemetryHub(self.cfg)
        self.analytics = DistributedAnalyticsEngine(self.cfg)
        self.graph_native = GraphNativeScientificEngine(self.cfg)

    async def on_workflow_start(
        self,
        *,
        topic: str,
        workflow_id: str,
        ontology_lock: Optional[Dict[str, Any]] = None,
        routed_agents: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        span = self.telemetry.start_span("expansion.workflow_start", workflow_id=workflow_id)
        out: Dict[str, Any] = {"workflow_id": workflow_id, "topic": topic}

        if self.cfg.orchestration_rl_enabled and routed_agents:
            out["agent_selection"] = self.orchestration.select_agents(
                routed_agents, workflow_id=workflow_id, topic=topic
            )

        if self.cfg.domain_swarms_enabled:
            out["domain_swarms"] = match_domain_swarms(ontology_lock or {}, topic)

        self.telemetry.end_span(span, topic=topic[:80])
        await self.telemetry.emit_kafka(
            "expansion.workflow.start",
            {"workflow_id": workflow_id, "topic": topic, **out},
        )
        return out

    async def on_literature_ready(
        self,
        *,
        topic: str,
        workflow_id: str,
        ranked_refs: List[Dict[str, Any]],
        ontology_lock: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        span = self.telemetry.start_span("expansion.literature", workflow_id=workflow_id)
        out: Dict[str, Any] = {}

        if self.cfg.analytics_enabled and ranked_refs:
            out["analytics"] = self.analytics.run_analytics_bundle(ranked_refs, topic=topic)

        if self.cfg.graph_native_enabled:
            out["graphrag"] = await self.graph_native.graphrag_retrieve(
                topic=topic,
                ranked_refs=ranked_refs,
                ontology_lock=ontology_lock,
                workflow_id=workflow_id,
            )

        self.telemetry.end_span(span, ref_count=len(ranked_refs))
        await self.telemetry.emit_kafka("expansion.literature.ready", {"workflow_id": workflow_id, **out})
        return out

    async def on_semantic_collapse(
        self,
        *,
        semantic_collapse: Dict[str, Any],
        ontology_lock: Dict[str, Any],
        workflow_id: str = "",
    ) -> Dict[str, Any]:
        branches = semantic_collapse.get("branches") or semantic_collapse.get("hypotheses") or []
        if isinstance(branches, list) and branches and isinstance(branches[0], dict):
            pruned = self.orchestration.prune_branches(branches)
        else:
            pruned = {"kept": branches, "pruned_count": 0}
        return {"branch_pruning": pruned, "workflow_id": workflow_id}

    async def on_complete(
        self,
        *,
        workflow_id: str,
        topic: str,
        profiling: Optional[Dict[str, Any]] = None,
        result_payload: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        span = self.telemetry.start_span("expansion.complete", workflow_id=workflow_id)
        stages = (profiling or {}).get("stage_seconds") or {}
        opt = self.orchestration.optimize_workflow_plan(list(stages.keys()), profiling)

        traces = [
            OrchestrationTrace(
                workflow_id=workflow_id,
                topic=topic,
                stage=k,
                latency_ms=float(v) * 1000 if isinstance(v, (int, float)) else 0,
            )
            for k, v in stages.items()
        ]
        learning = self.orchestration.learn_from_run(traces)

        snap = self.telemetry.record_workflow_snapshot(
            workflow_id,
            stages=stages,
            uncertainty_trace=[],
        )
        self.telemetry.end_span(span)
        await self.telemetry.emit_kafka(
            "expansion.workflow.complete",
            {
                "workflow_id": workflow_id,
                "optimization": opt,
                "learning": learning,
                "replay_id": workflow_id if self.cfg.workflow_replay_enabled else None,
            },
        )
        return {
            "workflow_optimization": opt,
            "orchestration_learning": learning,
            "telemetry_snapshot": snap,
            "dashboard": self.telemetry.dashboard_metrics(),
        }

    def health(self) -> Dict[str, Any]:
        from orion_expansion.capabilities import get_capabilities

        caps = get_capabilities()
        return {
            "enabled": expansion_enabled(),
            "capabilities": caps.summary(),
            "orchestration_backend": caps.best_orchestration_backend(),
            "analytics_backend": self.analytics._backend,
            "components": {
                "orchestration": self.orchestration.snapshot(),
                "multimodal": self.multimodal.capabilities(),
                "telemetry": self.telemetry.dashboard_metrics(),
                "analytics": {
                    "backend": self.analytics._backend,
                    "configured": self.cfg.analytics_backend,
                },
                "graph_native": self.graph_native.build_knowledge_graph_schema(),
                "domain_swarms_count": len(
                    __import__(
                        "orion_expansion.domain_swarms.registry",
                        fromlist=["DOMAIN_SWARM_REGISTRY"],
                    ).DOMAIN_SWARM_REGISTRY
                ),
            },
        }
