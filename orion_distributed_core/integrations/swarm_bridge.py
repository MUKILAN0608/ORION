"""Swarm ↔ vNext / LangGraph / MCP / QIPSR integration."""

from __future__ import annotations

import logging
from typing import Any, Dict, Optional

from orion_distributed_core.config import get_config
from orion_distributed_core.integrations.quantum_nlp.bridge import emit_qipsr_analysis
from orion_distributed_core.integrations.vnext.bridge import VNextDistributedSession
from orion_distributed_core.swarm.coordinator import get_swarm_coordinator
from orion_distributed_core.swarm.models import SwarmWorkflow

logger = logging.getLogger("orion.integrations.swarm")


class SwarmVNextSession:
    """
    Extends vNext distributed session with hierarchical swarm execution.
    Does not replace vNext — runs parallel swarm evidence gathering.
    """

    def __init__(self, vnext_session: VNextDistributedSession):
        self.vnext = vnext_session
        self.coordinator = get_swarm_coordinator()
        self.swarm_workflow: Optional[SwarmWorkflow] = None

    @property
    def workflow_id(self) -> str:
        return self.vnext.workflow_id

    async def on_mission_locked(
        self,
        ontology_lock: Dict[str, Any],
        semantic_collapse: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        cfg = get_config()
        if not cfg.swarm_enabled:
            return {}
        self.swarm_workflow = await self.coordinator.start_swarm_workflow(
            self.vnext.topic,
            parent_workflow_id=self.vnext.workflow_id,
            ontology_lock=ontology_lock,
            semantic_collapse=semantic_collapse or {},
        )
        await self.vnext.on_stage(
            "swarm_initialized",
            {"swarm_workflow_id": self.swarm_workflow.workflow_id},
        )
        return {"swarm_workflow_id": self.swarm_workflow.workflow_id}

    async def run_swarm_evidence_pass(
        self,
        *,
        qipsr_analysis: Optional[Dict[str, Any]] = None,
        sandbox_context: str = "",
    ) -> Dict[str, Any]:
        if not self.swarm_workflow:
            return {}
        if qipsr_analysis:
            self.swarm_workflow.semantic_collapse = {
                **self.swarm_workflow.semantic_collapse,
                **qipsr_analysis,
            }
            await emit_qipsr_analysis(
                self.vnext.workflow_id,
                qipsr_analysis,
                query=self.vnext.topic,
            )
        result = await self.coordinator.execute_swarm(
            self.swarm_workflow.workflow_id,
            sandbox_context=sandbox_context,
        )
        try:
            from orion_semantic_cognition.integration import hgfc_record_swarm

            await hgfc_record_swarm(
                self.vnext.workflow_id,
                {
                    "swarm_workflow_id": self.swarm_workflow.workflow_id,
                    "result": result,
                    "ephemeral": True,
                },
            )
        except Exception:
            pass
        try:
            from orion_semantic_memory.integration import record_swarm_memory_share

            await record_swarm_memory_share(
                parent_workflow_id=self.vnext.workflow_id,
                swarm_workflow_id=self.swarm_workflow.workflow_id,
                swarm_result=result,
            )
        except Exception:
            pass
        await self.vnext.on_stage("swarm_completed", {"confidence": result.get("collaborative_reasoning", {}).get("mean_confidence")})
        return result

    def attach_to_vnext_result(self, result: Dict[str, Any], swarm_result: Dict[str, Any]) -> None:
        result.setdefault("distributed", {})
        if isinstance(result["distributed"], dict):
            result["distributed"]["swarm"] = {
                "swarm_workflow_id": self.swarm_workflow.workflow_id if self.swarm_workflow else None,
                "collaborative_reasoning": swarm_result.get("collaborative_reasoning"),
                "consensus": swarm_result.get("consensus"),
                "telemetry": swarm_result.get("telemetry"),
            }


def attach_swarm_to_qipsr_graph() -> bool:
    """Wrap QIPSR LangGraph convergence node with swarm consensus hook."""
    try:
        from orion_distributed_core.integrations.langgraph.bridge import wrap_langgraph_node
        import semantic_engine.langgraph.nodes as nodes

        if getattr(nodes, "_swarm_wrapped", False):
            return True

        original = nodes.node_semantic_convergence

        async def _swarm_convergence(state: Dict[str, Any]) -> Dict[str, Any]:
            import inspect

            if inspect.iscoroutinefunction(original):
                out = await original(state)
            else:
                import asyncio

                out = await asyncio.to_thread(original, state)
            if not isinstance(out, dict):
                out = dict(state)
            cfg = get_config()
            wf_id = str(state.get("workflow_id") or "qipsr-default")
            if cfg.swarm_enabled:
                coord = get_swarm_coordinator()
                votes = []
                for hyp in (out.get("hypothesis_influence") or state.get("hypothesis_influence") or [])[:5]:
                    text = hyp.get("text", "") if isinstance(hyp, dict) else str(hyp)
                    if text:
                        votes.append(
                            coord.voting.cast_vote(
                                wf_id,
                                str(state.get("task_id", "qipsr")),
                                "qipsr_branch",
                                text,
                                confidence=float(hyp.get("probability", 0.5)) if isinstance(hyp, dict) else 0.5,
                            )
                        )
                if votes:
                    consensus = coord.voting.aggregate(votes)
                    out["swarm_consensus"] = consensus.model_dump(mode="json")
            return out

        nodes.node_semantic_convergence = wrap_langgraph_node(
            _swarm_convergence, node_id="semantic_convergence_swarm"
        )
        nodes._swarm_wrapped = True
        return True
    except Exception as exc:
        logger.warning("attach_swarm_to_qipsr_graph skipped: %s", exc)
        return False
