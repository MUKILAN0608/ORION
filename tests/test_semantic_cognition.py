"""Unit tests for HGFC — no Redis/Neo4j/Pinecone required."""

from __future__ import annotations

import os
import unittest


def _test_hgfc_config(**overrides):
    from orion_semantic_cognition.config import HGFCConfig

    base = dict(
        enabled=True,
        schema_version="1",
        collision_threshold=0.72,
        recursive_risk_threshold=0.65,
        originality_min_score=0.38,
        quarantine_required=True,
        vector_top_k=8,
        graph_expand_hops=2,
        graph_expand_limit=30,
        hybrid_max_context_tokens=400,
        isolate_generated_novelty=True,
        allow_shared_scientific_ingest=True,
        use_neo4j_scientific=False,
        neo4j_uri="",
        neo4j_user="",
        neo4j_password="",
        graph_max_nodes=1000,
        novelty_decay_half_life_days=30.0,
        force_sparse_on_collision=True,
        swarm_ttl_seconds=60,
        prefer_over_adsm=True,
        otel_spans=False,
        telemetry_enabled=False,
        use_sentence_transformers=False,
        embedding_dim=64,
        use_faiss_collision_index=False,
        max_retries=2,
        retry_backoff_ms=50,
        rerank_vector_weight=0.55,
        rerank_graph_weight=0.45,
        enable_interdisciplinary_bridges=True,
        governance_tier_monitor_threshold=0.55,
    )
    base.update(overrides)
    return HGFCConfig(**base)


class TestNoveltyFingerprint(unittest.TestCase):
    def test_fingerprint_stable_hash(self):
        from orion_semantic_cognition.novelty.fingerprint import build_fingerprint

        fp1 = build_fingerprint(
            text="Novel hydrological transformer for flood peaks",
            user_id="u1",
            workflow_id="wf1",
            graph_expansion=[{"node_id": "paper:1", "relation": "cites"}],
            use_transformers=False,
        )
        fp2 = build_fingerprint(
            text="Novel hydrological transformer for flood peaks",
            user_id="u1",
            workflow_id="wf1",
            graph_expansion=[{"node_id": "paper:1", "relation": "cites"}],
            use_transformers=False,
        )
        self.assertEqual(fp1.semantic_fingerprint, fp2.semantic_fingerprint)
        self.assertTrue(fp1.novelty_id)
        self.assertGreaterEqual(fp1.semantic_entropy, 0.0)

    def test_different_text_different_fingerprint(self):
        from orion_semantic_cognition.novelty.fingerprint import build_fingerprint

        a = build_fingerprint(
            text="Alpha hypothesis",
            user_id="u",
            workflow_id="w",
            graph_expansion=[],
            use_transformers=False,
        )
        b = build_fingerprint(
            text="Beta hypothesis entirely different",
            user_id="u",
            workflow_id="w",
            graph_expansion=[],
            use_transformers=False,
        )
        self.assertNotEqual(a.semantic_fingerprint, b.semantic_fingerprint)


class TestNoveltyGovernance(unittest.TestCase):
    def test_collision_detects_duplicate(self):
        from orion_semantic_cognition.novelty.fingerprint import build_fingerprint
        from orion_semantic_cognition.novelty.governance import NoveltyGovernanceEngine
        from orion_semantic_cognition.models import GovernanceTier

        cfg = _test_hgfc_config()
        eng = NoveltyGovernanceEngine(cfg)
        fp = build_fingerprint(
            text="Same idea repeated",
            user_id="u1",
            workflow_id="wf",
            graph_expansion=[],
            use_transformers=False,
        )
        prior = build_fingerprint(
            text="Same idea repeated",
            user_id="u1",
            workflow_id="wf2",
            graph_expansion=[],
            use_transformers=False,
        )
        verdict = eng.assess(fp, prior_fps=[prior])
        self.assertGreaterEqual(verdict.collision_probability, cfg.collision_threshold)
        self.assertFalse(verdict.accepted)
        self.assertIn(
            verdict.tier,
            (GovernanceTier.REJECT, GovernanceTier.EXPLORE_SPARSE, GovernanceTier.DIVERGE),
        )


class TestCollisionIndex(unittest.TestCase):
    def test_nearest_collision(self):
        from orion_semantic_cognition.novelty.collision_index import NoveltyCollisionIndex
        from orion_semantic_cognition.novelty.fingerprint import build_fingerprint

        idx = NoveltyCollisionIndex(dim=64, use_faiss=False)
        a = build_fingerprint(
            text="shared concept alpha",
            user_id="u",
            workflow_id="w1",
            graph_expansion=[],
            use_transformers=False,
        )
        b = build_fingerprint(
            text="shared concept alpha",
            user_id="u",
            workflow_id="w2",
            graph_expansion=[],
            use_transformers=False,
        )
        idx.add(a)
        max_sim, hits = idx.nearest_collision(b.novelty_embedding, user_id="u")
        self.assertGreater(max_sim, 0.5)
        self.assertTrue(hits)


class TestGraphTopology(unittest.TestCase):
    def test_bridge_and_metrics(self):
        import networkx as nx

        from orion_semantic_cognition.graph.topology import (
            graph_topology_metrics,
            interdisciplinary_bridge_nodes,
        )

        g = nx.MultiDiGraph()
        g.add_node("c1", kind="concept", label="hydrology")
        g.add_node("p1", kind="paper", label="paper a")
        g.add_node("m1", kind="methodology", label="transformer")
        g.add_edge("p1", "c1", rel="similar_to")
        g.add_edge("p1", "m1", rel="extends")
        metrics = graph_topology_metrics(g)
        self.assertEqual(metrics["nodes"], 3)
        bridges = interdisciplinary_bridge_nodes(g, limit=5)
        self.assertTrue(len(bridges) >= 1)


class TestAnalytics(unittest.TestCase):
    def test_governance_dashboard_empty(self):
        from orion_semantic_cognition.analytics import governance_dashboard

        cfg = _test_hgfc_config()
        dash = governance_dashboard([], cfg)
        self.assertEqual(dash["evolution"]["count"], 0)
        self.assertTrue(dash["recommendations"])


class TestFederatedNamespaces(unittest.TestCase):
    def test_generated_novelty_not_shared_index(self):
        from orion_semantic_cognition.federation.namespaces import realm_allows_vector_ingest
        from orion_semantic_cognition.models import MemoryRealm as MR

        self.assertFalse(realm_allows_vector_ingest(MR.GENERATED_NOVELTY))
        self.assertTrue(realm_allows_vector_ingest(MR.SHARED_SCIENTIFIC, validated=True))


class TestScientificGraph(unittest.IsolatedAsyncioTestCase):
    async def test_ingest_and_traverse(self):
        from orion_semantic_cognition.graph.scientific_graph import ScientificCognitionGraph

        g = ScientificCognitionGraph(_test_hgfc_config())
        n = await g.ingest_literature_refs(
            "hydrology",
            [
                {"paperId": "p1", "title": "Paper A", "year": 2024},
                {"paperId": "p2", "title": "Paper B", "year": 2023},
            ],
            workflow_id="wf-test",
        )
        self.assertGreaterEqual(n, 1)
        self.assertGreaterEqual(g.stats().get("nodes", 0), 2)


class TestHGFCIntegration(unittest.TestCase):
    def test_engine_disabled_by_default(self):
        os.environ.pop("ORION_HGFC_ENABLED", None)
        import orion_semantic_cognition.integration as mod
        from orion_semantic_cognition.integration import get_hgfc_engine

        mod._engine = None
        self.assertIsNone(get_hgfc_engine())


if __name__ == "__main__":
    unittest.main()
