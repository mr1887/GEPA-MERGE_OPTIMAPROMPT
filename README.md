# GEPA research artifact launcher

This repository is a setup helper for the authors' official GEPA research artifact:
https://github.com/gepa-ai/gepa-artifact

It uses **only** `gepa-ai/gepa-artifact` as the experiment source. It does not use the unrelated `ChongZZZZ/GEPA_MERGE` repository.

## Install on Ubuntu / WSL2

```bash
sudo apt update
sudo apt install -y git curl build-essential
git clone https://github.com/mr1887/GEPA-MERGE_OPTIMAPROMPT.git
cd GEPA-MERGE_OPTIMAPROMPT
bash scripts/setup.sh
```

The setup helper clones the official artifact into `gepa-artifact/`, runs its own `setup_gepa_repo.sh` (for the pinned DSPy and Arbor forks), and installs its dependencies with `uv sync`.

## Activate and verify

```bash
cd gepa-artifact
source .venv/bin/activate
python --version
which python
```

From the launcher root, you can also run the validation script:

```bash
bash scripts/check_setup.sh
```

It checks that the official checkout, virtual environment, core imports, and GEPA-MERGE experiment configuration are present. It does not launch an experiment or validate API credentials.

## Official experiment workflow

From inside `gepa-artifact/`, follow that repository's README and `scripts/experiment_configs.py`. Its documented command generation is:

```bash
uv run python -m scripts.generate_launch_commands > launch_commands
```

Inspect the generated commands before running anything; the default grid can generate many experiments.

## Credentials, models, and cost

The official artifact README documents `OPENAI_API_KEY` and `WANDB_API_KEY` for experiment execution. The selected model configuration determines whether inference uses an API or local Arbor. Check the exact configuration and available hardware/quota before launching. Setup success does not mean the experiment is free or that it has completed successfully.

Never commit API keys, `.env` files, experiment outputs, or private datasets.

## Scope

- The official artifact is the source of experiment code and dependencies.
- This repository is only a thin installer/validator; it is not itself a standalone IFBench runner.
- Older root-level `gepa/` and `utils_ifbench/` code in this repository is not used by the official-artifact setup path. Do not import it when reproducing the official artifact.
