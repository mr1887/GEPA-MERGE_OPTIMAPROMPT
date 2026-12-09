#!/usr/bin/env bash
# Short, bounded IFBench run using the official IFBench starter program and
# the GEPA-MERGE implementation imported by run_ifbench_gepa_merge_gemini.py.
set -euo pipefail

cd "$(dirname "$0")/.."

if [[ ! -f ".venv/bin/activate" ]]; then
  echo "ERROR: .venv not found. Run the repository setup first." >&2
  exit 1
fi
# shellcheck disable=SC1091
source .venv/bin/activate

if [[ -z "${GEMINI_API_KEY:-}" ]]; then
  echo "ERROR: GEMINI_API_KEY is not set. Add it to ~/.bashrc, then open a new terminal." >&2
  exit 1
fi

STAMP="$(date +%Y%m%d_%H%M%S)"
RUN_DIR="results/ifbench_gepa_merge_quick_${STAMP}"
mkdir -p results

echo "Launching a short GEPA-MERGE run on IFBench."
echo "Starter candidate: official IFBenchCoT2StageProgram from gepa-artifact."
echo "Budget: 20 metric calls; train=3, validation=5, test=10; merge invocations=2."
echo "Results will be saved to: ${RUN_DIR}"

python scripts/run_ifbench_gepa_merge_gemini.py \
  --model "gemini/gemini-3.5-flash-lite" \
  --max-metric-calls 20 \
  --train-size 3 \
  --val-size 5 \
  --test-size 10 \
  --max-merge-invocations 2 \
  --num-threads 1 \
  --max-tokens 2048 \
  --min-request-interval 6 \
  --max-transient-retries 4 \
  --seed 0 \
  --run-dir "${RUN_DIR}" \
  2>&1 | tee "${RUN_DIR}.console.log"

echo
echo "Run finished. Main report:"
echo "  ${RUN_DIR}/summary.json"
echo "Optimization trace:"
echo "  ${RUN_DIR}/run_log.log"
echo "Metric records:"
echo "  ${RUN_DIR}/metric_logs/"
