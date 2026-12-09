# GEPA-MERGE + IFBench (Gemini)

Repository for running a bounded GEPA-MERGE pilot on IFBench using the **official** implementation from [gepa-ai/gepa-artifact](https://github.com/gepa-ai/gepa-artifact).

This repository contains our runner, setup scripts, run launcher and experiment documentation. The official upstream artifact is cloned locally by setup and is intentionally **not committed** into this repository.

> Scope: the current experiment is a bounded pilot, not a full reproduction of the paper's Baseline → MIPROv2-Heavy → GEPA-MERGE cache/budget sequence. Do not present pilot scores as directly comparable with the paper.

## Project layout

```text
GEPA-MERGE_OPTIMAPROMPT/
├── scripts/
│   ├── setup.sh                         # clone upstream artifact + prepare environment
│   ├── check_setup.sh                   # verify environment and imports
│   ├── run_ifbench_gepa_merge_gemini.py # our Gemini runner
│   └── run_ifbench_gepa_merge_quick.sh  # one-command bounded pilot
├── results/                             # local run outputs; git-ignored
├── gepa-artifact/                       # local upstream checkout; git-ignored
├── kaggle/                              # optional Kaggle notebook workflow
├── RUN_GUIDE.md                         # detailed Vietnamese instructions
└── README.md
```

The root-level `gepa/` and `utils_ifbench/` folders, if present in an older checkout, are legacy copies and are not imported by the current runner. Do not edit them as the source of truth; the runner imports the official implementation under `gepa-artifact/`.

## First-time setup (Ubuntu / WSL)

From the repository root:

```bash
bash scripts/setup.sh
source .venv/bin/activate
```

The setup script clones the official artifact, prepares its pinned dependencies in the repository's root `.venv`, and installs LiteLLM for Gemini support. Python 3.11 is required.

Set `GEMINI_API_KEY` in your Ubuntu user's `~/.bashrc` (never commit it), then open a new terminal or run `source ~/.bashrc`.

Verify:

```bash
bash scripts/check_setup.sh
```

## Run the bounded pilot

```bash
bash scripts/run_ifbench_gepa_merge_quick.sh
```

The launcher uses Gemini `gemini-3.5-flash-lite`, 3 train / 5 validation / 10 test examples, a 20 metric-call budget and at most 2 merge invocations. It is intentionally small to control API usage.

Each run is written to a unique directory under the **repository-root** `results/` directory. The main files are:

- `summary.json`: test score, model usage and API request statistics;
- `config.json`: experiment configuration;
- `run_log.log`: optimization trace;
- `metric_logs/`: per-example metric records;
- `optimized_program/`: saved best program;
- `*.console.log`: captured terminal output beside the run directory.

All results are local and git-ignored. Back up/share only the compact files needed for your report.

## Notes

- The official upstream artifact is a local checkout, not a copy maintained in this repository. Run setup after cloning this repository onto a new machine.
- The current runner uses the official IFBench benchmark/program/metric and GEPA implementation, but its pilot configuration does not orchestrate the paper's MIPROv2-Heavy cache/budget prerequisite.
- Never commit API keys, virtual environments, raw result directories or large checkpoints.
- See [RUN_GUIDE.md](RUN_GUIDE.md) for the Vietnamese step-by-step guide.
