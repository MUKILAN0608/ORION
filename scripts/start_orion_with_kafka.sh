#!/usr/bin/env bash
# ORION full stack: Docker Kafka + topic init + API + UI
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

unset ORION_LOCAL_DEV_FAST
export ORION_DISTRIBUTED_ENABLED=true
export ORION_KAFKA_ENABLED=true
export ORION_REQUIRE_KAFKA=true

if [[ -f "$ROOT/.env" ]]; then
  set -a
  # shellcheck source=/dev/null
  source "$ROOT/.env"
  set +a
fi

export ORION_DISTRIBUTED_ENABLED=true
export ORION_KAFKA_ENABLED=true
export ORION_REQUIRE_KAFKA=true

echo "=== ORION with Kafka (distributed enabled) ==="
exec bash "$ROOT/scripts/start_orion_web.sh"
