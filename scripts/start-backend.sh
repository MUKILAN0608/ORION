#!/usr/bin/env bash
# Run ORION backend on the host (connects to Docker Kafka on localhost:9092)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

export ORION_KAFKA_BOOTSTRAP="${ORION_KAFKA_BOOTSTRAP:-localhost:9092}"
export ORION_KAFKA_ENABLED="${ORION_KAFKA_ENABLED:-true}"
export ORION_DISTRIBUTED_ENABLED="${ORION_DISTRIBUTED_ENABLED:-true}"
export ORION_MCP_SERVER_ENABLED="${ORION_MCP_SERVER_ENABLED:-true}"

if [ -f .env ]; then
  set -a
  # shellcheck disable=SC1091
  source .env
  set +a
fi

export ORION_KAFKA_BOOTSTRAP=localhost:9092

echo "Backend → Kafka at $ORION_KAFKA_BOOTSTRAP"
echo "API/MCP → http://127.0.0.1:8000"
python3 scripts/init_kafka_topics.py 2>/dev/null || true
exec python3 -m uvicorn api.main:app --host 0.0.0.0 --port 8000
