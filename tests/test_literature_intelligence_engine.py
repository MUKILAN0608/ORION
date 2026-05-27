"""Literature intelligence stabilization tests."""

from __future__ import annotations

import os
import unittest
from unittest.mock import patch

from literature_intelligence_engine import (
    hydrate_ranked_references_metadata,
    rank_literature_stabilized,
    resolve_literature_duplicates,
    score_paper_multidimensional,
    stabilize_literature_corpus,
    title_similarity,
)


class LiteratureIntelligenceEngineTests(unittest.TestCase):
    def test_title_similarity_near_duplicate(self):
        a = "Attention Is All You Need"
        b = "attention is all you need"
        self.assertGreaterEqual(title_similarity(a, b), 0.95)

    def test_dedupe_arxiv_journal_variant(self):
        refs = [
            {
                "title": "Deep Learning for Flood Forecasting",
                "year": "2023",
                "venue": "arXiv",
                "credibility_score": 0.4,
                "abstract": "We propose a deep learning model for flood forecasting with RMSE evaluation.",
            },
            {
                "title": "Deep learning for flood forecasting",
                "year": "2023",
                "venue": "Journal of Hydrology",
                "credibility_score": 0.7,
                "abstract": "We propose a deep learning model for flood forecasting with RMSE evaluation on watershed data.",
            },
            {
                "title": "Unrelated air quality study",
                "year": "2022",
                "credibility_score": 0.5,
                "abstract": "PM2.5 prediction using random forest.",
            },
        ]
        out = resolve_literature_duplicates(refs)
        self.assertEqual(out["output_count"], 2)
        self.assertEqual(out["duplicates_removed"], 1)
        kept = out["unique_refs"][0]
        self.assertEqual(kept.get("duplicate_resolution"), "representative")

    def test_scoring_preserves_title_and_metadata(self):
        ref = {
            "title": "Deep Learning for Watershed Flood Forecasting",
            "year": "2024",
            "venue": "IEEE Transactions",
            "citations": "42",
            "url": "https://example.org/paper",
            "abstract": "LSTM forecasting with RMSE on streamflow data.",
        }
        scored = score_paper_multidimensional(ref, "watershed flood forecasting")
        self.assertEqual(scored.get("title"), ref["title"])
        self.assertEqual(str(scored.get("year")), "2024")
        self.assertEqual(scored.get("url"), ref["url"])
        self.assertIn("composite_rank_score", scored)

    def test_hydrate_restores_metadata_from_source(self):
        raw = [
            {
                "title": "Real Paper Title",
                "year": "2023",
                "url": "https://example.org/a",
                "citations": "10",
            }
        ]
        broken = [{"composite_rank_score": 0.35, "relevance_score": 0.35}]
        fixed = hydrate_ranked_references_metadata(broken, raw)
        self.assertEqual(len(fixed), 1)
        self.assertEqual(fixed[0]["title"], "Real Paper Title")

    def test_multidimensional_scoring_prioritizes_benchmark(self):
        with patch.dict(os.environ, {"ORION_LIT_W_SEMANTIC": "0.06", "ORION_LIT_W_BENCHMARK_RIGOR": "0.30"}):
            ref = {
                "title": "Benchmark evaluation on ETT dataset with RMSE and MAE",
                "venue": "NeurIPS",
                "abstract": "We evaluate on ETT with RMSE, MAE, ablation, and code release on github.",
                "mentioned_datasets": ["ETT"],
                "reported_metrics": ["RMSE", "MAE"],
                "methodology_family": "forecasting",
            }
            lock = {
                "registry_key": "forecasting",
                "mission_ontology": {"forecasting_mission": True},
                "benchmark_routing": {
                    "datasets": ["ETT", "ECL"],
                    "metrics": ["RMSE", "MAE"],
                    "forbidden": [],
                },
            }
            scores = score_paper_multidimensional(ref, "electricity load forecasting ETT", ontology_lock=lock)
            self.assertGreater(scores["benchmark_relevance_score"], scores["semantic_similarity_score"])
            self.assertIn("composite_rank_score", scores)

    def test_stabilize_corpus_pipeline(self):
        refs = [
            {
                "title": f"Paper {i} on watershed LSTM forecasting",
                "year": "2023",
                "venue": "IEEE",
                "abstract": f"Watershed LSTM forecasting benchmark RMSE study variant {i}.",
            }
            for i in range(5)
        ]
        refs.append(
            {
                "title": "Paper 0 on watershed LSTM forecasting",
                "year": "2023",
                "venue": "Conference",
                "abstract": "Watershed LSTM forecasting benchmark RMSE study variant 0.",
            }
        )
        bundle = stabilize_literature_corpus(
            "watershed flood forecasting",
            refs,
            ontology_lock={"registry_key": "forecasting", "mission_ontology": {"forecasting_mission": True}},
            strict=False,
        )
        self.assertLessEqual(bundle["ranked_count"], bundle["unique_count"])
        self.assertGreater(bundle["duplicate_resolution"]["duplicates_removed"], 0)

    def test_rank_literature_stabilized_falls_back_without_recursion(self):
        refs = [
            {
                "title": "Adaptive intrusion detection with graph reasoning",
                "year": "2024",
                "venue": "IEEE Transactions on Dependable and Secure Computing",
                "abstract": "Intrusion detection with graph reasoning, uncertainty analysis, and benchmark evaluation.",
                "citations": "12",
            }
        ]
        with patch("literature_intelligence_engine.stabilize_literature_corpus", return_value={"ranked_refs": []}):
            ranked = rank_literature_stabilized(
                "AI-Driven Intrusion Detection and Cyber Threat Intelligence System",
                refs,
                strict=True,
                ontology_lock={"registry_key": "intrusion_detection"},
            )
        self.assertTrue(ranked)
        self.assertEqual(ranked[0]["title"], refs[0]["title"])


if __name__ == "__main__":
    unittest.main()
