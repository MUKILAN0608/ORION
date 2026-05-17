#!/usr/bin/env bash
set -euo pipefail

MARKER="/app/.docker-deps-installed"
if [ ! -f "$MARKER" ]; then
  echo "First start: installing Python dependencies (one-time, ~5–15 min)..."
  pip install --upgrade pip
  pip install -r /app/requirements.txt
  touch "$MARKER"
  echo "Dependencies installed."
fi

exec /app/docker/backend/entrypoint.sh
