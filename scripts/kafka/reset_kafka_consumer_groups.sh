#!/usr/bin/env bash
# Reset stuck ORION Kafka consumer groups (fixes "group is rebalancing" / join timeout).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
# shellcheck source=scripts/docker/_docker.sh
. "$ROOT/scripts/docker/_docker.sh"

if ! resolve_orion_docker; then
  echo "ERROR: docker not available"
  exit 1
fi

CID="$(orion_kafka_container_id || true)"
if [[ -z "$CID" ]]; then
  echo "ERROR: orion-kafka container not found. Start: bash scripts/start_kafka.sh"
  exit 1
fi

KAFKA_GROUPS=(
  "orion-distributed-orion-workflow-execution"
  "orion-distributed-orion-telemetry"
  "orion-distributed-orion-agent-outputs"
  "orion-distributed-orion-semantic-events"
)

if curl -sf -m 2 http://127.0.0.1:8000/health >/dev/null 2>&1; then
  echo "WARN: ORION API is still running on :8000 — stop it first (Ctrl+C in start_orion_web.sh)"
  echo "      or: fuser -k 8000/tcp"
  echo "      Active consumers block group deletion (GroupNotEmpty)."
fi

echo "Resetting ORION consumer groups (container ${CID})..."
for G in "${KAFKA_GROUPS[@]}"; do
  echo "  delete group: ${G}"
  "${ORION_DOCKER[@]}" exec "$CID" \
    /opt/kafka/bin/kafka-consumer-groups.sh \
    --bootstrap-server localhost:9092 \
    --delete \
    --group "${G}" 2>&1 || true
done
echo "Done. Restart API: bash scripts/start_orion_web.sh"
