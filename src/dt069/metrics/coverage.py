"""
DT069 — Path Coverage Metrics
Đo path coverage, unique BOLA findings, và các metric thực nghiệm khác.
"""

from __future__ import annotations

import json
import logging
import statistics
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

import numpy as np

from dt069.oracle.bola_oracle import BolaFinding, FindingAggregator, FindingType

logger = logging.getLogger(__name__)


@dataclass
class RunMetrics:
    """Metrics của một experiment run."""
    run_id: str
    seed: int
    variant: str           # "baseline" hoặc "stateful"
    elapsed_seconds: float
    total_sequences: int
    total_requests: int
    endpoints_tested: Set[str] = field(default_factory=set)
    all_endpoints: Set[str] = field(default_factory=set)  # All known endpoints
    bola_true_positives: int = 0
    bola_false_positives: int = 0
    bola_true_negatives: int = 0
    bola_inconclusive: int = 0
    unique_bola_findings: int = 0
    cpu_usage_pct: Optional[float] = None
    ram_usage_mb: Optional[float] = None

    @property
    def path_coverage_pct(self) -> float:
        """Path coverage = endpoints tested / total endpoints * 100."""
        if not self.all_endpoints:
            return 0.0
        return len(self.endpoints_tested) / len(self.all_endpoints) * 100

    @property
    def false_positive_rate(self) -> float:
        """FPR = FP / (FP + TP)."""
        total = self.bola_true_positives + self.bola_false_positives
        return self.bola_false_positives / total if total > 0 else 0.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "run_id": self.run_id,
            "seed": self.seed,
            "variant": self.variant,
            "elapsed_seconds": self.elapsed_seconds,
            "total_sequences": self.total_sequences,
            "total_requests": self.total_requests,
            "endpoints_tested": list(self.endpoints_tested),
            "path_coverage_pct": self.path_coverage_pct,
            "bola_true_positives": self.bola_true_positives,
            "bola_false_positives": self.bola_false_positives,
            "bola_true_negatives": self.bola_true_negatives,
            "bola_inconclusive": self.bola_inconclusive,
            "unique_bola_findings": self.unique_bola_findings,
            "false_positive_rate": self.false_positive_rate,
            "cpu_usage_pct": self.cpu_usage_pct,
            "ram_usage_mb": self.ram_usage_mb,
        }


@dataclass
class AggregatedMetrics:
    """Metrics tổng hợp từ nhiều runs (mean ± std, CI)."""
    variant: str
    seeds: List[int]
    run_metrics: List[RunMetrics]

    # Computed statistics
    path_coverage_mean: float = 0.0
    path_coverage_std: float = 0.0
    unique_findings_mean: float = 0.0
    unique_findings_std: float = 0.0
    fpr_mean: float = 0.0
    fpr_std: float = 0.0
    elapsed_mean: float = 0.0
    elapsed_std: float = 0.0

    # Confidence intervals (95%)
    path_coverage_ci: Tuple[float, float] = (0.0, 0.0)
    unique_findings_ci: Tuple[float, float] = (0.0, 0.0)

    def __post_init__(self) -> None:
        self._compute_stats()

    def _compute_stats(self) -> None:
        """Tính mean, std và CI từ run_metrics."""
        if not self.run_metrics:
            return

        coverages = [r.path_coverage_pct for r in self.run_metrics]
        findings = [float(r.unique_bola_findings) for r in self.run_metrics]
        fprs = [r.false_positive_rate for r in self.run_metrics]
        elapseds = [r.elapsed_seconds for r in self.run_metrics]

        self.path_coverage_mean = float(np.mean(coverages))
        self.path_coverage_std = float(np.std(coverages, ddof=1)) if len(coverages) > 1 else 0.0
        self.unique_findings_mean = float(np.mean(findings))
        self.unique_findings_std = float(np.std(findings, ddof=1)) if len(findings) > 1 else 0.0
        self.fpr_mean = float(np.mean(fprs))
        self.fpr_std = float(np.std(fprs, ddof=1)) if len(fprs) > 1 else 0.0
        self.elapsed_mean = float(np.mean(elapseds))
        self.elapsed_std = float(np.std(elapseds, ddof=1)) if len(elapseds) > 1 else 0.0

        # 95% CI (using t-distribution approximation for small n)
        self.path_coverage_ci = self._compute_ci(coverages)
        self.unique_findings_ci = self._compute_ci(findings)

    def _compute_ci(self, values: List[float], confidence: float = 0.95) -> Tuple[float, float]:
        """Tính confidence interval với t-distribution."""
        n = len(values)
        if n < 2:
            mean = np.mean(values) if values else 0.0
            return (float(mean), float(mean))

        from scipy import stats
        mean = np.mean(values)
        se = stats.sem(values)
        ci = stats.t.interval(confidence, df=n-1, loc=mean, scale=se)
        return (float(ci[0]), float(ci[1]))

    def to_dict(self) -> Dict[str, Any]:
        return {
            "variant": self.variant,
            "seeds": self.seeds,
            "n_runs": len(self.run_metrics),
            "path_coverage": {
                "mean": self.path_coverage_mean,
                "std": self.path_coverage_std,
                "ci_95": list(self.path_coverage_ci),
            },
            "unique_findings": {
                "mean": self.unique_findings_mean,
                "std": self.unique_findings_std,
                "ci_95": list(self.unique_findings_ci),
            },
            "false_positive_rate": {
                "mean": self.fpr_mean,
                "std": self.fpr_std,
            },
            "elapsed_seconds": {
                "mean": self.elapsed_mean,
                "std": self.elapsed_std,
            },
        }

    def __repr__(self) -> str:
        return (
            f"AggregatedMetrics({self.variant}: "
            f"coverage={self.path_coverage_mean:.1f}%±{self.path_coverage_std:.1f}, "
            f"findings={self.unique_findings_mean:.1f}±{self.unique_findings_std:.1f}, "
            f"FPR={self.fpr_mean:.3f})"
        )


