"""
DT069 — Main Experiment Runner
Chạy toàn bộ experiment matrix: baseline + stateful variants, ≥3 seeds.

Pipeline:
1. Setup lab (wait for API, register accounts)
2. Build object graph
3. Run baseline (Schemathesis stateless)
4. Run stateful sequences (multi-role BOLA detection)
5. Minimize failing cases
6. Compute metrics
7. Save all results + artifacts
"""

from __future__ import annotations

import json
import logging
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Set

from dt069.baselines.schemathesis_baseline import BaselineConfig, SchemathesisBaseline
from dt069.generation.sequence_generator import SequenceGenerator
from dt069.lab.api_client import ApiClient
from dt069.lab.lab_manager import LabManager
from dt069.metrics.coverage import AggregatedMetrics, MetricsCalculator, RunMetrics
from dt069.minimize.delta_debugger import DeltaDebugger
from dt069.modeling.object_graph import build_dvr_graph
from dt069.modeling.user_model import UserProfile, UserRegistry
from dt069.oracle.bola_oracle import BolaFinding, BolaOracle, FindingAggregator, FindingType
from dt069.utils.logging_utils import JsonResultLogger, setup_logging

logger = logging.getLogger(__name__)


# ── Experiment Config ─────────────────────────────────────────────────────────

SEEDS = [42, 123, 7]

EXPERIMENT_VARIANTS = {
    "baseline": {
        "name": "Schemathesis Stateless Baseline",
        "seeds": SEEDS,
        "max_examples": 30,
    },
    "stateful_single": {
        "name": "Stateful Single-Role",
        "seeds": SEEDS,
        "use_horizontal_bola": True,
        "use_vertical_bola": False,
    },
    "stateful_multi": {
        "name": "Stateful Multi-Role",
        "seeds": SEEDS,
        "use_horizontal_bola": True,
        "use_vertical_bola": True,
    },
}


@dataclass
class ExperimentConfig:
    """Cấu hình đầy đủ cho experiment run."""
    run_id: str
    seed: int
    variant: str
    api_url: str = "http://127.0.0.1:8091"
    results_dir: Path = Path("experiments/results")
    logs_dir: Path = Path("experiments/logs")
    artifacts_dir: Path = Path("experiments/artifacts")
    use_horizontal_bola: bool = True
    use_vertical_bola: bool = True
    run_minimizer: bool = True
    verbose: bool = False

    def __post_init__(self) -> None:
        self.results_dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        self.artifacts_dir.mkdir(parents=True, exist_ok=True)


@dataclass
class ExperimentResult:
    """Kết quả đầy đủ của một experiment run."""
    config: ExperimentConfig
    findings: List[BolaFinding] = field(default_factory=list)
    run_metrics: Optional[RunMetrics] = None
    elapsed_seconds: float = 0.0
    total_requests: int = 0
    error: Optional[str] = None
    notes: str = ""

    @property
    def is_success(self) -> bool:
        return self.error is None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "run_id": self.config.run_id,
            "seed": self.config.seed,
            "variant": self.config.variant,
            "elapsed_seconds": self.elapsed_seconds,
            "total_requests": self.total_requests,
            "total_findings": len(self.findings),
            "bola_findings": sum(
                1 for f in self.findings if f.finding_type == FindingType.TRUE_POSITIVE
            ),
            "metrics": self.run_metrics.to_dict() if self.run_metrics else None,
            "error": self.error,
            "notes": self.notes,
        }


