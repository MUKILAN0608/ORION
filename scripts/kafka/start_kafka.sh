#!/usr/bin/env bash
# Start ORION Kafka stack (Docker) and verify broker.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"

# Legacy docker-compose 1.29 breaks on http+docker:// DOCKER_HOST (Docker Desktop / IDE env).
unset DOCKER_CONTEXT DOCKER_TLS_VERIFY DOCKER_CERT_PATH COMPOSE_HTTP_TIMEOUT
if [[ "${DOCKER_HOST:-}" == *"http+docker"* ]] || [[ "${DOCKER_HOST:-}" == *"npipe"* ]]; then
  echo "Note: resetting invalid DOCKER_HOST (${DOCKER_HOST})"
  unset DOCKER_HOST
fi
export DOCKER_HOST="${DOCKER_HOST:-unix:///var/run/docker.sock}"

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

KAFKA_NET="${ORION_KAFKA_DOCKER_NETWORK:-orion-kafka-net}"

run_compose() {
  if "${DOCKER[@]}" compose version >/dev/null 2>&1; then
    env DOCKER_HOST="$DOCKER_HOST" "${DOCKER[@]}" compose -f "$ROOT/docker/compose/docker-compose.kafka.yml" "$@"
    return $?
  fi
  if command -v docker-compose >/dev/null 2>&1; then
    if [[ "${DOCKER[0]}" == "sudo" ]]; then
      sudo env -u DOCKER_CONTEXT DOCKER_HOST="$DOCKER_HOST" PYTHONNOUSERSITE=1 \
        docker-compose -f "$ROOT/docker/compose/docker-compose.kafka.yml" "$@"
    else
      env -u DOCKER_CONTEXT DOCKER_HOST="$DOCKER_HOST" PYTHONNOUSERSITE=1 \
        docker-compose -f "$ROOT/docker/compose/docker-compose.kafka.yml" "$@"
    fi
    return $?
  fi
  return 1
}

_start_kafka_docker_run() {
  echo "Using docker run fallback (compose v1 incompatible with this Docker engine)."
  "${DOCKER[@]}" network create "$KAFKA_NET" 2>/dev/null || true
  "${DOCKER[@]}" rm -f orion-kafka orion-kafka-ui 2>/dev/null || true
  "${DOCKER[@]}" volume create orion-kafka-data 2>/dev/null || true

  "${DOCKER[@]}" run -d --name orion-kafka --hostname kafka \
    --network "$KAFKA_NET" \
    -p 9092:9092 \
    -v orion-kafka-data:/var/lib/kafka/data \
    --restart unless-stopped \
    -e KAFKA_NODE_ID=1 \
    -e KAFKA_PROCESS_ROLES=broker,controller \
    -e 'KAFKA_LISTENERS=PLAINTEXT://0.0.0.0:9092,CONTROLLER://0.0.0.0:9093' \
    -e 'KAFKA_ADVERTISED_LISTENERS=PLAINTEXT://localhost:9092' \
    -e KAFKA_CONTROLLER_LISTENER_NAMES=CONTROLLER \
    -e 'KAFKA_LISTENER_SECURITY_PROTOCOL_MAP=CONTROLLER:PLAINTEXT,PLAINTEXT:PLAINTEXT' \
    -e 'KAFKA_CONTROLLER_QUORUM_VOTERS=1@kafka:9093' \
    -e KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR=1 \
    -e KAFKA_TRANSACTION_STATE_LOG_REPLICATION_FACTOR=1 \
    -e KAFKA_TRANSACTION_STATE_LOG_MIN_ISR=1 \
    -e KAFKA_GROUP_INITIAL_REBALANCE_DELAY_MS=0 \
    -e KAFKA_AUTO_CREATE_TOPICS_ENABLE=true \
    -e CLUSTER_ID=orion-kafka-kraft-0001 \
    apache/kafka:3.7.0

  "${DOCKER[@]}" run -d --name orion-kafka-ui \
    --network "$KAFKA_NET" \
    -p 8080:8080 \
    --restart unless-stopped \
    -e KAFKA_CLUSTERS_0_NAME=orion \
    -e KAFKA_CLUSTERS_0_BOOTSTRAPSERVERS=kafka:9092 \
    provectuslabs/kafka-ui:latest
}

echo "Starting Kafka (KRaft) + Kafka UI..."
if ! run_compose up -d --remove-orphans 2>/dev/null; then
  # docker-compose 1.29 + Docker Engine 29 often raises KeyError: ContainerConfig on recreate.
  "${DOCKER[@]}" rm -f orion-kafka orion-kafka-ui 2>/dev/null || true
  if ! run_compose up -d --remove-orphans 2>/dev/null; then
    _start_kafka_docker_run
  fi
fi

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
echo "Next: python3 scripts/kafka/init_kafka_topics.py"
