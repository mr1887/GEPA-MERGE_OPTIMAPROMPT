#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ARTIFACT_DIR="${1:-$ROOT/gepa-artifact}"
PYTHON="$ROOT/.venv/bin/python"

fail() { echo "CHECK FAILED: $*" >&2; exit 1; }

[ -d "$ARTIFACT_DIR/.git" ] || fail "Official gepa-ai/gepa-artifact checkout not found at: $ARTIFACT_DIR"
[ -f "$ARTIFACT_DIR/pyproject.toml" ] || fail "Artifact pyproject.toml is missing."
[ -x "$PYTHON" ] || fail "Root virtual environment not found at $ROOT/.venv. Run: bash scripts/setup.sh"

echo "Python:"
"$PYTHON" --version
echo
echo "Checking core imports..."
(
  cd "$ARTIFACT_DIR"
  "$PYTHON" - <<'PY'
import dspy
from gepa_artifact.gepa.gepa import GEPA
print("dspy:", getattr(dspy, "__version__", "installed"))
print("GEPA import: OK")
PY
)

echo
echo "Checking experiment configuration..."
grep -q '"GEPA-MERGE"' "$ARTIFACT_DIR/scripts/experiment_configs.py" || fail "GEPA-MERGE entry not found in scripts/experiment_configs.py"
[ -f "$ARTIFACT_DIR/scripts/generate_launch_commands.py" ] || fail "Experiment command generator is missing."

echo "Environment check passed. This does not launch an experiment or validate API credentials."
