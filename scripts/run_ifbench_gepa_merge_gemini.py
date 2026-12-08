#!/usr/bin/env python3
"""Small standalone IFBench + official GEPA-MERGE runner using Gemini via DSPy.

This launcher imports the optimizer, benchmark, program and metric directly from
gepa-ai/gepa-artifact. It does not copy or modify the GEPA implementation.
It intentionally does not reproduce the paper's full MIPROv2 cache/budget
orchestration; it is a low-cost pilot to verify the official GEPA-MERGE loop.
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import random
import sys
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ARTIFACT = ROOT / "gepa-artifact"
RESULTS = ROOT / "results"


def parse_args():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--model", default="gemini/gemini-3.5-flash-lite")
    p.add_argument("--iters", type=int, default=10,
                   help="GEPA full-dataset evaluation iterations (not raw API calls).")
    p.add_argument("--train-size", type=int, default=12)
    p.add_argument("--val-size", type=int, default=12)
    p.add_argument("--test-size", type=int, default=12)
    p.add_argument("--max-merge-invocations", type=int, default=5)
    p.add_argument("--num-threads", type=int, default=1)
    p.add_argument("--max-tokens", type=int, default=4096)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--run-dir", default=None)
    return p.parse_args()


def main():
    args = parse_args()
    if not (ARTIFACT / "gepa_artifact" / "gepa" / "gepa.py").is_file():
        raise SystemExit(
            f"Official artifact not found at {ARTIFACT}. Run scripts/setup.sh first."
        )
    if not os.environ.get("GEMINI_API_KEY"):
        raise SystemExit(
            "GEMINI_API_KEY is missing. Set it in this terminal; never paste it into the script."
        )
    if min(args.iters, args.train_size, args.val_size, args.test_size) < 1:
        raise SystemExit("iters and all dataset sizes must be positive.")
    if args.val_size < 5:
        raise SystemExit("val-size must be at least 5 because GEPA-MERGE samples up to 5 validation examples.")

    # Import the unmodified official artifact.
    sys.path.insert(0, str(ARTIFACT))
    os.chdir(ARTIFACT)

    import dspy
    import litellm
    from gepa_artifact.benchmarks.IFBench import benchmark as ifbench_metas
    from gepa_artifact.gepa.gepa import GEPA
    from gepa_artifact.utils.capture_stream_logger import Logger
    from gepa_artifact.utils.metric_logger import MetricWithLogger, CounterWithLock

    # Gemini Flash Lite may reject sampling parameters sent by older DSPy/LiteLLM
    # combinations. drop_params lets LiteLLM omit unsupported optional parameters.
    litellm.drop_params = True

    random.seed(args.seed)
    meta = ifbench_metas[0]
    benchmark = meta.benchmark()
    trainset = benchmark.train_set[:args.train_size]
    valset = benchmark.val_set[:args.val_size]
    testset = benchmark.test_set[:args.test_size]

    if len(trainset) < 3:
        raise SystemExit("train-size must be at least 3 for the GEPA training minibatch.")
    if len(valset) < 5:
        raise SystemExit("The validation split must contain at least 5 examples for merge evaluation.")

    lm = dspy.LM(
        model=args.model,
        api_key=os.environ["GEMINI_API_KEY"],
        max_tokens=args.max_tokens,
        num_retries=2,
        cache=False,
    )
    # Gemini sometimes emits a second reasoning block instead of the required
    # response field when using DSPy's default ChatAdapter. JSONAdapter asks for
    # structured JSON fields and avoids the delimiter-based parse failure.
    dspy.configure(lm=lm, adapter=dspy.JSONAdapter())

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    run_dir = Path(args.run_dir).expanduser() if args.run_dir else (
        RESULTS / f"ifbench_gepa_merge_gemini_{stamp}"
    )
    run_dir = run_dir.resolve()
    run_dir.mkdir(parents=True, exist_ok=True)

    # Use a fresh copy of the official two-stage IFBench program.
    student = copy.deepcopy(meta.program[0])
    feedback_map = meta.feedback_fn_maps[0]
    required_predictors = {name for name, _ in student.named_predictors()}
    missing = required_predictors - set(feedback_map)
    if missing:
        raise RuntimeError(f"Official IFBench feedback map is missing predictors: {sorted(missing)}")

    config = {
        "benchmark": "IFBench",
        "program": student.__class__.__name__,
        "optimizer": "GEPA-MERGE",
        "optimizer_source": "gepa-ai/gepa-artifact (official checkout)",
        "model": args.model,
        "adapter": "JSONAdapter",
        "seed": args.seed,
        "num_iters": args.iters,
        "use_merge": True,
        "max_merge_invocations": args.max_merge_invocations,
        "set_for_merge_minibatch": "val",
        "track_scores_on": "val",
        "train_size": len(trainset),
        "validation_size": len(valset),
        "test_size": len(testset),
        "note": "Small pilot; does not reproduce official MIPROv2 cache reuse or metric-call budget.",
    }
    (run_dir / "config.json").write_text(json.dumps(config, indent=2), encoding="utf-8")

    print("Starting official GEPA-MERGE pilot")
    print(json.dumps(config, indent=2))
    print(f"Output directory: {run_dir}")

    counter = CounterWithLock()
    with Logger(str(run_dir / "run_log.log")) as logger:
        with MetricWithLogger(
            metric_fn=meta.metric,
            run_dir=str(run_dir),
            counter_with_lock=counter,
            train_dataset=trainset,
            val_dataset=valset,
            test_dataset=testset,
            log_prediction=True,
        ) as logged_metric:
            optimizer = GEPA(
                named_predictor_to_feedback_fn_map=feedback_map,
                knowledgebase_qe=None,
                metric=logged_metric,
                logger=logger,
                run_dir=str(run_dir),
                run_linearized_gepa=False,
                num_threads=args.num_threads,
                num_iters=args.iters,
                seed=args.seed,
                use_merge=True,
                max_merge_invocations=args.max_merge_invocations,
                num_dspy_examples_per_gepa_step=3,
                set_for_merge_minibatch="val",
                track_scores_on="val",
                use_wandb=False,
            )

            best_program = optimizer.compile(
                student=student,
                trainset=trainset,
                valset=valset,
            )

            # Held-out evaluation is performed only after optimization.
            test_evaluator = dspy.Evaluate(
                devset=testset,
                metric=logged_metric,
                num_threads=args.num_threads,
                return_all_scores=True,
                return_outputs=True,
                failure_score=0,
                provide_traceback=True,
                max_errors=max(1, len(testset) * 100),
            )
            test_score, test_outputs, test_scores = test_evaluator(best_program)
            best_program.save(str(run_dir / "optimized_program"), save_program=True)

            usage = {"cost": 0.0, "prompt_tokens": 0, "completion_tokens": 0}
            for call in getattr(lm, "history", []):
                usage["cost"] += call.get("cost") or 0.0
                u = call.get("usage") or {}
                usage["prompt_tokens"] += u.get("prompt_tokens", 0) or 0
                usage["completion_tokens"] += u.get("completion_tokens", 0) or 0

            summary = {
                **config,
                "test_score": test_score,
                "test_scores": test_scores,
                "model_usage": usage,
                "num_test_outputs": len(test_outputs),
                "run_dir": str(run_dir),
            }
            (run_dir / "summary.json").write_text(
                json.dumps(summary, indent=2, default=str), encoding="utf-8"
            )
            logger.log("Final held-out test score:", test_score)
            logger.log("Model usage:", usage)

    print("\nPILOT COMPLETED")
    print(f"Test score: {test_score}")
    print(f"Results: {run_dir}")
    print("Inspect run_log.log, summary.json, metric_logs/, and optimized_program/.")


if __name__ == "__main__":
    main()
