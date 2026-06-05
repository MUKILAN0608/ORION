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
  python3 scripts/kafka/init_kafka_topics.py || true
fi

# Redis — required for HGFC quarantine + ADSM episodic memory in Docker
if [ -n "${ORION_REDIS_URL:-}" ]; then
  REDIS_HOSTPORT="${ORION_REDIS_URL#*://}"
  REDIS_HOSTPORT="${REDIS_HOSTPORT%%/*}"
  REDIS_HOST="${REDIS_HOSTPORT%%:*}"
  REDIS_PORT="${REDIS_HOSTPORT##*:}"
  REDIS_PORT="${REDIS_PORT:-6379}"
  echo "Waiting for Redis at ${REDIS_HOST}:${REDIS_PORT}..."
  for i in $(seq 1 60); do
    if nc -z "$REDIS_HOST" "$REDIS_PORT" 2>/dev/null; then
      echo "Redis is reachable."
      break
    fi
    sleep 1
    if [ "$i" -eq 60 ]; then
      echo "Redis not reachable — HGFC/ADSM will use in-memory fallbacks."
    fi
  done
fi

# Neo4j — wait only for local bolt container; Aura (neo4j+s / .databases.neo4j.io) is cloud
if [ "${ORION_SEMMEM_NEO4J:-false}" = "true" ] || [ "${ORION_HGFC_NEO4J:-false}" = "true" ]; then
  NEO4J_URI="${ORION_NEO4J_URI:-}"
  if echo "$NEO4J_URI" | grep -qE 'neo4j\+s://|\.databases\.neo4j\.io'; then
    echo "Neo4j Aura configured ($NEO4J_URI) — skipping local port wait."
  else
    NEO4J_HOSTPORT="${NEO4J_URI#*://}"
    NEO4J_HOSTPORT="${NEO4J_HOSTPORT%%/*}"
    NEO4J_HOST="${NEO4J_HOSTPORT%%:*}"
    NEO4J_PORT="${NEO4J_HOSTPORT##*:}"
    NEO4J_PORT="${NEO4J_PORT:-7687}"
    echo "Waiting for Neo4j at ${NEO4J_HOST}:${NEO4J_PORT}..."
    for i in $(seq 1 90); do
      if nc -z "$NEO4J_HOST" "$NEO4J_PORT" 2>/dev/null; then
        echo "Neo4j is reachable."
        break
      fi
      sleep 2
      if [ "$i" -eq 90 ]; then
        echo "Neo4j not reachable — graph layers will use NetworkX in-process only."
      fi
    done
  fi
fi

mkdir -p /data/orion/chroma /data/orion/faiss /data/orion/literature-cache 2>/dev/null || true

exec python3 -m uvicorn api.main:app --host 0.0.0.0 --port 8000