class ExperimentRunner:
    """
    Chạy toàn bộ experiment matrix.
    
    Đảm bảo:
    - Seed cố định cho reproducibility
    - Lưu raw results sau mỗi run
    - Log đầy đủ config, timings, và artifacts
    - Không cherry-pick kết quả
    """

    def __init__(
        self,
        api_url: str = "http://127.0.0.1:8091",
        results_dir: Path = Path("experiments/results"),
        logs_dir: Path = Path("experiments/logs"),
        artifacts_dir: Path = Path("experiments/artifacts"),
    ) -> None:
        self.api_url = api_url
        self.results_dir = results_dir
        self.logs_dir = logs_dir
        self.artifacts_dir = artifacts_dir

        for d in (results_dir, logs_dir, artifacts_dir):
            d.mkdir(parents=True, exist_ok=True)

        self._client: Optional[ApiClient] = None
        self._registry: Optional[UserRegistry] = None
        self._graph = None

    # ── Setup ─────────────────────────────────────────────────────────────────

    def setup_lab(self) -> bool:
        """Khởi tạo lab: API client, accounts, graph."""
        logger.info("Setting up lab...")

        self._client = ApiClient(base_url=self.api_url)
        manager = LabManager(
            client=self._client,
            manifest_dir=Path("data/manifest"),
            data_dir=Path("data/raw"),
        )

        success = manager.full_setup()
        if not success:
            logger.error("Lab setup failed!")
            return False

        # Build user registry từ tokens
        self._registry = UserRegistry()
        from dt069.lab.lab_manager import DEFAULT_ACCOUNTS
        for acc in DEFAULT_ACCOUNTS:
            token = self._client.get_token(acc["label"])
            user = UserProfile(
                label=acc["label"],
                username=acc["username"],
                role=acc["role"],
                token=token.access_token if token else None,
            )
            self._registry.register(user)

        # Build object graph
        self._graph = build_dvr_graph()
        self._graph.save(Path("data/processed/endpoint_graph.json"))

        logger.info(
            "Lab ready: %d users, %d endpoints",
            len(self._registry.all_users()),
            len(self._graph.all_endpoints),
        )
        return True

    # ── Stateful Run ──────────────────────────────────────────────────────────

    def run_stateful_experiment(self, config: ExperimentConfig) -> ExperimentResult:
        """Chạy stateful BOLA detection experiment."""
        if not self._client or not self._registry or not self._graph:
            return ExperimentResult(
                config=config,
                error="Lab not set up. Call setup_lab() first.",
            )

        logger.info(
            "Starting stateful run: variant=%s, seed=%d",
            config.variant, config.seed,
        )

        generator = SequenceGenerator(
            client=self._client,
            registry=self._registry,
            graph=self._graph,
            seed=config.seed,
        )
        oracle = BolaOracle(registry=self._registry)
        aggregator = FindingAggregator()
        all_findings: List[BolaFinding] = []
        endpoints_tested: Set[str] = set()
        total_requests = 0
        start_time = time.monotonic()

        # Result logger
        results_log = JsonResultLogger(
            self.results_dir / f"{config.run_id}_raw_results.jsonl"
        )

        with results_log:
            for steps, attacker_label, victim_label, resource in generator.generate_all_sequences():
                # Filter by variant config
                if not config.use_vertical_bola:
                    # Skip vertical BOLA sequences
                    has_vertical = any(
                        not s.is_setup_step and
                        self._registry.get(attacker_label) and
                        self._registry.get(victim_label) == "N/A"
                        for s in steps
                    )
                    if has_vertical:
                        continue

                # Execute sequence
                result = generator.execute_sequence(
                    steps=steps,
                    attacker_label=attacker_label,
                    victim_label=victim_label,
                    target_resource=resource,
                )

                # Oracle evaluation
                findings = oracle.evaluate_sequence_result(result, self._registry)
                all_findings.extend(findings)
                aggregator.add_findings(findings)

                # Track metrics
                for f in findings:
                    endpoints_tested.add(f.endpoint_pattern)
                total_requests += len(steps)

                # Log raw result
                results_log.log({
                    "sequence_id": result.sequence_id,
                    "attacker": attacker_label,
                    "victim": victim_label,
                    "resource": resource,
                    "bola_detected": result.bola_detected,
                    "findings": [f.to_dict() for f in findings],
                })

                # Run minimizer on first BOLA finding
                if result.bola_detected and config.run_minimizer:
                    self._run_minimizer(result, steps, oracle, config)

        elapsed_seconds = time.monotonic() - start_time

        # Compute metrics
        all_endpoint_patterns = {
            f"{ep.method.value} {ep.path}" for ep in self._graph.all_endpoints
        }
        calculator = MetricsCalculator(self.results_dir)
        metrics = calculator.compute_run_metrics(
            run_id=config.run_id,
            seed=config.seed,
            variant=config.variant,
            findings=all_findings,
            all_endpoints=all_endpoint_patterns,
            elapsed_seconds=elapsed_seconds,
            total_requests=total_requests,
            aggregator=aggregator,
        )

        # Save aggregator summary
        summary_file = self.results_dir / f"{config.run_id}_summary.json"
        summary_file.write_text(
            json.dumps(aggregator.summary(), indent=2, ensure_ascii=False)
        )

        exp_result = ExperimentResult(
            config=config,
            findings=all_findings,
            run_metrics=metrics,
            elapsed_seconds=elapsed_seconds,
            total_requests=total_requests,
        )

        # Save experiment result
        result_file = self.results_dir / f"{config.run_id}_experiment.json"
        result_file.write_text(
            json.dumps(exp_result.to_dict(), indent=2, ensure_ascii=False)
        )

        logger.info(
            "Run complete: %d findings, %d BOLA TPs, %.1f%% coverage, %.1fs",
            len(all_findings),
            metrics.bola_true_positives,
            metrics.path_coverage_pct,
            elapsed_seconds,
        )
        return exp_result

    def _run_minimizer(self, result, steps, oracle, config):
        """Chạy delta debugging trên BOLA-positive sequence."""
        try:
            attacker = self._registry.get(result.attacker_label)
            victim = self._registry.get(result.victim_label)
            if not attacker or not victim:
                return

            debugger = DeltaDebugger(
                client=self._client,
                oracle=oracle,
                attacker_label=result.attacker_label,
                victim_label=result.victim_label,
                attacker_role=attacker.role,
                victim_role=victim.role,
            )
            min_result = debugger.minimize(steps)

            # Save minimized result
            out_file = self.artifacts_dir / f"{config.run_id}_{result.sequence_id}_minimized.json"
            out_file.write_text(json.dumps({
                "sequence_id": result.sequence_id,
                "original_length": min_result.original_length,
                "minimized_length": min_result.minimized_length,
                "reduction_pct": min_result.reduced_by_percent,
                "iterations": min_result.iterations_used,
                "reproduced_bola": min_result.reproduced_bola,
            }, indent=2))
            logger.info(
                "Minimized: %d → %d steps (%.1f%% reduction)",
                min_result.original_length, min_result.minimized_length,
                min_result.reduced_by_percent,
            )
        except Exception as exc:
            logger.warning("Minimizer failed: %s", exc)

    # ── Full Matrix Run ───────────────────────────────────────────────────────

    def run_full_matrix(
        self,
        seeds: List[int] = SEEDS,
        run_baseline: bool = True,
        run_stateful: bool = True,
    ) -> Dict[str, Any]:
        """
        Chạy toàn bộ experiment matrix.
        
        Returns:
            Dict với tất cả results và aggregated metrics
        """
        all_results: Dict[str, List[ExperimentResult]] = {
            "baseline": [],
            "stateful_single": [],
            "stateful_multi": [],
        }

        # Baseline runs
        if run_baseline:
            baseline = SchemathesisBaseline(
                api_url=self.api_url,
                output_dir=self.results_dir,
            )
            for seed in seeds:
                cfg = BaselineConfig(
                    api_url=self.api_url,
                    seed=seed,
                    run_id=f"EXP-01_baseline_seed{seed}",
                    output_dir=self.results_dir,
                )
                b_result = baseline.run(cfg)
                logger.info(
                    "Baseline seed=%d: %d requests, %.1fs",
                    seed, b_result.total_requests, b_result.elapsed_seconds,
                )

        # Stateful runs
        if run_stateful:
            for seed in seeds:
                for variant in ["stateful_single", "stateful_multi"]:
                    cfg = ExperimentConfig(
                        run_id=f"EXP_{variant}_seed{seed}",
                        seed=seed,
                        variant=variant,
                        api_url=self.api_url,
                        results_dir=self.results_dir,
                        logs_dir=self.logs_dir,
                        artifacts_dir=self.artifacts_dir,
                        use_horizontal_bola=True,
                        use_vertical_bola=(variant == "stateful_multi"),
                    )
                    result = self.run_stateful_experiment(cfg)
                    all_results[variant].append(result)

        # Save matrix summary
        matrix_summary = {
            "seeds": seeds,
            "variants": list(EXPERIMENT_VARIANTS.keys()),
            "completed_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "results_dir": str(self.results_dir),
        }
        summary_file = self.results_dir / "experiment_matrix_summary.json"
        summary_file.write_text(json.dumps(matrix_summary, indent=2))
        logger.info("Experiment matrix complete. Results in: %s", self.results_dir)
        return matrix_summary

    def close(self) -> None:
        if self._client:
            self._client.close()
