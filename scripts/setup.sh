#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ARTIFACT_DIR="$ROOT/gepa-artifact"
VENV_DIR="$ROOT/.venv"
ARTIFACT_URL="https://github.com/gepa-ai/gepa-artifact.git"

command -v git >/dev/null 2>&1 || { echo "Install git: sudo apt update && sudo apt install -y git"; exit 1; }
command -v curl >/dev/null 2>&1 || { echo "Install curl: sudo apt install -y curl"; exit 1; }

if ! command -v uv >/dev/null 2>&1; then
  echo "Installing uv..."
  curl -LsSf https://astral.sh/uv/install.sh | sh
  export PATH="$HOME/.local/bin:$PATH"
fi

if [ ! -d "$ARTIFACT_DIR/.git" ]; then
  [ ! -e "$ARTIFACT_DIR" ] || { echo "ERROR: $ARTIFACT_DIR exists but is not a Git repository."; exit 1; }
  echo "Cloning official GEPA research artifact..."
  git clone "$ARTIFACT_URL" "$ARTIFACT_DIR"
else
  echo "Using existing official artifact checkout: $ARTIFACT_DIR"
fi

# The upstream setup script clones two pinned research forks. Avoid running it
# over existing clones because its original commands are intentionally unchanged.
DSPY_DIR="$ARTIFACT_DIR/gepa_artifact/utils/dspy"
ARBOR_DIR="$ARTIFACT_DIR/gepa_artifact/utils/arbor"
if [ ! -d "$DSPY_DIR/.git" ] && [ ! -d "$ARBOR_DIR/.git" ]; then
  echo "Running the official artifact setup script for its pinned DSPy and Arbor forks..."
  (cd "$ARTIFACT_DIR" && bash setup_gepa_repo.sh)
elif [ -d "$DSPY_DIR/.git" ] && [ -d "$ARBOR_DIR/.git" ]; then
  echo "Pinned DSPy and Arbor checkouts already exist; leaving them unchanged."
else
  echo "ERROR: Only one of the pinned DSPy/Arbor repositories exists."
  echo "Inspect $DSPY_DIR and $ARBOR_DIR; do not overwrite a partial checkout automatically."
  exit 1
fi

# Reuse the root-level Python 3.11 virtual environment.
if [ ! -x "$VENV_DIR/bin/python" ]; then
  echo "Creating root virtual environment with Python 3.11..."
  uv venv --python 3.11 "$VENV_DIR"
fi

VENV_PYTHON="$VENV_DIR/bin/python"
"$VENV_PYTHON" -c 'import sys; assert sys.version_info[:2] == (3, 11), f"Expected Python 3.11, got {sys.version}"'

echo "Installing official artifact dependencies into: $VENV_DIR"
UV_PROJECT_ENVIRONMENT="$VENV_DIR" uv sync --project "$ARTIFACT_DIR"

echo
echo "Setup complete."
echo "Activate from the launcher root with:"
echo "  cd \"$ROOT\""
echo "  source .venv/bin/activate"
echo "Verify with: python --version && which python"
