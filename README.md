# GEPA-MERGE / IFBench — Kaggle + Gemini

This repository is a thin launcher/documentation layer. The experiment implementation, IFBench benchmark, GEPA and GEPA-MERGE optimizer are taken from the authors' official research artifact: https://github.com/gepa-ai/gepa-artifact

**Do not replace the official artifact with another GEPA-MERGE implementation.** The notebook clones the official repository at runtime and leaves its algorithm files unchanged.

## Recommended run environment

Use Kaggle Notebook + Gemini API. API inference does not require a Kaggle GPU; enable Internet in notebook settings.

1. Open [`kaggle/GEPA_MERGE_IFBench_Gemini.ipynb`](kaggle/GEPA_MERGE_IFBench_Gemini.ipynb) in Kaggle (upload/import this notebook).
2. In Kaggle, open **Add-ons → Secrets** and create:
   - `GEMINI_API_KEY`: your Google AI Studio key
   - `WANDB_API_KEY`: your Weights & Biases key
3. Enable Internet and run the notebook cells in order.

The notebook:
- clones `gepa-ai/gepa-artifact`;
- runs the artifact's own dependency setup;
- installs LiteLLM for DSPy's Gemini provider;
- creates a separate `run_experiments_gemini.py` compatibility copy which removes only the old OpenAI environment-variable guard; the upstream `run_experiments.py` remains untouched;
- checks imports, benchmark/optimizer indices, and Gemini connectivity.

It intentionally stops before launching paid optimization runs.

## Important experimental dependency

In the official `scripts/experiment_configs.py`, GEPA-MERGE is configured to reuse cache from `MIPROv2-Heavy` and derive its metric-call budget from that optimizer. Therefore GEPA-MERGE is not a standalone first run. Plan a controlled Baseline → MIPROv2-Heavy → GEPA-MERGE sequence with consistent benchmark/program/model/seed, and inspect the generated run paths and cache behavior before spending API quota.

A `--dry_run` reduces the benchmark splits to two examples but still executes model calls; it is not a zero-cost syntax check.

## Credentials and cost

Never commit API keys. Use Kaggle Secrets, not notebook literals or Git-tracked `.env` files. Gemini usage may incur charges after free quota; check current Google AI Studio model availability, quota and pricing before running. W&B may have its own account/usage limits.

## Other files

- `scripts/setup.sh`, `scripts/check_setup.sh`: legacy Ubuntu/WSL setup and validation helpers.
- `RUN_GUIDE.md`: Vietnamese Kaggle workflow.
- Root-level legacy `gepa/` and `utils_ifbench/` directories are not used by the Kaggle notebook; they are retained and not imported.
