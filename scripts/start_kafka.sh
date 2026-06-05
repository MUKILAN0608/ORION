#!/usr/bin/env bash
# Backward-compatible entry — see scripts/kafka/
exec "$(dirname "$0")/kafka/start_kafka.sh" "$@"
