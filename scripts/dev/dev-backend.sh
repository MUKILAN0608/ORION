#!/usr/bin/env bash
# ORION FastAPI backend (vNext + QIPSR + MCP + swarm + distributed semantic memory).
# Tip: ORION_SEMANTIC_MEMORY_ENABLED=true + ORION_REDIS_URL for ADSM; ORION_KAFKA_ENABLED=false on host.
# Prereq: pip install -r requirements.txt, .env with GEMINI_API_KEY (and optional keys).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
export PYTHONPATH="${PYTHONPATH:-}:$ROOT"
exec uvicorn api.main:app --host "${ORION_API_HOST:-0.0.0.0}" --port "${ORION_API_PORT:-8000}" --reload
