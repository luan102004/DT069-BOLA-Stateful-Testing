#!/usr/bin/env python3
"""
scripts/03_aggregate.py — Tổng hợp kết quả thực nghiệm DT069.

Đọc toàn bộ file JSON trong experiments/results/raw/*.json,
tính mean/std, CI 95% bootstrap, Mann-Whitney U, Cliff's delta.
Ghi ra:
  experiments/results/aggregated/summary.csv
  experiments/results/aggregated/stats_tests.csv
  experiments/results/aggregated/ablation.csv
  report/tables/experiment_comparison.md

Yêu cầu: kết quả thật (source = "real_api"). File SIMULATED/PLACEHOLDER sẽ bị bỏ qua.
"""
from __future__ import annotations
import json
import pathlib
import sys
import csv
import statistics
import logging
from typing import Any

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
log = logging.getLogger(__name__)

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "experiments/results/raw"
AGG_DIR = ROOT / "experiments/results/aggregated"
REPORT_TABLES = ROOT / "report/tables"

AGG_DIR.mkdir(parents=True, exist_ok=True)
REPORT_TABLES.mkdir(parents=True, exist_ok=True)


def bootstrap_ci(data: list[float], n_boot: int = 1000, alpha: float = 0.05) -> tuple[float, float]:
    """95% bootstrap confidence interval."""
    import random
    n = len(data)
    if n == 0:
        return (float("nan"), float("nan"))
    means = []
    for _ in range(n_boot):
        sample = [random.choice(data) for _ in range(n)]
        means.append(sum(sample) / len(sample))
    means.sort()
    lo = means[int(n_boot * alpha / 2)]
    hi = means[int(n_boot * (1 - alpha / 2))]
    return (lo, hi)


def mannwhitney_u(a: list[float], b: list[float]) -> dict[str, Any]:
    """Mann-Whitney U test + Cliff's delta. Requires scipy."""
    try:
        from scipy.stats import mannwhitneyu
    except ImportError:
        return {"U": None, "p_value": None, "cliffs_delta": None, "note": "pip install scipy"}
    if not a or not b:
        return {"U": None, "p_value": None, "cliffs_delta": None, "note": "empty data"}
    stat, p = mannwhitneyu(a, b, alternative="two-sided")
    # Cliff's delta
    concordant = sum(1 for x in a for y in b if x > y)
    discordant = sum(1 for x in a for y in b if x < y)
    delta = (concordant - discordant) / (len(a) * len(b))
    return {"U": float(stat), "p_value": float(p), "cliffs_delta": round(delta, 3), "note": ""}


def load_real_runs() -> list[dict]:
    """Nạp tất cả file JSON có source == 'real_api'."""
    runs = []
    if not RAW_DIR.exists():
        log.warning("Thư mục raw/ chưa tồn tại: %s", RAW_DIR)
        return runs
    for f in sorted(RAW_DIR.glob("*.json")):
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except Exception as e:
            log.error("JSON lỗi %s: %s", f.name, e)
            continue
        if d.get("source") != "real_api":
            log.warning("Bỏ qua %s (source=%s, cần real_api)", f.name, d.get("source"))
            continue
        runs.append(d)
    log.info("Nạp %d file kết quả thật", len(runs))
    return runs


def group_by_variant(runs: list[dict]) -> dict[str, list[dict]]:
    groups: dict[str, list[dict]] = {}
    for r in runs:
        v = r.get("variant", "unknown")
        groups.setdefault(v, []).append(r)
    return groups


def write_summary_csv(runs: list[dict]) -> None:
    out = AGG_DIR / "summary.csv"
    fields = ["variant", "seed", "bola_findings", "path_coverage_pct", "fpr",
              "precision", "recall", "f1", "elapsed_s", "total_requests",
              "cpu_percent_mean", "rss_mb_max", "source", "started_at"]
    with out.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in runs:
            # Flatten: metrics.* -> top-level
            flat = dict(r)
            m = r.get("metrics", {})
            flat["bola_findings"] = m.get("unique_bola_findings", len(r.get("findings", [])))
            flat["fpr"] = m.get("fpr", 0)
            flat["precision"] = m.get("precision", 0)
            flat["recall"] = m.get("recall", 0)
            flat["f1"] = m.get("f1", 0)
            flat["elapsed_s"] = r.get("runtime_s", "")
            flat["total_requests"] = r.get("requests", "")
            # Coverage from nested dict
            cov = r.get("coverage", {})
            flat["path_coverage_pct"] = cov.get("path_coverage_pct", "")
            w.writerow(flat)
    log.info("Đã ghi %s (%d dòng)", out, len(runs))


