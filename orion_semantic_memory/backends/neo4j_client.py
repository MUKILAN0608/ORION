"""Shared Neo4j client for ORION — Aura (neo4j+s) and local bolt."""

from __future__ import annotations

import asyncio
import logging
import os
from typing import Any, Dict, Optional, Tuple

logger = logging.getLogger("orion.neo4j")

_DRIVER = None
_DRIVER_KEY: Tuple[str, str, str] = ("", "", "")

SCHEMA_STATEMENTS = [
    "CREATE CONSTRAINT orion_scientific_node_id IF NOT EXISTS "
    "FOR (n:OrionScientificNode) REQUIRE n.id IS UNIQUE",
    "CREATE CONSTRAINT orion_memory_node_id IF NOT EXISTS "
    "FOR (n:OrionMemoryNode) REQUIRE n.id IS UNIQUE",
]


def neo4j_settings_from_env() -> Dict[str, str]:
    return {
        "uri": os.getenv("ORION_NEO4J_URI", os.getenv("NEO4J_URI", "")).strip(),
        "user": os.getenv("ORION_NEO4J_USER", os.getenv("NEO4J_USER", "neo4j")).strip(),
        "password": os.getenv("ORION_NEO4J_PASSWORD", os.getenv("NEO4J_PASSWORD", "")).strip(),
    }


def neo4j_enabled_for_adsm() -> bool:
    return os.getenv("ORION_SEMMEM_NEO4J", "false").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def neo4j_enabled_for_hgfc() -> bool:
    return os.getenv("ORION_HGFC_NEO4J", "false").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def get_neo4j_driver(*, force: bool = False):
    """Singleton driver — verifies connectivity on first connect."""
    global _DRIVER, _DRIVER_KEY
    cfg = neo4j_settings_from_env()
    uri, user, password = cfg["uri"], cfg["user"], cfg["password"]
    if not uri or not password:
        return None
    key = (uri, user, password)
    if _DRIVER is not None and _DRIVER_KEY == key and not force:
        return _DRIVER
    try:
        from neo4j import GraphDatabase

        driver = GraphDatabase.driver(uri, auth=(user, password))
        driver.verify_connectivity()
        _DRIVER = driver
        _DRIVER_KEY = key
        logger.info("Neo4j connected: %s (user=%s)", uri.split("?")[0], user)
        return _DRIVER
    except Exception as exc:
        logger.warning("Neo4j connection failed: %s", exc)
        _DRIVER = None
        _DRIVER_KEY = ("", "", "")
        return None


async def close_neo4j_driver() -> None:
    global _DRIVER, _DRIVER_KEY
    if _DRIVER is None:
        return
    try:
        await asyncio.to_thread(_DRIVER.close)
    except Exception:
        pass
    _DRIVER = None
    _DRIVER_KEY = ("", "", "")


async def ping_neo4j() -> Dict[str, Any]:
    """Health probe — returns connected flag and server info."""
    cfg = neo4j_settings_from_env()
    out: Dict[str, Any] = {
        "configured": bool(cfg["uri"] and cfg["password"]),
        "uri": cfg["uri"].split("?")[0] if cfg["uri"] else "",
        "user": cfg["user"],
        "adsm_enabled": neo4j_enabled_for_adsm(),
        "hgfc_enabled": neo4j_enabled_for_hgfc(),
        "connected": False,
    }
    if not out["configured"]:
        out["error"] = "missing ORION_NEO4J_URI or ORION_NEO4J_PASSWORD"
        return out

    def _probe() -> Dict[str, Any]:
        driver = get_neo4j_driver()
        if driver is None:
            return {"connected": False, "error": "driver_unavailable"}
        with driver.session() as session:
            rec = session.run("RETURN 1 AS ok").single()
            return {"connected": bool(rec and rec.get("ok") == 1)}

    try:
        result = await asyncio.to_thread(_probe)
        out.update(result)
    except Exception as exc:
        out["connected"] = False
        out["error"] = str(exc)[:300]
    return out


async def ensure_neo4j_schema() -> bool:
    """Create constraints/indexes on Aura or local Neo4j (idempotent)."""
    if not (neo4j_enabled_for_adsm() or neo4j_enabled_for_hgfc()):
        return False

    def _init() -> bool:
        driver = get_neo4j_driver()
        if driver is None:
            return False
        with driver.session() as session:
            for stmt in SCHEMA_STATEMENTS:
                try:
                    session.run(stmt)
                except Exception as exc:
                    logger.debug("schema stmt skipped: %s — %s", stmt[:40], exc)
        return True

    try:
        ok = await asyncio.to_thread(_init)
        if ok:
            logger.info("Neo4j schema constraints ensured (OrionScientificNode, OrionMemoryNode)")
        return ok
    except Exception as exc:
        logger.warning("Neo4j schema init failed: %s", exc)
        return False
