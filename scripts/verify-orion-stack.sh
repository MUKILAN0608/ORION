#!/usr/bin/env bash
# Verify ORION stack: health, SaaS, expansion, cognition, memory, tests.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
BASE="${ORION_API_BASE:-http://127.0.0.1:8000}"

echo "ORION stack verification @ $BASE"
echo ""

check() {
  local name="$1" url="$2"
  printf "%-28s " "$name"
  if out=$(curl -sf -m 120 "$url" 2>&1); then
    echo "OK"
    if [[ "${VERBOSE:-}" == "1" ]]; then
      echo "$out" | python3 -m json.tool 2>/dev/null | head -20 || echo "$out" | head -c 400
    fi
    return 0
  else
    echo "FAIL"
    echo "  $out"
    return 1
  fi
}

failed=0
check "Core health" "$BASE/health" || failed=$((failed+1))
check "SaaS governance" "$BASE/api/saas/health" || failed=$((failed+1))
check "Expansion layer" "$BASE/api/expansion/health" || failed=$((failed+1))
check "Expansion capabilities" "$BASE/api/expansion/capabilities" || failed=$((failed+1))
check "HGFC cognition" "$BASE/api/cognition/health" || failed=$((failed+1))
check "Professional memory" "$BASE/api/memory/health" || failed=$((failed+1))
check "Distributed" "$BASE/api/distributed/health" || failed=$((failed+1))

echo ""
echo "Unit tests..."
if python3 -m unittest tests.test_expansion tests.test_expansion_capabilities tests.test_saas_governance -q 2>&1; then
  echo "Tests: OK"
else
  echo "Tests: FAIL"
  failed=$((failed+1))
fi

echo ""
if [[ "$failed" -eq 0 ]]; then
  echo "All checks passed."
  echo "  UI:       http://localhost:5173"
  echo "  API docs: $BASE/docs"
else
  echo "$failed check(s) failed. Rebuild: bash scripts/docker-rebuild-backend.sh"
  exit 1
fi