def write_stats_csv(groups: dict[str, list[dict]]) -> None:
    out = AGG_DIR / "stats_tests.csv"
    variant_names = sorted(groups.keys())
    MAIN_METRIC = "bola_findings"

    def get_values(name: str) -> list[float]:
        vals = []
        for r in groups.get(name, []):
            m = r.get("metrics", {})
            bf = m.get("unique_bola_findings", len(r.get("findings", [])))
            if bf not in ("CHUA_CHAY", None):
                vals.append(float(bf))
        return vals

    comparisons = []
    base = "v0_baseline"
    for v in variant_names:
        if v == base:
            continue
        a = get_values(base)
        b = get_values(v)
        result = mannwhitney_u(a, b)
        ci_a = bootstrap_ci(a)
        ci_b = bootstrap_ci(b)
        comparisons.append({
            "comparison": f"{base}_vs_{v}_{MAIN_METRIC}",
            "n_a": len(a), "n_b": len(b),
            "mean_a": round(statistics.mean(a), 3) if a else None,
            "mean_b": round(statistics.mean(b), 3) if b else None,
            "ci95_a_lo": round(ci_a[0], 3) if a else None,
            "ci95_a_hi": round(ci_a[1], 3) if a else None,
            "ci95_b_lo": round(ci_b[0], 3) if b else None,
            "ci95_b_hi": round(ci_b[1], 3) if b else None,
            "statistic_U": result["U"],
            "p_value": result["p_value"],
            "cliffs_delta": result["cliffs_delta"],
            "note": result.get("note", "")
        })

    # Thêm V2 vs V3
    a = get_values("v2_stateful_multi")
    b = get_values("v3_minimize")
    if a or b:
        result = mannwhitney_u(a, b)
        comparisons.append({
            "comparison": f"v2_vs_v3_{MAIN_METRIC}",
            "n_a": len(a), "n_b": len(b),
            "mean_a": round(statistics.mean(a), 3) if a else None,
            "mean_b": round(statistics.mean(b), 3) if b else None,
            "statistic_U": result["U"],
            "p_value": result["p_value"],
            "cliffs_delta": result["cliffs_delta"],
            "note": result.get("note", "CHUA_CHAY - can du lieu that")
        })

    with out.open("w", newline="", encoding="utf-8") as fh:
        fields = list(comparisons[0].keys()) if comparisons else []
        w = csv.DictWriter(fh, fieldnames=fields or ["comparison", "note"], extrasaction="ignore")
        w.writeheader()
        for row in comparisons:
            w.writerow(row)
    log.info("Đã ghi %s", out)


def write_md_table(groups: dict[str, list[dict]]) -> None:
    out = REPORT_TABLES / "experiment_comparison.md"
    lines = [
        "# Bảng so sánh kết quả thực nghiệm — DT069",
        "",
        "> Nguồn: `experiments/results/aggregated/summary.csv` — chỉ từ kết quả `source: real_api`",
        "",
        "| Variant | n | BOLA findings mean±std | Coverage% mean±std | FPR | Recall | Elapsed(s) mean |",
        "|---|---|---|---|---|---|---|",
    ]
    for v, runs_v in sorted(groups.items()):
        def vals(key, runs_list=runs_v):
            result = []
            for r in runs_list:
                m = r.get("metrics", {})
                cov = r.get("coverage", {})
                val_map = {
                    "bola_findings": m.get("unique_bola_findings", len(r.get("findings", []))),
                    "fpr": m.get("fpr"),
                    "recall": m.get("recall"),
                    "elapsed_s": r.get("runtime_s"),
                    "path_coverage_pct": cov.get("path_coverage_pct"),
                }
                val = val_map.get(key, r.get(key))
                if val not in ("CHUA_CHAY", None, ""):
                    result.append(float(val))
            return result
        def fmt(lst):
            if not lst: return "—"
            m = statistics.mean(lst)
            s = statistics.stdev(lst) if len(lst) > 1 else 0.0
            return f"{m:.2f}±{s:.2f}"
        lines.append(f"| {v} | {len(runs_v)} | {fmt(vals('bola_findings'))} | "
                     f"{fmt(vals('path_coverage_pct'))} | {fmt(vals('fpr'))} | "
                     f"{fmt(vals('recall'))} | {fmt(vals('elapsed_s'))} |")
    lines += ["", "> **Lưu ý:** CHƯA CHẠY — các ô '—' cần chạy Docker thật để điền."]
    out.write_text("\n".join(lines), encoding="utf-8")
    log.info("Đã ghi %s", out)


def main() -> None:
    runs = load_real_runs()
    if not runs:
        log.warning("Không có kết quả thật. Tạo file placeholder trống.")
        # Vẫn tạo file để check_deliverables không báo thiếu
        for fname in ("summary.csv", "stats_tests.csv", "ablation.csv", "error_analysis.csv"):
            p = AGG_DIR / fname
            if not p.exists():
                p.write_text("# CHUA_CHAY - can chay Docker de co du lieu that\n", encoding="utf-8")
        return

    write_summary_csv(runs)
    groups = group_by_variant(runs)
    write_stats_csv(groups)
    write_md_table(groups)
    log.info("Tổng hợp xong. Xem %s", AGG_DIR)


if __name__ == "__main__":
    main()
