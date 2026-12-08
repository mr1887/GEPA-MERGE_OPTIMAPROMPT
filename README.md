# GEPA research artifact launcher

This repository is a small setup helper for the authors' official **GEPA code artifact**:
https://github.com/gepa-ai/gepa-artifact

It does **not** use the unrelated `ChongZZZZ/GEPA_MERGE` repository. The official artifact contains the GEPA paper reproduction code and, in its experiment configuration, a GEPA-MERGE optimizer entry. It also includes the original benchmark/experiment infrastructure.

## Install on Ubuntu / WSL2

```bash
git clone https://github.com/mr1887/GEPA-MERGE_OPTIMAPROMPT.git
cd GEPA-MERGE_OPTIMAPROMPT
bash scripts/setup.sh
```

The setup helper clones `gepa-ai/gepa-artifact` into `gepa-artifact/`, runs the artifact's own `setup_gepa_repo.sh` (which clones its specified DSPy and Arbor forks), then runs `uv sync`.

## Activate the virtual environment

```bash
cd gepa-artifact
source .venv/bin/activate
python --version
which python
```

To leave the environment: `deactivate`.

## Official experiment workflow

Follow the artifact's README and `scripts/experiment_configs.py`. Its documented command generation is:

```bash
uv run python -m scripts.generate_launch_commands > launch_commands
```

The generated commands use the artifact's configured benchmark/optimizer/model grid. The official README says experiment execution requires `OPENAI_API_KEY` and `WANDB_API_KEY`; Arbor is used for local inference and GRPO training. Check the artifact documentation and the selected configuration before launching. This project does not claim the experiments are free or that they have been run successfully on your machine.

## Important

- Official source: `gepa-ai/gepa-artifact` only.
- The artifact is a research reproduction codebase, not the main GEPA library.
- Its README documents Python/uv setup, benchmark data acquisition, API credentials and experiment command generation.
- Do not commit API keys, `.env` files, run outputs or downloaded private datasets.
