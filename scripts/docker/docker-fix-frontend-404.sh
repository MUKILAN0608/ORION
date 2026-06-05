#!/usr/bin/env bash
# Fix 404 on /assets/index-*.js — stale index.html vs rebuilt assets
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"

export DOCKER_HOST="${DOCKER_HOST:-unix:///var/run/docker.sock}"
unset DOCKER_CONTEXT

echo "1) Remove all orion-frontend containers"
docker ps -a --filter "name=orion-frontend" -q | xargs -r docker rm -f
PYTHONNOUSERSITE=1 docker-compose rm -sfv frontend 2>/dev/null || true

echo "2) Fresh frontend build (no cache)"
PYTHONNOUSERSITE=1 docker-compose build --no-cache frontend

echo "3) Start frontend"
bash scripts/docker-restart-frontend.sh
