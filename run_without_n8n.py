#!/usr/bin/env python3
"""
ORION runner with local-only pipeline execution.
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


async def run_pipeline_without_n8n(topic: str, strict_domain_lock: bool = True, user_id: str = "") -> bool:
    try:
        from agents.coordinator_agent import run_research_pipeline

        logger.info("Running ORION pipeline")
        logger.info("Topic: %s", topic)

        final_report = await run_research_pipeline(
            topic,
            user_id=user_id,
            strict_domain_lock=strict_domain_lock,
        )

        print("\n========== FINAL REPORT ==========\n")
        print(final_report)
        return True
    except Exception as exc:
        logger.error("Execution failed: %s", exc)
        return False


def main() -> int:
    try:
        parser = argparse.ArgumentParser(description="Run ORION pipeline")
        parser.add_argument(
            "--topic",
            type=str,
            default="machine learning optimization techniques",
            help="Research topic",
        )
        parser.add_argument(
            "--relaxed-domain-lock",
            action="store_true",
            help="Allow broader cross-domain exploration (default is strict domain lock).",
        )
        parser.add_argument(
            "--user-id",
            type=str,
            default="",
            help="User identifier for isolated memory namespace (recommended for multi-user deployments).",
        )
        args = parser.parse_args()

        success = asyncio.run(
            run_pipeline_without_n8n(
                args.topic,
                strict_domain_lock=not args.relaxed_domain_lock,
                user_id=(args.user_id or "").strip(),
            )
        )
        return 0 if success else 1
    except KeyboardInterrupt:
        logger.warning("Interrupted by user")
        return 1


if __name__ == "__main__":
    sys.exit(main())
