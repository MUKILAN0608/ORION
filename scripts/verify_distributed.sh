#!/usr/bin/env bash
# Verify Kafka + MCP after API is running on :8000
set -euo pipefail
BASE="${ORION_PUBLIC_BASE_URL:-http://127.0.0.1:8000}"

echo "=== Distributed health ==="
curl -sf "$BASE/api/distributed/health" | python3 -m json.tool

echo ""
echo "=== MCP server ==="
curl -sf "$BASE/api/mcp/" | python3 -m json.tool

echo ""
echo "=== MCP tools/list ==="
curl -sf -X POST "$BASE/api/mcp" \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' | python3 -m json.tool

echo ""
echo "OK — Kafka + MCP endpoints responding."
