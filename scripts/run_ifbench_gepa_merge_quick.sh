#!/usr/bin/env bash
# Short, bounded IFBench run using the official IFBench starter program and
# GEPA-MERGE implementation imported by run_ifbench_gepa_merge_gemini.py.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if [[ ! -f ".venv/bin/activate" ]]; then
  echo "ERROR: .venv not found. Run: bash scripts/setup.sh" >&2
  exit 1
fi
# shellcheck disable=SC1091
source .venv/bin/activate

if [[ -z "${GEMINI_API_KEY:-}" ]]; then
  echo "ERROR: GEMINI_API_KEY is not set. Add it to ~/.bashrc, then run: source ~/.bashrc" >&2
  exit 1
fi

STAMP="$(date +%Y%m%d_%H%M%S)"
RUN_DIR="$ROOT/results/ifbench_gepa_merge_quick_$STAMP"
mkdir -p "$RUN_DIR"

echo "Launching a short GEPA-MERGE run on IFBench."
echo "Starter candidate: official IFBenchCoT2StageProgram from gepa-artifact."
echo "Budget: 120 metric calls; train=12, validation=20, test=30; merge invocations=5."
echo "Results: $RUN_DIR"

python scripts/run_ifbench_gepa_merge_gemini.py \
  --model "gemini/gemini-3.5-flash-lite" \
  --max-metric-calls 120 \
  --train-size 12 \
  --val-size 20 \
  --test-size 30 \
  --max-merge-invocations 5 \
  --num-threads 1 \
  --max-tokens 2048 \
  --min-request-interval 6 \
  --max-transient-retries 4 \
  --seed 0 \
  --run-dir "$RUN_DIR" \
  2>&1 | tee "$RUN_DIR.console.log"

echo
echo "Run finished. Main report:"
echo "  $RUN_DIR/summary.json"
echo "Optimization trace:"
echo "  $RUN_DIR/run_log.log"
echo "Metric records:"
echo "  $RUN_DIR/metric_logs/"
echo "Candidate score table:"
echo "  $RUN_DIR/candidates/candidate_scores.csv"
echo "Best candidate:"
echo "  $RUN_DIR/best_candidate/"
