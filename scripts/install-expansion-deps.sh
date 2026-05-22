#!/usr/bin/env bash
# Install all ORION Expansion Layer optional dependencies (production profile).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

echo "Installing core requirements..."
pip install --upgrade pip
pip install -r requirements.txt

echo "Installing expansion optional stack (may take 10–20 min)..."
pip install -r requirements-expansion.txt

echo ""
echo "Verifying expansion capabilities..."
python3 -c "
from orion_expansion.capabilities import get_capabilities
import json
print(json.dumps(get_capabilities().summary(), indent=2))
"

echo ""
echo "Done. Set ORION_EXPANSION_ENABLED=true and rebuild backend:"
echo "  bash scripts/docker-rebuild-backend.sh"
