#!/usr/bin/env python3
"""Pre-create ORION Kafka topics via admin API."""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv

load_dotenv(ROOT / ".env", override=False)

from orion_distributed_core.config import get_config
from orion_distributed_core.kafka.admin.topic_manager import ensure_topics


async def main() -> None:
    cfg = get_config()
    if not cfg.kafka_use_kafka:
        print("Set ORION_KAFKA_ENABLED=true and ORION_KAFKA_BOOTSTRAP in .env")
        sys.exit(1)
    await ensure_topics(cfg)
    print("Topics ensured:", ", ".join(cfg.topics))
    for t in cfg.topics:
        print(f"  DLQ: {t}{cfg.dlq_suffix}")


if __name__ == "__main__":
    asyncio.run(main())
