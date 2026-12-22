"""
DT069 — Run Experiment CLI
Entry point để chạy experiments từ command line.

Usage:
    python -m dt069.runners.run_experiment [--seed 42] [--variant stateful_multi]
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path

from dt069.runners.experiment_runner import ExperimentConfig, ExperimentRunner, SEEDS
from dt069.utils.logging_utils import setup_logging


def main() -> None:
    parser = argparse.ArgumentParser(description="DT069 Experiment Runner")
    parser.add_argument("--seed", type=int, default=None, help="Random seed (default: run all seeds)")
    parser.add_argument("--variant", type=str, default="stateful_multi",
                        choices=["baseline", "stateful_single", "stateful_multi"],
                        help="Experiment variant")
    parser.add_argument("--api-url", type=str, default="http://127.0.0.1:8091")
    parser.add_argument("--verbose", action="store_true")
    parser.add_argument("--no-baseline", action="store_true", help="Skip baseline runs")
    parser.add_argument("--no-minimize", action="store_true", help="Skip delta debugging minimization")
    args = parser.parse_args()

    setup_logging(
        log_dir=Path("experiments/logs"),
        run_id=f"cli_{args.variant}",
        verbose=args.verbose,
    )

    runner = ExperimentRunner(
        api_url=args.api_url,
        results_dir=Path("experiments/results"),
        logs_dir=Path("experiments/logs"),
        artifacts_dir=Path("experiments/artifacts"),
    )

    if not runner.setup_lab():
        logging.error("Lab setup failed!")
        sys.exit(1)

    seeds = [args.seed] if args.seed else SEEDS

    if args.variant == "baseline" or not args.no_baseline:
        from dt069.baselines.schemathesis_baseline import BaselineConfig, SchemathesisBaseline
        baseline = SchemathesisBaseline(api_url=args.api_url, output_dir=Path("experiments/results"))
        for s in seeds:
            cfg = BaselineConfig(api_url=args.api_url, seed=s, run_id=f"baseline_seed{s}")
            result = baseline.run(cfg)
            print(f"Baseline seed={s}: {result.total_requests} requests, {result.elapsed_seconds:.1f}s")

    if args.variant in ("stateful_single", "stateful_multi"):
        for s in seeds:
            cfg = ExperimentConfig(
                run_id=f"{args.variant}_seed{s}",
                seed=s,
                variant=args.variant,
                api_url=args.api_url,
                use_horizontal_bola=True,
                use_vertical_bola=(args.variant == "stateful_multi"),
                run_minimizer=not args.no_minimize,
                verbose=args.verbose,
            )
            result = runner.run_stateful_experiment(cfg)
            if result.run_metrics:
                print(f"{args.variant} seed={s}: "
                      f"{result.run_metrics.unique_bola_findings} unique BOLA, "
                      f"{result.run_metrics.path_coverage_pct:.1f}% coverage, "
                      f"{result.elapsed_seconds:.1f}s")

    runner.close()
    print("\nDone. Results in experiments/results/")


if __name__ == "__main__":
    main()
