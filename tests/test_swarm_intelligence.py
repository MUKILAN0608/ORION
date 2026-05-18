"""Distributed swarm intelligence tests."""

from __future__ import annotations

import os
import unittest

from orion_distributed_core.swarm.clusters import clusters_for_ontology
from orion_distributed_core.swarm.consensus import SemanticVotingEngine
from orion_distributed_core.swarm.coordinator import HierarchicalSwarmCoordinator
from orion_distributed_core.swarm.decomposition import SwarmTaskDecomposer
from orion_distributed_core.swarm.registry import get_swarm_registry


class SwarmIntelligenceTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        os.environ["ORION_SWARM_ENABLED"] = "true"

    async def test_registry_bootstrap(self):
        reg = get_swarm_registry()
        agents = reg.list_agents()
        self.assertGreater(len(agents), 10)

    def test_decomposition_produces_hierarchy(self):
        tasks = SwarmTaskDecomposer().decompose(
            "wf-test",
            "Face recognition with liveness detection",
            ontology_lock={"registry_key": "face_verification", "mission_ontology": {"computer_vision": True}},
        )
        depths = {t.depth for t in tasks}
        self.assertIn(0, depths)
        self.assertGreater(len(tasks), 3)

    def test_semantic_voting_consensus(self):
        engine = SemanticVotingEngine()
        votes = [
            engine.cast_vote("wf", "t1", "a1", "Transformer face verification on LFW benchmark", confidence=0.8),
            engine.cast_vote("wf", "t1", "a2", "Transformer face verification LFW dataset", confidence=0.75),
            engine.cast_vote("wf", "t1", "a3", "Unrelated weather forecasting model", confidence=0.3),
        ]
        result = engine.aggregate(votes)
        self.assertGreater(result.consensus_confidence, 0.4)
        self.assertIn("face", result.winning_hypothesis.lower())

    def test_clusters_for_vision(self):
        clusters = clusters_for_ontology("face_verification", {"computer_vision": True})
        ids = {c.cluster_id for c in clusters}
        self.assertTrue(ids.intersection({"literature_swarm", "evaluation_swarm", "semantic_swarm"}))

    async def test_coordinator_start_and_replay(self):
        coord = HierarchicalSwarmCoordinator()
        wf = await coord.start_swarm_workflow(
            "Test swarm mission on benchmark evaluation",
            ontology_lock={"registry_key": "general_ml", "mission_ontology": {}},
        )
        self.assertTrue(wf.workflow_id.startswith("swarm-"))
        replay = coord.replay_workflow(wf.workflow_id)
        self.assertIsNotNone(replay["workflow"])
        self.assertGreater(len(replay["tasks"]), 0)


if __name__ == "__main__":
    unittest.main()
