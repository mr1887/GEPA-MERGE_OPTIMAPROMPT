#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
UPSTREAM_DIR="$ROOT/upstream-gepa-merge"
[ -x "$UPSTREAM_DIR/.venv/bin/python" ] || { echo "Run bash scripts/setup.sh first."; exit 1; }
[ -n "${MODEL:-}" ] || { echo "MODEL is empty; configure .env and source it."; exit 1; }
[ -n "${GEMINI_API_KEY:-}${OPENAI_API_KEY:-}${OPENROUTER_API_KEY:-}${PRIME_API_KEY:-}" ] || { echo "No provider API key found."; exit 1; }
MAX_METRIC_CALLS="${MAX_METRIC_CALLS:-400}"
TRAIN_SIZE="${TRAIN_SIZE:-30}"
VAL_SIZE="${VAL_SIZE:-20}"
SEED="${SEED:-0}"
MERGE_ALGORITHM="${MERGE_ALGORITHM:-original}"
MERGE_START="${MERGE_START:-immediate}"
RUN_NAME="${RUN_NAME:-ifbench_${MERGE_ALGORITHM}_${MERGE_START}_s${SEED}}"
case "$MAX_METRIC_CALLS" in ''|*[!0-9]*) echo "MAX_METRIC_CALLS must be an integer."; exit 1;; esac
[ "$MAX_METRIC_CALLS" -ge 1 ] || { echo "MAX_METRIC_CALLS must be >= 1."; exit 1; }
mkdir -p "$UPSTREAM_DIR/runs"
RUN_DIR="$UPSTREAM_DIR/runs/$RUN_NAME"
echo "Model=$MODEL | IFBench | budget=$MAX_METRIC_CALLS | train/val=$TRAIN_SIZE/$VAL_SIZE"
echo "Merge=$MERGE_ALGORITHM | start=$MERGE_START | seed=$SEED"
echo "Provider API usage may incur charges. Check quota/pricing before continuing."
cd "$UPSTREAM_DIR"
PYTHONPATH=src .venv/bin/python -m experiments.benchmarks.run_dspy \
  --task ifbench --model "$MODEL" --reflection_lm "${REFLECTION_LM:-$MODEL}" \
  --max_metric_calls "$MAX_METRIC_CALLS" --train_size "$TRAIN_SIZE" --val_size "$VAL_SIZE" \
  --use_merge --max_merge_invocations 2 --merge_selection random \
  --merge_algorithm "$MERGE_ALGORITHM" --merge_start "$MERGE_START" \
  --merge_quality --run_dir "$RUN_DIR" --seed "$SEED" 2>&1 | tee "$RUN_DIR.log"
echo "Finished. See $RUN_DIR and $RUN_DIR.log"
