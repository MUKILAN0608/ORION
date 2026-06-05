#!/usr/bin/env bash
# Install Docker Compose v2 plugin (fixes http+docker errors with legacy docker-compose 1.29)
set -euo pipefail

export DOCKER_HOST="${DOCKER_HOST:-unix:///var/run/docker.sock}"
unset DOCKER_CONTEXT

if docker compose version >/dev/null 2>&1; then
  echo "docker compose v2 already installed:"
  docker compose version
  exit 0
fi

if ! command -v apt-get >/dev/null 2>&1; then
  echo "Install docker-compose-plugin manually for your OS."
  echo "See: https://docs.docker.com/compose/install/linux/"
  exit 1
fi

echo "Installing docker-compose-plugin (requires sudo)..."
sudo apt-get update -qq
sudo apt-get install -y docker-compose-plugin

docker compose version
echo "Done. Run: bash scripts/docker-up.sh"
