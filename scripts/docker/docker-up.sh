#!/usr/bin/env bash
# Start ORION: Kafka + Backend + Frontend
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"

# ---------------------------------------------------------------------------
# Docker env: legacy docker-compose 1.29 breaks on http+docker:// DOCKER_HOST
# and on some user-site Python (requests/urllib3). Force Unix socket + clean env.
# ---------------------------------------------------------------------------
unset DOCKER_CONTEXT DOCKER_TLS_VERIFY DOCKER_CERT_PATH COMPOSE_HTTP_TIMEOUT
if [[ "${DOCKER_HOST:-}" == *"http+docker"* ]] || [[ "${DOCKER_HOST:-}" == *"npipe"* ]]; then
  echo "Note: resetting invalid DOCKER_HOST (${DOCKER_HOST:-})"
  unset DOCKER_HOST
fi
export DOCKER_HOST="${DOCKER_HOST:-unix:///var/run/docker.sock}"
export COMPOSE_DOCKER_CLI_BUILD="${COMPOSE_DOCKER_CLI_BUILD:-1}"

DOCKER=(docker)
if ! docker info >/dev/null 2>&1; then
  DOCKER=(sudo docker)
fi

_has_compose_v2() {
  "${DOCKER[@]}" compose version >/dev/null 2>&1
}

_install_compose_plugin_hint() {
  cat <<'EOF'

Docker Compose v2 plugin is not installed (recommended).
Install it, then re-run this script:

  sudo apt-get update
  sudo apt-get install -y docker-compose-plugin
  docker compose version

EOF
}

run_compose() {
  if _has_compose_v2; then
    env DOCKER_HOST="$DOCKER_HOST" "${DOCKER[@]}" compose "$@"
    return
  fi

  if command -v docker-compose >/dev/null 2>&1; then
    # PYTHONNOUSERSITE avoids ~/.local requests/urllib3 breaking docker-compose 1.29
    local -a compose_env=(env -u DOCKER_CONTEXT DOCKER_HOST="$DOCKER_HOST" PYTHONNOUSERSITE=1)
    if [[ "${DOCKER[0]}" == "sudo" ]]; then
      sudo env -u DOCKER_CONTEXT DOCKER_HOST="$DOCKER_HOST" PYTHONNOUSERSITE=1 \
        docker-compose "$@"
    else
      "${compose_env[@]}" docker-compose "$@"
    fi
    return
  fi

  _install_compose_plugin_hint
  exit 1
}

if ! _has_compose_v2 && ! command -v docker-compose >/dev/null 2>&1; then
  _install_compose_plugin_hint
  exit 1
fi

if ! _has_compose_v2; then
  echo "Using legacy docker-compose (install docker-compose-plugin to avoid http+docker errors)."
fi

echo "Stopping previous stack (Kafka data volume is kept)..."
run_compose down --remove-orphans 2>/dev/null || true

# docker-compose 1.29 + Docker 29.x: "recreate" hits KeyError ContainerConfig — remove explicitly
_orion_containers=(orion-frontend orion-backend orion-kafka orion-kafka-ui orion-redis)
for name in "${_orion_containers[@]}"; do
  "${DOCKER[@]}" rm -f "$name" 2>/dev/null || true
done
# Ghost containers: <hash>_orion-frontend from failed recreates
while IFS= read -r _cid; do
  [[ -n "$_cid" ]] && "${DOCKER[@]}" rm -f "$_cid" || true
done < <("${DOCKER[@]}" ps -aq --filter "name=orion-frontend" 2>/dev/null || true)
run_compose rm -sf frontend backend 2>/dev/null || true

echo "Building images (first run can take 15–30 min for backend deps)..."
run_compose build backend frontend

echo "Starting services..."
if _has_compose_v2; then
  run_compose up -d redis kafka kafka-ui backend frontend
else
  # Legacy compose 1.29: create + start avoids broken recreate (ContainerConfig KeyError)
  run_compose up -d redis kafka kafka-ui
  run_compose up -d backend
  run_compose rm -sf frontend 2>/dev/null || true
  run_compose create frontend
  run_compose start frontend
fi

echo "Waiting for backend API..."
for i in $(seq 1 120); do
  if curl -sf http://127.0.0.1:8000/health >/dev/null 2>&1; then
    echo "Backend is ready."
    break
  fi
  if [ "$i" -eq 120 ]; then
    echo "Backend not ready yet. Check: ${DOCKER[*]} logs orion-backend"
    exit 1
  fi
  sleep 5
done

echo ""
echo "  Frontend:  http://localhost:5173"
echo "  Backend:   http://localhost:8000"
echo "  Kafka UI:  http://localhost:8080"
echo "  Redis:     localhost:6379"
echo "  Neo4j:     Aura (from .env) or local: docker-compose --profile local-neo4j up -d neo4j"
echo "  Databases: docker/DATABASES.md"
echo ""
curl -sf http://127.0.0.1:8000/api/distributed/health | python3 -m json.tool 2>/dev/null | head -8 || true
