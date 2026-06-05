#!/usr/bin/env bash
exec "$(dirname "$0")/docker/docker-up.sh" "$@"
