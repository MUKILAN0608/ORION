#!/usr/bin/env bash
# Start ORION vNext API + React dev server
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

export PYTHONPATH="${ROOT}${PYTHONPATH:+:$PYTHONPATH}"

# Prefer nvm Node (system apt npm is often broken on this image)
export NVM_DIR="${NVM_DIR:-$HOME/.nvm}"
if [[ -s "$NVM_DIR/nvm.sh" ]]; then
  # shellcheck source=/dev/null
  . "$NVM_DIR/nvm.sh"
  nvm use 20 2>/dev/null || nvm use default 2>/dev/null || true
fi

if ! python3 -c "import fastapi" 2>/dev/null; then
  echo "Installing API deps (fastapi, uvicorn)..."
  pip install -q 'fastapi>=0.115.0' 'uvicorn[standard]>=0.32.0' 'pydantic>=2.0.0'
fi

API_PORT="${ORION_API_PORT:-8000}"

if [[ -d frontend/dist ]]; then
  echo "Serving built UI from frontend/dist on port ${API_PORT}"
  ORION_API_PORT="$API_PORT" python3 -m api.main
  exit 0
fi

if ! command -v npm >/dev/null 2>&1; then
  echo "npm not found. Install Node.js/npm, then:"
  echo "  cd frontend && npm install && npm run build"
  echo "Or run dev UI: cd frontend && npm install && npm run dev"
  echo "Starting API only on port ${API_PORT}..."
  ORION_API_PORT="$API_PORT" python3 -m api.main
  exit 0
fi

if [[ ! -d frontend/node_modules ]]; then
  echo "Installing frontend dependencies..."
  (cd frontend && npm install)
fi

trap 'kill 0' EXIT
ORION_API_PORT="$API_PORT" python3 -m api.main &
sleep 1
(cd frontend && npm run dev) &
echo "API:  http://127.0.0.1:${API_PORT}"
echo "UI:   http://127.0.0.1:5173 (proxies /api to API)"
wait
