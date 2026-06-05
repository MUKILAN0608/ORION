#!/usr/bin/env bash
# Backward-compatible entry — see scripts/docker/
# shellcheck source=scripts/docker/_docker.sh
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
. "$ROOT/scripts/docker/_docker.sh"
