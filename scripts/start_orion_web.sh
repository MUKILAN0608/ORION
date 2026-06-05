#!/usr/bin/env bash
# Start ORION vNext API + React dev server
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

export PYTHONPATH="${ROOT}${PYTHONPATH:+:$PYTHONPATH}"

if [[ -x "$ROOT/.venv/bin/python3" ]]; then
  PYTHON="$ROOT/.venv/bin/python3"
else
  PYTHON="$(command -v python3)"
fi

if [[ -f "$ROOT/.env" ]]; then
  set -a
  # shellcheck source=/dev/null
  source "$ROOT/.env"
  set +a
fi

# Fast local dev only: ORION_LOCAL_DEV_FAST=1 disables Kafka/distributed for quick UI work.
if [[ "${ORION_LOCAL_DEV_FAST:-}" == "1" ]]; then
  export ORION_KAFKA_ENABLED=false
  export ORION_DISTRIBUTED_ENABLED=false
  echo "Fast local dev: Kafka/distributed OFF (unset ORION_LOCAL_DEV_FAST for full stack)"
else
  echo "Full stack: ORION_DISTRIBUTED_ENABLED=${ORION_DISTRIBUTED_ENABLED:-false} ORION_KAFKA_ENABLED=${ORION_KAFKA_ENABLED:-false}"
  if [[ "${ORION_KAFKA_ENABLED:-false}" == "true" ]]; then
    if [[ -x "$ROOT/scripts/kafka/start_kafka.sh" ]]; then
      if ! bash "$ROOT/scripts/kafka/start_kafka.sh"; then
        echo "ERROR: Kafka stack not ready."
        echo "  Fix: sudo systemctl start docker && bash scripts/kafka/start_kafka.sh"
        echo "  Or:  bash scripts/install-docker-compose-plugin.sh"
        if [[ "${ORION_REQUIRE_KAFKA:-true}" == "true" ]]; then
          exit 1
        fi
      else
        if "$PYTHON" "$ROOT/scripts/kafka/init_kafka_topics.py" 2>/dev/null; then
          echo "Kafka topics initialized."
        else
          echo "WARN: init_kafka_topics.py failed (topics may auto-create)."
        fi
      fi
    fi
  fi
fi

# Prefer nvm Node (system apt npm is often broken on this image)
export NVM_DIR="${NVM_DIR:-$HOME/.nvm}"
if [[ -s "$NVM_DIR/nvm.sh" ]]; then
  # shellcheck source=/dev/null
  . "$NVM_DIR/nvm.sh"
  nvm use 20 2>/dev/null || nvm use default 2>/dev/null || true
fi

if ! "$PYTHON" -c "import fastapi" 2>/dev/null; then
  echo "Installing API deps (fastapi, uvicorn)..."
  "$PYTHON" -m pip install -q 'fastapi>=0.115.0' 'uvicorn[standard]>=0.32.0' 'pydantic>=2.0.0'
fi

API_PORT="${ORION_API_PORT:-8000}"
UI_PORT="${ORION_UI_PORT:-5173}"

_free_port() {
  local port="$1"
  if command -v fuser >/dev/null 2>&1; then
    fuser -k "${port}/tcp" 2>/dev/null || true
    sleep 0.5
  fi
}

if [[ "${ORION_FORCE_PORTS:-1}" == "1" ]]; then
  # Avoid legacy docker-compose failures from http+docker:// DOCKER_HOST in IDE shells.
  if [[ "${DOCKER_HOST:-}" == *"http+docker"* ]] || [[ "${DOCKER_HOST:-}" == *"npipe"* ]]; then
    unset DOCKER_HOST
  fi
  export DOCKER_HOST="${DOCKER_HOST:-unix:///var/run/docker.sock}"
  docker stop orion-backend 2>/dev/null || true
  _free_port "$API_PORT"
  _free_port "$UI_PORT"
fi

UI_MODE="${ORION_UI_MODE:-dev}"
if [[ -d frontend/dist && "$UI_MODE" == "production" ]]; then
  echo "Production mode: API + built UI on port ${API_PORT}"
  ORION_API_PORT="$API_PORT" "$PYTHON" -m api.main
  exit 0
fi

if ! command -v npm >/dev/null 2>&1; then
  echo "npm not found. Install Node.js/npm, then:"
  echo "  cd frontend && npm install && npm run build"
  echo "Or run dev UI: cd frontend && npm install && npm run dev"
  echo "Starting API only on port ${API_PORT}..."
  ORION_API_PORT="$API_PORT" "$PYTHON" -m api.main
  exit 0
fi

if [[ ! -d frontend/node_modules ]]; then
  echo "Installing frontend dependencies..."
  (cd frontend && npm install)
fi

_wait_for_api() {
  local i max_wait=90
  if [[ "${ORION_KAFKA_ENABLED:-false}" == "true" && "${ORION_DISTRIBUTED_ENABLED:-false}" == "true" ]]; then
    max_wait=180
  fi
  for i in $(seq 1 "$max_wait"); do
    if curl -sf "http://127.0.0.1:${API_PORT}/health" >/dev/null 2>&1; then
      return 0
    fi
    sleep 1
  done
  return 1
}

trap 'kill 0' EXIT INT TERM
ORION_API_PORT="$API_PORT" "$PYTHON" -m api.main &
if ! _wait_for_api; then
  echo "ERROR: API did not become ready on port ${API_PORT} (check logs above)."
  exit 1
fi
(cd frontend && npm run dev -- --host 127.0.0.1 --port "$UI_PORT") &
echo ""
echo "ORION running:"
echo "  API:  http://127.0.0.1:${API_PORT}/health"
echo "  UI:   http://127.0.0.1:${UI_PORT}  (proxies /api → API)"
echo "  Stop: Ctrl+C"
echo ""
wait
