#!/usr/bin/env python3
"""Small standalone IFBench + official GEPA-MERGE runner using Gemini via DSPy.

This launcher imports the optimizer, benchmark, program and metric directly from
gepa-ai/gepa-artifact. It does not copy or modify the GEPA implementation.
This is a bounded pilot, not a full reproduction of the paper's MIPROv2 setup.
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import random
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARTIFACT = ROOT / "gepa-artifact"
RESULTS = ROOT / "results"


def parse_args():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--model", default="gemini/gemini-3.5-flash-lite")
    p.add_argument("--max-metric-calls", type=int, default=120,
                   help="Hard budget; prevents endless invalid-prediction loops.")
    p.add_argument("--train-size", type=int, default=12)
    p.add_argument("--val-size", type=int, default=12)
    p.add_argument("--test-size", type=int, default=12)
    p.add_argument("--max-merge-invocations", type=int, default=5)
    p.add_argument("--num-threads", type=int, default=1)
    p.add_argument("--max-tokens", type=int, default=2048)
    p.add_argument("--min-request-interval", type=float, default=6.0,
                   help="Minimum seconds between outbound synchronous LiteLLM requests.")
    p.add_argument("--max-transient-retries", "--max-429-retries", dest="max_transient_retries",
                   type=int, default=4,
                   help="Additional retries for transient HTTP 429 and 5xx errors.")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--run-dir", default=None)
    p.add_argument("--resume", action="store_true",
                   help="Resume GEPA optimization from gepa_state.bin in --run-dir.")
    p.add_argument("--stop-on-quota", action="store_true",
                   help="Exit safely after quota/rate-limit retries are exhausted.")
    return p.parse_args()


class RequestRateLimiter:
    """Serialize synchronous API request starts with a minimum time interval."""

    def __init__(self, min_interval: float):
        self.min_interval = max(0.0, min_interval)
        self._lock = threading.Lock()
        self._last_request_started = 0.0

    def wait_turn(self):
        # Hold the lock while waiting so concurrent callers cannot start together.
        with self._lock:
            now = time.monotonic()
            wait_for = self.min_interval - (now - self._last_request_started)
            if wait_for > 0:
                time.sleep(wait_for)
            self._last_request_started = time.monotonic()


def get_http_status(exc: Exception):
    """Extract an HTTP status from common LiteLLM/provider exception shapes."""
    status = getattr(exc, "status_code", None)
    response = getattr(exc, "response", None)
    if status is None and response is not None:
        status = getattr(response, "status_code", None)
    try:
        return int(status) if status is not None else None
    except (TypeError, ValueError):
        return None


def is_retryable_error(exc: Exception) -> bool:
    """Retry quota/rate-limit responses and transient server-side failures only."""
    status = get_http_status(exc)
    if status in {429, 500, 502, 503, 504}:
        return True

    message = str(exc).lower()
    error_name = exc.__class__.__name__.lower()
    return (
        "resource_exhausted" in message
        or "rate_limit" in message
        or "rate limit" in message
        or "quota exceeded" in message
        or "requests per minute" in message
        or "serviceunavailableerror" in error_name
        or "internalservererror" in error_name
    )


class RequestStats:
    """Thread-safe counters for outbound LiteLLM completion attempts."""
    def __init__(self):
        self._lock = threading.Lock()
        self.attempts = 0
        self.successes = 0
        self.retries_by_status = {}
        self.failures_by_status = {}

    def record_attempt(self):
        with self._lock:
            self.attempts += 1

    def record_success(self):
        with self._lock:
            self.successes += 1

    def record_retry(self, status):
        key = str(status if status is not None else "unknown")
        with self._lock:
            self.retries_by_status[key] = self.retries_by_status.get(key, 0) + 1

    def record_failure(self, status):
        key = str(status if status is not None else "unknown")
        with self._lock:
            self.failures_by_status[key] = self.failures_by_status.get(key, 0) + 1

    def snapshot(self):
        with self._lock:
            return {
                "attempts": self.attempts,
                "successful_requests": self.successes,
                "retries_by_status": dict(self.retries_by_status),
                "terminal_failures_by_status": dict(self.failures_by_status),
            }


def retry_delay(exc: Exception, status, retry_number: int) -> float:
    """Return bounded exponential backoff; honor Retry-After when available."""
    response = getattr(exc, "response", None)
    headers = getattr(response, "headers", None)
    if headers is not None:
        retry_after = headers.get("Retry-After")
        if retry_after is not None:
            try:
                return min(120.0, max(1.0, float(retry_after)))
            except (TypeError, ValueError):
                pass

    if status == 429 or status is None:
        return min(60.0, 15.0 * retry_number)
    return min(60.0, 10.0 * (2 ** (retry_number - 1)))


class DailyQuotaExhausted(BaseException):
    """Stop the process without GEPA's broad Exception handler swallowing HTTP 429."""


