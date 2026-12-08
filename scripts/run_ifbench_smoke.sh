#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export MAX_METRIC_CALLS="${MAX_METRIC_CALLS:-40}"
export TRAIN_SIZE="${TRAIN_SIZE:-10}"
export VAL_SIZE="${VAL_SIZE:-10}"
export RUN_NAME="${RUN_NAME:-ifbench_smoke_s${SEED:-0}}"
exec bash "$ROOT/scripts/run_ifbench.sh"
