#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
UPSTREAM_DIR="$ROOT/upstream-gepa-merge"
UPSTREAM_URL="https://github.com/ChongZZZZ/GEPA_MERGE.git"
command -v git >/dev/null 2>&1 || { echo "Install git first"; exit 1; }
if [ ! -d "$UPSTREAM_DIR/.git" ]; then
  [ ! -e "$UPSTREAM_DIR" ] || { echo "Path exists but is not a Git repository"; exit 1; }
  git clone --depth 1 "$UPSTREAM_URL" "$UPSTREAM_DIR"
fi
cd "$UPSTREAM_DIR"
bash experiments/setup.sh
