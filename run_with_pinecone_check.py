#!/usr/bin/env python3
"""
Pinecone memory smoke test for ORION.

Checks whether Pinecone-backed memory can store and retrieve a minimal record
using the same memory interface used by the coordinator pipeline.
"""

import argparse
import logging
import sys
import time

from memmory.vector_store import retrieve_context, store_research_cycle


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger("orion-pinecone-check")


def run_pinecone_smoke_check(topic: str) -> bool:
    logger.info("Starting Pinecone memory smoke check")
    logger.info("Topic: %s", topic)

    sample_plan = "Pinecone smoke test plan"
    sample_report = "Pinecone smoke test report"
    sample_evaluation = {"quality_score": 1.0, "status": "smoke-check"}

    stored = store_research_cycle(
        topic=topic,
        report=sample_report,
        plan=sample_plan,
        evaluation=sample_evaluation,
    )

    if not stored:
        logger.error(
            "Store step failed. Check `PINECONE_API_KEY` and `pinecone` installation in this environment."
        )
        return False

    context = retrieve_context(topic=topic, top_k=3)
    if not context.strip():
        logger.error("Retrieve step failed: no context returned from Pinecone.")
        return False

    logger.info("Pinecone roundtrip successful")
    print("\n========== PINECONE MEMORY CHECK ==========")
    print("Status: PASS")
    print(f"Topic: {topic}")
    print("Retrieved Context Preview:")
    print(context[:500])
    print("===========================================\n")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Run ORION Pinecone memory smoke check")
    parser.add_argument(
        "--topic",
        type=str,
        default=f"pinecone-smoke-{int(time.time())}",
        help="Topic key used for store/retrieve roundtrip",
    )
    args = parser.parse_args()

    ok = run_pinecone_smoke_check(args.topic)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
