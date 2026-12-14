#!/usr/bin/env bash
# Daily/resumable IFBench GEPA-MERGE experiment.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
source .venv/bin/activate

if [[ -z "${GEMINI_API_KEY:-}" ]]; then
  echo "ERROR: GEMINI_API_KEY is not set. Run: source ~/.bashrc" >&2
  exit 1
fi

RUN_DIR="$ROOT/results/ifbench_gepa_merge_8_5_5"
mkdir -p "$RUN_DIR"
RESUME_FLAG=""
if [[ "${1:-}" == "--resume" ]]; then
  RESUME_FLAG="--resume"
elif [[ -e "$RUN_DIR/gepa_state.bin" ]]; then
  echo "Checkpoint exists. To continue the SAME run, use: $0 --resume" >&2
  exit 2
fi

python scripts/run_ifbench_gepa_merge_gemini.py \
  --model "gemini/gemini-3.5-flash-lite" \
  --max-metric-calls 120 \
  --train-size 8 --val-size 5 --test-size 5 \
  --max-merge-invocations 2 \
  --num-threads 1 --max-tokens 2048 \
  --min-request-interval 6 --max-transient-retries 4 \
  --seed 0 \
  --stop-on-quota \
  --run-dir "$RUN_DIR" \
  ${RESUME_FLAG} \
  2>&1 | tee -a "$RUN_DIR.daily_console.log"

echo "Current run directory: $RUN_DIR"
