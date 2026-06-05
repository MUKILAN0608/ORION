#!/usr/bin/env bash
# ORION React UI (Vite). Proxies /api and /health to backend on 127.0.0.1:8000.
# Start scripts/dev-backend.sh first (or set VITE_API_BASE if API is elsewhere).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT/frontend"
if [[ ! -d node_modules ]]; then
  npm install
fi
exec npm run dev
