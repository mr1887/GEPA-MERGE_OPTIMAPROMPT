#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ARTIFACT_DIR="$ROOT/gepa-artifact"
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

cd "$ARTIFACT_DIR"
echo "Cloning the DSPy and Arbor forks pinned by the artifact setup script..."
bash setup_gepa_repo.sh
echo "Installing dependencies with uv..."
uv sync

echo
echo "Setup complete."
echo "Activate the environment with:"
echo "  cd \"$ARTIFACT_DIR\""
echo "  source .venv/bin/activate"
echo "Then verify with: python --version && which python"
