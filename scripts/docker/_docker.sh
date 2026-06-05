#!/usr/bin/env bash
# Resolve docker command (plain or sudo). Source from other scripts: . "$ROOT/scripts/_docker.sh"
resolve_orion_docker() {
  unset DOCKER_CONTEXT DOCKER_TLS_VERIFY DOCKER_CERT_PATH COMPOSE_HTTP_TIMEOUT 2>/dev/null || true
  if [[ "${DOCKER_HOST:-}" == *"http+docker"* ]] || [[ "${DOCKER_HOST:-}" == *"npipe"* ]]; then
    unset DOCKER_HOST
  fi
  export DOCKER_HOST="${DOCKER_HOST:-unix:///var/run/docker.sock}"

  if ! command -v docker >/dev/null 2>&1; then
    return 1
  fi
  if docker info >/dev/null 2>&1; then
    ORION_DOCKER=(docker)
    return 0
  fi
  if sudo docker info >/dev/null 2>&1; then
    ORION_DOCKER=(sudo docker)
    return 0
  fi
  return 1
}

orion_tcp_open() {
  local host="$1" port="$2"
  (echo >/dev/tcp/"$host"/"$port") 2>/dev/null
}

orion_wait_tcp() {
  local host="$1" port="$2" label="${3:-port}" max="${4:-90}"
  local i
  for i in $(seq 1 "$max"); do
    if orion_tcp_open "$host" "$port"; then
      return 0
    fi
    sleep 1
  done
  echo "ERROR: ${label} ${host}:${port} not accepting connections after ${max}s." >&2
  return 1
}

orion_kafka_container_id() {
  if [[ -z "${ORION_DOCKER[*]:-}" ]]; then
    return 1
  fi
  local name
  name="$("${ORION_DOCKER[@]}" ps --filter "publish=9092" --format '{{.Names}}' 2>/dev/null | head -1)"
  [[ -n "$name" ]] || name="$("${ORION_DOCKER[@]}" ps --format '{{.Names}}' 2>/dev/null | grep -E 'orion-kafka$|_orion-kafka$' | head -1)"
  [[ -n "$name" ]] || return 1
  printf '%s' "$name"
}

orion_kafka_broker_ready() {
  local max="${1:-60}"
  local cid i
  if ! orion_wait_tcp 127.0.0.1 9092 "Kafka" "$max"; then
    return 1
  fi
  cid="$(orion_kafka_container_id || true)"
  if [[ -z "$cid" ]]; then
    echo "WARN: Kafka port open but no docker container found (non-docker broker?)." >&2
    return 0
  fi
  for i in $(seq 1 "$max"); do
    if "${ORION_DOCKER[@]}" exec "$cid" /opt/kafka/bin/kafka-broker-api-versions.sh \
      --bootstrap-server localhost:9092 >/dev/null 2>&1; then
      return 0
    fi
    sleep 2
  done
  echo "ERROR: Kafka container ${cid} is up but broker API is not ready." >&2
  return 1
}
