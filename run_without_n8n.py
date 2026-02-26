#!/usr/bin/env python3
"""
ORION runner without n8n webhook stage.
Uses the full pipeline while explicitly disabling workflow execution.
"""

import asyncio
import logging
import sys
import argparse


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger("orion-no-n8n")


async def run_pipeline_without_n8n(topic: str) -> bool:
    try:
        from agents.coordinator_agent import run_research_pipeline

        logger.info("Running ORION without n8n")
        logger.info("Topic: %s", topic)

        final_report = await run_research_pipeline(topic, use_n8n=False)

        print("\n========== FINAL REPORT (NO N8N) ==========\n")
        print(final_report)
        return True
    except Exception as exc:
        logger.error("Execution failed: %s", exc)
        return False


def main() -> int:
    try:
        parser = argparse.ArgumentParser(description="Run ORION pipeline without n8n")
        parser.add_argument(
            "--topic",
            type=str,
            default="machine learning optimization techniques",
            help="Research topic",
        )
        args = parser.parse_args()

        success = asyncio.run(run_pipeline_without_n8n(args.topic))
        return 0 if success else 1
    except KeyboardInterrupt:
        logger.warning("Interrupted by user")
        return 1


if __name__ == "__main__":
    sys.exit(main())
