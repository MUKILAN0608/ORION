#!/usr/bin/env bash
# Start ORION: Kafka + Backend + Frontend
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

unset DOCKER_CONTEXT
export DOCKER_HOST="unix:///var/run/docker.sock"

DOCKER=(docker)
if ! docker info >/dev/null 2>&1; then
  DOCKER=(sudo docker)
fi

run_compose() {
  if "${DOCKER[@]}" compose version >/dev/null 2>&1; then
    "${DOCKER[@]}" compose "$@"
  elif command -v docker-compose >/dev/null 2>&1; then
    if [[ "${DOCKER[0]}" == "sudo" ]]; then
      sudo env DOCKER_HOST="$DOCKER_HOST" docker-compose "$@"
    else
      env DOCKER_HOST="$DOCKER_HOST" docker-compose "$@"
    fi
  else
    echo "Install docker-compose or: sudo apt-get install -y docker-compose-plugin"
    exit 1
  fi
}

echo "Stopping previous stack (Kafka data volume is kept)..."
run_compose down --remove-orphans 2>/dev/null || true

echo "Building images (first run can take 15–30 min for backend deps)..."
run_compose build backend frontend

echo "Starting services..."
run_compose up -d kafka kafka-ui backend frontend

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
echo ""
curl -sf http://127.0.0.1:8000/api/distributed/health | python3 -m json.tool 2>/dev/null | head -8 || true