def install_gemini_rate_limiter(litellm, min_interval: float, max_transient_retries: int,
                                stop_on_quota: bool = False):
    """Rate-limit and retry transient synchronous LiteLLM completion calls."""
    original_completion = litellm.completion
    limiter = RequestRateLimiter(min_interval)
    stats = RequestStats()
    retries = max(0, max_transient_retries)

    def rate_limited_completion(*call_args, **call_kwargs):
        for attempt in range(retries + 1):
            limiter.wait_turn()
            stats.record_attempt()
            try:
                result = original_completion(*call_args, **call_kwargs)
                stats.record_success()
                return result
            except Exception as exc:
                status = get_http_status(exc)
                if not is_retryable_error(exc) or attempt >= retries:
                    stats.record_failure(status)
                    message = str(exc).lower()
                    quota_like = status == 429 or "quota" in message or "resource_exhausted" in message
                    if stop_on_quota and quota_like:
                        raise DailyQuotaExhausted(
                            "Gemini quota/rate limit exhausted after configured retries. "
                            "The last completed GEPA checkpoint is preserved; resume later."
                        ) from exc
                    raise

                retry_number = attempt + 1
                delay = retry_delay(exc, status, retry_number)
                stats.record_retry(status)
                label = f"HTTP {status}" if status is not None else exc.__class__.__name__
                print(
                    f"[retry] Gemini returned {label}; "
                    f"retry {retry_number}/{retries} in {delay:.0f}s: {exc}",
                    file=sys.stderr,
                    flush=True,
                )
                time.sleep(delay)

    litellm.completion = rate_limited_completion
    return stats



import csv
import shutil

def _json_safe(value):
    try:
        json.dumps(value)
        return value
    except Exception:
        if isinstance(value, dict):
            return {str(k): _json_safe(v) for k, v in value.items()}
        if isinstance(value, (list, tuple, set)):
            return [_json_safe(v) for v in value]
        return repr(value)


