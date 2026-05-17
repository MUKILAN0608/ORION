#!/usr/bin/env bash
set -euo pipefail

KAFKA_HOST="${ORION_KAFKA_BOOTSTRAP%%:*}"
KAFKA_PORT="${ORION_KAFKA_BOOTSTRAP##*:}"
KAFKA_PORT="${KAFKA_PORT:-9092}"

if [ "${ORION_KAFKA_ENABLED:-false}" = "true" ]; then
  echo "Waiting for Kafka at ${KAFKA_HOST}:${KAFKA_PORT}..."
  for i in $(seq 1 90); do
    if nc -z "$KAFKA_HOST" "$KAFKA_PORT" 2>/dev/null; then
      echo "Kafka is reachable."
      break
    fi
    sleep 2
    if [ "$i" -eq 90 ]; then
      echo "Kafka not reachable — starting API anyway."
    fi
  done
  python3 scripts/init_kafka_topics.py || true
fi

exec python3 -m uvicorn api.main:app --host 0.0.0.0 --port 8000
