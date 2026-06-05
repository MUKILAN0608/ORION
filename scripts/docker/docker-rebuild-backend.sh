#!/usr/bin/env bash
# Rebuild and restart ORION backend (SaaS routes, API changes).
# Fixes: docker-compose 1.29 + ~/.local urllib3 → "http+docker" URLSchemeUnknown
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"

unset DOCKER_CONTEXT DOCKER_TLS_VERIFY DOCKER_CERT_PATH
if [[ "${DOCKER_HOST:-}" == *"http+docker"* ]] || [[ "${DOCKER_HOST:-}" == *"npipe"* ]]; then
  echo "Resetting invalid DOCKER_HOST: ${DOCKER_HOST}"
  unset DOCKER_HOST
fi
export DOCKER_HOST="${DOCKER_HOST:-unix:///var/run/docker.sock}"

DOCKER=(docker)
if ! docker info >/dev/null 2>&1; then
  DOCKER=(sudo docker)
fi

run_compose() {
  if "${DOCKER[@]}" compose version >/dev/null 2>&1; then
    env DOCKER_HOST="$DOCKER_HOST" "${DOCKER[@]}" compose "$@"
    return
  fi
  if command -v docker-compose >/dev/null 2>&1; then
    if [[ "${DOCKER[0]}" == "sudo" ]]; then
      sudo env -u DOCKER_CONTEXT DOCKER_HOST="$DOCKER_HOST" PYTHONNOUSERSITE=1 docker-compose "$@"
    else
      env -u DOCKER_CONTEXT DOCKER_HOST="$DOCKER_HOST" PYTHONNOUSERSITE=1 docker-compose "$@"
    fi
    return
  fi
  echo "Install docker-compose-plugin: sudo apt-get install -y docker-compose-plugin"
  exit 1
}

echo "DOCKER_HOST=$DOCKER_HOST"
echo "Building backend..."
run_compose build backend

echo "Restarting backend..."
# docker-compose 1.29 + Docker 29.x: recreate hits KeyError 'ContainerConfig' on old containers.
"${DOCKER[@]}" rm -f orion-backend 2>/dev/null || true
"${DOCKER[@]}" ps -aq --filter "name=orion-backend" | xargs -r "${DOCKER[@]}" rm -f 2>/dev/null || true
if "${DOCKER[@]}" compose version >/dev/null 2>&1; then
  run_compose up -d --no-deps --force-recreate backend
else
  run_compose up -d --no-deps --force-recreate backend
fi

echo "Waiting for /health (cold start can take ~5–6 min: embeddings + Kafka consumers + Neo4j)..."
MAX_WAIT_SEC=420
INTERVAL_SEC=5
for ((elapsed=0; elapsed<MAX_WAIT_SEC; elapsed+=INTERVAL_SEC)); do
  if curl -sf http://127.0.0.1:8000/health >/dev/null 2>&1; then
    echo "Backend ready (${elapsed}s)."
    curl -s http://127.0.0.1:8000/api/saas/health | python3 -m json.tool 2>/dev/null || \
      curl -s http://127.0.0.1:8000/api/saas/health
    exit 0
  fi
  if (( elapsed > 0 && elapsed % 30 == 0 )); then
    echo "  still waiting... ${elapsed}s / ${MAX_WAIT_SEC}s"
  fi
  sleep "$INTERVAL_SEC"
done
echo "Backend not ready after ${MAX_WAIT_SEC}s — check: ${DOCKER[*]} logs orion-backend"
exit 1
