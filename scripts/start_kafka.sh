#!/usr/bin/env bash
# Start ORION Kafka stack (Docker) and verify broker.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if ! command -v docker >/dev/null 2>&1; then
  echo "Docker not found. Install Docker first."
  exit 1
fi

DOCKER=(docker)
if ! docker info >/dev/null 2>&1; then
  if sudo docker info >/dev/null 2>&1; then
    DOCKER=(sudo docker)
  else
    echo "Docker daemon not running. Try: sudo systemctl start docker"
    exit 1
  fi
fi

if "${DOCKER[@]}" compose version >/dev/null 2>&1; then
  COMPOSE=("${DOCKER[@]}" compose -f docker-compose.kafka.yml)
elif command -v docker-compose >/dev/null 2>&1; then
  if [[ "${DOCKER[0]}" == "sudo" ]]; then
    COMPOSE=(sudo docker-compose -f docker-compose.kafka.yml)
  else
    COMPOSE=(docker-compose -f docker-compose.kafka.yml)
  fi
else
  echo "Install docker-compose."
  exit 1
fi

echo "Starting Kafka (KRaft) + Kafka UI..."
"${COMPOSE[@]}" up -d

echo "Waiting for broker on localhost:9092..."
for i in $(seq 1 90); do
  if "${DOCKER[@]}" exec orion-kafka /opt/kafka/bin/kafka-broker-api-versions.sh --bootstrap-server localhost:9092 >/dev/null 2>&1; then
    echo "Kafka is ready."
    break
  fi
  sleep 2
  if [ "$i" -eq 90 ]; then
    echo "Kafka did not become ready. Logs:"
    "${DOCKER[@]}" logs orion-kafka --tail 40
    exit 1
  fi
done

echo ""
echo "Kafka bootstrap: localhost:9092"
echo "Kafka UI:        http://localhost:8080"
echo "Next: python3 scripts/init_kafka_topics.py"