class MetricsCalculator:
    """Tính toán và lưu metrics từ experiment results."""

    def __init__(self, output_dir: Path = Path("experiments/results")) -> None:
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def compute_run_metrics(
        self,
        run_id: str,
        seed: int,
        variant: str,
        findings: List[BolaFinding],
        all_endpoints: Set[str],
        elapsed_seconds: float,
        total_requests: int,
        aggregator: Optional[FindingAggregator] = None,
    ) -> RunMetrics:
        """Tính metrics cho một run."""
        endpoints_tested = {f.endpoint_pattern for f in findings}
        tp = sum(1 for f in findings if f.finding_type == FindingType.TRUE_POSITIVE)
        fp = sum(1 for f in findings if f.finding_type == FindingType.FALSE_POSITIVE)
        tn = sum(1 for f in findings if f.finding_type == FindingType.TRUE_NEGATIVE)
        inc = sum(1 for f in findings if f.finding_type == FindingType.INCONCLUSIVE)

        # Unique BOLA findings (deduplicated)
        unique_keys: Set[Tuple] = set()
        for f in findings:
            if f.finding_type == FindingType.TRUE_POSITIVE:
                unique_keys.add(f.dedup_key)

        metrics = RunMetrics(
            run_id=run_id,
            seed=seed,
            variant=variant,
            elapsed_seconds=elapsed_seconds,
            total_sequences=len(set(f.sequence_id for f in findings)),
            total_requests=total_requests,
            endpoints_tested=endpoints_tested,
            all_endpoints=all_endpoints,
            bola_true_positives=tp,
            bola_false_positives=fp,
            bola_true_negatives=tn,
            bola_inconclusive=inc,
            unique_bola_findings=len(unique_keys),
        )

        # Save individual run metrics
        out_file = self.output_dir / f"{run_id}_metrics.json"
        out_file.write_text(json.dumps(metrics.to_dict(), indent=2, ensure_ascii=False))
        logger.info("Run metrics saved: %s", out_file)
        return metrics

    def aggregate(
        self,
        variant: str,
        run_metrics_list: List[RunMetrics],
    ) -> AggregatedMetrics:
        """Tổng hợp metrics từ nhiều runs."""
        seeds = [m.seed for m in run_metrics_list]
        agg = AggregatedMetrics(
            variant=variant,
            seeds=seeds,
            run_metrics=run_metrics_list,
        )

        # Save aggregated metrics
        out_file = self.output_dir / f"aggregated_{variant}.json"
        out_file.write_text(json.dumps(agg.to_dict(), indent=2, ensure_ascii=False))
        logger.info("Aggregated metrics saved: %s", out_file)
        return agg

    @staticmethod
    def compare_variants(
        baseline_agg: AggregatedMetrics,
        stateful_agg: AggregatedMetrics,
    ) -> Dict[str, Any]:
        """So sánh baseline vs stateful và tạo comparison report."""
        from scipy import stats

        # Mann-Whitney U test cho unique_findings (non-parametric, small n)
        baseline_findings = [r.unique_bola_findings for r in baseline_agg.run_metrics]
        stateful_findings = [r.unique_bola_findings for r in stateful_agg.run_metrics]

        u_stat = p_value = None
        if len(baseline_findings) >= 2 and len(stateful_findings) >= 2:
            try:
                u_stat, p_value = stats.mannwhitneyu(
                    stateful_findings, baseline_findings, alternative="greater"
                )
            except Exception:
                pass

        # Coverage comparison
        baseline_coverage = [r.path_coverage_pct for r in baseline_agg.run_metrics]
        stateful_coverage = [r.path_coverage_pct for r in stateful_agg.run_metrics]

        return {
            "baseline": baseline_agg.to_dict(),
            "stateful": stateful_agg.to_dict(),
            "comparison": {
                "unique_findings_delta": stateful_agg.unique_findings_mean - baseline_agg.unique_findings_mean,
                "coverage_delta_pct": stateful_agg.path_coverage_mean - baseline_agg.path_coverage_mean,
                "fpr_delta": stateful_agg.fpr_mean - baseline_agg.fpr_mean,
                "mann_whitney_u": float(u_stat) if u_stat is not None else None,
                "p_value": float(p_value) if p_value is not None else None,
                "statistically_significant": (p_value is not None and p_value < 0.05),
            },
        }
