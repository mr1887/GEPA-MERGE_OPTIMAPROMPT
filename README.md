# GEPA-MERGE IFBench Runner

This repository contains a reproducible launcher for the upstream **GEPA-Merge** implementation.

The actual algorithm is maintained upstream at:
- https://github.com/ChongZZZZ/GEPA_MERGE

This repository does not reimplement or modify the algorithm. It clones the upstream repository, installs its pinned environment, and provides a small IFBench smoke-run command.

## Requirements

- Ubuntu 22.04/24.04 or Ubuntu on WSL2
- Git, curl, Python tooling (the setup script installs `uv` if missing)
- An API key and a model supported by LiteLLM/DSPy
- Internet access for cloning and benchmark/dependency downloads

**Cost warning:** the upstream README estimates roughly US$0.50–$1 for its own smoke check with a paid OpenAI model. This launcher uses a much smaller metric-call budget, but that does not guarantee zero cost. Use only a provider/model whose current quota and pricing you have checked. Never commit API keys.

## Quick start

```bash
git clone https://github.com/mr1887/GEPA-MERGE_OPTIMAPROMPT.git
cd GEPA-MERGE_OPTIMAPROMPT
bash scripts/setup.sh
cp .env.example .env
nano .env
```

Edit `.env` with your provider key and model. Then load it and run:

```bash
set -a
source .env
set +a
bash scripts/run_ifbench_smoke.sh
```

The smoke run uses IFBench, a small train/validation subset, 40 metric calls, the original merge algorithm, and immediate merge start. It is a wiring check, not a paper-quality reproduction or a statistically meaningful result.

## Full run

After the smoke run succeeds, you can increase the budget and data sizes:

```bash
MAX_METRIC_CALLS=400 TRAIN_SIZE=30 VAL_SIZE=20 bash scripts/run_ifbench.sh
```

This is still a reduced experiment. For paper-exact settings, consult the upstream README and experiment scripts.

## Outputs

Run artifacts are written under `upstream-gepa-merge/runs/`. Each run has its own directory and logs. Do not commit result files or secrets unless you intentionally want to publish them.

## Troubleshooting

- `Missing API key`: set the key required by your provider in `.env`.
- `model/provider not found`: use the exact LiteLLM model identifier and matching provider key.
- `429 / quota exceeded`: the provider's free quota is exhausted or rate-limited; wait or use another legitimately free quota. Do not assume retries are free.
- `dataset/dependency download failed`: check network access and rerun the setup script.
- `No such file or directory`: run scripts from this repository root; the scripts resolve paths automatically.

Upstream implementation and scientific methodology remain authoritative. This launcher only automates setup and a conservative IFBench smoke run.
