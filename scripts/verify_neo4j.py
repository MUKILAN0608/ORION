#!/usr/bin/env python3
"""Verify Neo4j Aura/local connectivity and apply ORION graph constraints."""

from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))


async def main() -> int:
    try:
        from dotenv import load_dotenv

        load_dotenv()
    except ImportError:
        pass

    from orion_semantic_memory.backends.neo4j_client import (
        ensure_neo4j_schema,
        neo4j_settings_from_env,
        ping_neo4j,
    )

    cfg = neo4j_settings_from_env()
    print("URI:", cfg["uri"].split("?")[0] if cfg["uri"] else "(not set)")
    print("User:", cfg["user"] or "(not set)")

    status = await ping_neo4j()
    print(json.dumps(status, indent=2))
    if not status.get("connected"):
        return 1

    schema_ok = await ensure_neo4j_schema()
    print("Schema constraints:", "OK" if schema_ok else "skipped/failed")
    return 0 if status.get("connected") else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