def export_gepa_checkpoint(state, run_dir):
    """Write a readable snapshot after every official GEPAState.save()."""
    out = Path(run_dir)
    candidates_dir = out / "candidates"
    candidates_dir.mkdir(parents=True, exist_ok=True)
    records = []
    for idx, program in enumerate(state.program_candidates):
        components = {}
        try:
            for name, predictor in program.named_predictors():
                components[name] = {
                    "instruction": getattr(predictor.signature, "instructions", ""),
                    "signature": str(predictor.signature),
                }
        except Exception as exc:
            components["_export_error"] = repr(exc)
        record = {
            "candidate_id": idx,
            "candidate_name": f"candidate_{idx:04d}",
            "parents": state.parent_program_for_candidate[idx],
            "validation_score": state.program_full_scores_val_set[idx],
            "validation_scores_per_example": state.prog_candidate_val_subscores[idx],
            "train_score": state.program_full_scores[idx] if idx < len(state.program_full_scores) else None,
            "tracked_score": state.per_program_tracked_scores[idx],
            "discovered_at_metric_call": state.num_metric_calls_by_discovery[idx],
            "is_best_validation": False,
            "is_on_validation_pareto_front": any(idx in ids for ids in state.program_at_pareto_front_valset),
            "components": components,
        }
        records.append(record)
        (candidates_dir / f"candidate_{idx:04d}.json").write_text(
            json.dumps(_json_safe(record), ensure_ascii=False, indent=2), encoding="utf-8"
        )

    if records:
        best_idx = max(range(len(records)), key=lambda i: state.program_full_scores_val_set[i])
        records[best_idx]["is_best_validation"] = True
        (candidates_dir / "candidate_history.json").write_text(
            json.dumps(_json_safe(records), ensure_ascii=False, indent=2), encoding="utf-8"
        )
        with (candidates_dir / "candidate_scores.csv").open("w", newline="", encoding="utf-8") as f:
            fields = ["candidate_id", "candidate_name", "parents", "validation_score",
                      "train_score", "tracked_score", "discovered_at_metric_call",
                      "is_best_validation", "is_on_validation_pareto_front"]
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            for row in records:
                writer.writerow({k: json.dumps(row[k]) if isinstance(row[k], (list, dict)) else row[k]
                                 for k in fields})

    trace = {
        "iteration": state.i,
        "total_metric_calls": state.total_num_evals,
        "candidate_count": len(records),
        "events": _json_safe(state.full_program_trace),
    }
    (out / "iteration_trace.json").write_text(
        json.dumps(trace, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def install_checkpoint_exporter(run_dir):
    """Extend the upstream state saver without editing upstream GEPA source."""
    from gepa_artifact.gepa.gepa_utils import GEPAState
    original_save = GEPAState.save
    def save_with_export(self, target_dir):
        original_save(self, target_dir)
        export_gepa_checkpoint(self, run_dir)
    GEPAState.save = save_with_export


def export_final_best_candidate(optimizer, run_dir):
    state = optimizer.gepa_state
    if state is None or not state.program_candidates:
        raise RuntimeError("GEPA did not return a candidate pool.")
    best_idx = max(range(len(state.program_candidates)),
                   key=lambda i: state.program_full_scores_val_set[i])
    best_program = state.program_candidates[best_idx]
    best_dir = Path(run_dir) / "best_candidate"
    if best_dir.exists():
        shutil.rmtree(best_dir)
    best_program.save(str(best_dir), save_program=True)
    info = {
        "selection_rule": "highest full validation-set aggregate score",
        "best_candidate_id": best_idx,
        "best_validation_score": state.program_full_scores_val_set[best_idx],
        "validation_scores_per_example": state.prog_candidate_val_subscores[best_idx],
        "parent_candidate_ids": state.parent_program_for_candidate[best_idx],
        "candidate_pool_size": len(state.program_candidates),
        "candidate_path": str(best_dir),
    }
    (Path(run_dir) / "best_candidate.json").write_text(
        json.dumps(_json_safe(info), ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return best_program, info


def main():
    args = parse_args()
    if not (ARTIFACT / "gepa_artifact" / "gepa" / "gepa.py").is_file():
        raise SystemExit(f"Official artifact not found at {ARTIFACT}. Run scripts/setup.sh first.")
    if not os.environ.get("GEMINI_API_KEY"):
        raise SystemExit(
            "GEMINI_API_KEY is missing. Set it in ~/.bashrc or this terminal; do not put it in code."
        )
    if min(args.max_metric_calls, args.train_size, args.val_size, args.test_size) < 1:
        raise SystemExit("Metric-call budget and dataset sizes must be positive.")
    if args.val_size < 5:
        raise SystemExit("val-size must be at least 5 for GEPA-MERGE.")

    sys.path.insert(0, str(ARTIFACT))
    os.chdir(ARTIFACT)

    import dspy
    import litellm
    from gepa_artifact.benchmarks.IFBench import benchmark as ifbench_metas
    from gepa_artifact.gepa.gepa import GEPA
    from gepa_artifact.gepa.gepa_utils import GEPAState
    from gepa_artifact.utils.capture_stream_logger import Logger
    from gepa_artifact.utils.metric_logger import MetricWithLogger, CounterWithLock

    litellm.drop_params = True
    request_stats = install_gemini_rate_limiter(
        litellm,
        min_interval=args.min_request_interval,
        max_transient_retries=args.max_transient_retries,
        stop_on_quota=args.stop_on_quota,
    )
    random.seed(args.seed)

    meta = ifbench_metas[0]
    benchmark = meta.benchmark()
    trainset = benchmark.train_set[:args.train_size]
    valset = benchmark.val_set[:args.val_size]
    testset = benchmark.test_set[:args.test_size]
    if len(trainset) < 3:
        raise SystemExit("train-size must be at least 3.")
    if len(valset) < 5:
        raise SystemExit("Validation split must contain at least 5 examples.")

    lm = dspy.LM(
        model=args.model,
        api_key=os.environ["GEMINI_API_KEY"],
        max_tokens=args.max_tokens,
        # Retry policy is handled by the rate-limited wrapper above so that
        # LiteLLM and this runner do not perform overlapping retry loops.
        num_retries=0,
        cache=False,
    )
    # JSONAdapter avoids ChatAdapter's delimiter parsing issue observed with Gemini.
    dspy.configure(lm=lm, adapter=dspy.JSONAdapter())

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    run_dir = Path(args.run_dir).expanduser() if args.run_dir else (
        RESULTS / f"ifbench_gepa_merge_gemini_{stamp}"
    )
    # Resolve relative output paths against this repository, not the upstream
    # artifact directory (the process changes cwd below for official imports).
    if not run_dir.is_absolute():
        run_dir = ROOT / run_dir
    run_dir = run_dir.resolve()
    run_dir.mkdir(parents=True, exist_ok=True)
    state_file = run_dir / "gepa_state.bin"
    if args.resume and not state_file.is_file():
        raise SystemExit(f"--resume requested but checkpoint not found: {state_file}")
    if not args.resume and state_file.exists():
        raise SystemExit(
            f"Checkpoint already exists in {run_dir}. Use --resume or choose a new --run-dir."
        )

    student = copy.deepcopy(meta.program[0])
    feedback_map = meta.feedback_fn_maps[0]
    required_predictors = {name for name, _ in student.named_predictors()}
    missing = required_predictors - set(feedback_map)
    if missing:
        raise RuntimeError(f"IFBench feedback map missing predictors: {sorted(missing)}")

    config = {
        "benchmark": "IFBench",
        "program": student.__class__.__name__,
        "optimizer": "GEPA-MERGE",
        "optimizer_source": "gepa-ai/gepa-artifact (official checkout)",
        "model": args.model,
        "adapter": "JSONAdapter",
        "min_request_interval_seconds": args.min_request_interval,
        "max_transient_retries": args.max_transient_retries,
        "seed": args.seed,
        "max_metric_calls": args.max_metric_calls,
        "resume": args.resume,
        "stop_on_quota": args.stop_on_quota,
        "use_merge": True,
        "max_merge_invocations": args.max_merge_invocations,
        "set_for_merge_minibatch": "val",
        "track_scores_on": "val",
        "train_size": len(trainset),
        "validation_size": len(valset),
        "test_size": len(testset),
        "note": "Bounded pilot; not a full reproduction of MIPROv2 cache/budget orchestration.",
    }
    (run_dir / "config.json").write_text(json.dumps(config, indent=2), encoding="utf-8")
    install_checkpoint_exporter(run_dir)

    print("Starting official GEPA-MERGE optimization with per-checkpoint candidate export")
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
            log_trace=True,
            log_example=True,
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
                num_iters=None,
                max_metric_calls=args.max_metric_calls,
                seed=args.seed,
                use_merge=True,
                max_merge_invocations=args.max_merge_invocations,
                num_dspy_examples_per_gepa_step=3,
                set_for_merge_minibatch="val",
                track_scores_on="val",
                use_wandb=False,
                add_format_failure_as_feedback=True,
            )
            if args.resume:
                state = GEPAState.load(str(run_dir))
                # DSPy program serialization does not persist the live LM client.
                for candidate in state.program_candidates:
                    candidate.set_lm(lm)
                logger.log(f"Resuming from checkpoint: iteration={state.i}, "
                           f"metric_evals={state.total_num_evals}, "
                           f"candidates={len(state.program_candidates)}")
            else:
                state = None

            # GEPA.compile() does not expose gepa_state_to_use in this artifact.
            # Call the underlying public-ish optimizer method with the restored state.
            optimizer.gepa(
                base_dspy_program=student,
                trainset=trainset,
                valset=valset,
                gepa_state_to_use=state,
            )
            best_program, best_info = export_final_best_candidate(optimizer, run_dir)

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
                "candidate_count": len(optimizer.gepa_state.program_candidates),
                "best_candidate": best_info,
                "test_score": test_score,
                "test_scores": test_scores,
                "model_usage": usage,
                "api_request_stats": request_stats.snapshot(),
                "num_test_outputs": len(test_outputs),
                "run_dir": str(run_dir),
            }
            (run_dir / "summary.json").write_text(
                json.dumps(summary, indent=2, default=str), encoding="utf-8"
            )
            logger.log("Final held-out test score:", test_score)
            logger.log("Model usage:", usage)

    print("\\nPILOT COMPLETED")
    print(f"Candidates saved: {len(optimizer.gepa_state.program_candidates)}")
    print(f"Best candidate: {best_info['best_candidate_id']} (validation={best_info['best_validation_score']})")
    print(f"Test score: {test_score}")
    print(f"Results: {run_dir}")
    print("Inspect run_log.log, run_log_stderr.log, metric_logs/, and summary.json.")


if __name__ == "__main__":
    main()
