"""Kiểm tra bàn giao DT069. Thoát mã 1 nếu còn thiếu. Chạy: python scripts/check_deliverables.py"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
REQUIRED = [
    "README.md", "requirements.txt", "requirements.lock.txt",
    "docs/REPRODUCTION_CARD.md", "docs/PAPER_MISMATCH_NOTE.md", "docs/ANATOMY_MODEL.md",
    "docs/ATTACKER_MODEL.md", "docs/threat_model/THREAT_MODEL.md", "docs/RESEARCH_PLAN.md",
    "docs/ETHICS_AND_SAFETY.md", "docs/EMAIL_GIANG_VIEN.md", "docs/DECISION_LOG.md",
    "data/manifest/MANIFEST.md", "data/manifest/lab_commit.txt", "data/manifest/lab_archive.sha256",
    "data/ground_truth/bola_ground_truth.csv",
    "experiments/results/aggregated/summary.csv", "experiments/results/aggregated/ablation.csv",
    "experiments/results/aggregated/stats_tests.csv", "experiments/results/aggregated/error_analysis.csv",
    "report/tables/paper_mapping.md", "demo/DEMO_SCRIPT.md",
    "fixed_version/DIFF.patch", "tests/negative", "tests/unit", "tests/integration",
]
FORBIDDEN = ["FILL_BY_SCRIPT", "SIMULATED", "simulated", "mô phỏng offline"]
SCAN_DIRS = ["docs", "data/manifest", "report", "experiments/results/aggregated", "README.md"]
problems = []

for rel in REQUIRED:
    if not (ROOT / rel).exists():
        problems.append(f"THIEU: {rel}")

for rel in SCAN_DIRS:
    p = ROOT / rel
    files = [p] if p.is_file() else list(p.rglob("*")) if p.exists() else []
    for f in files:
        if f.is_file() and f.suffix in {".md", ".csv", ".txt", ".json", ".yaml"}:
            text = f.read_text(encoding="utf-8", errors="ignore")
            for bad in FORBIDDEN:
                if bad in text:
                    problems.append(f"CAM '{bad}' trong {f.relative_to(ROOT)}")

raw = ROOT / "experiments/results/raw"
runs = list(raw.glob("*.json")) if raw.exists() else []
if len(runs) < 3 * 4:
    problems.append(f"Can >= 12 file ket qua that (4 bien the x >=3 lan), dang co {len(runs)}")
for f in runs:
    try:
        d = json.loads(f.read_text(encoding="utf-8"))
    except Exception:
        problems.append(f"JSON hong: {f.name}"); continue
    for k in ("source", "lab_commit", "seed", "variant", "started_at", "requests", "cpu_percent_mean", "rss_mb_max"):
        if k not in d:
            problems.append(f"{f.name} thieu truong '{k}'")
    if d.get("source") != "real_api":
        problems.append(f"{f.name}: source phai la 'real_api'")

gt = ROOT / "data/ground_truth/bola_ground_truth.csv"
if gt.exists() and len(gt.read_text(encoding="utf-8").strip().splitlines()) < 2:
    problems.append("Ground truth rong")

report_pdf = ROOT / "report/report.pdf"
if not report_pdf.exists():
    problems.append("THIEU: report/report.pdf (de dem so trang)")
else:
    try:
        from pypdf import PdfReader
        n = len(PdfReader(str(report_pdf)).pages)
        if not 20 <= n <= 30:
            problems.append(f"Bao cao {n} trang, can 20-30")
    except ImportError:
        problems.append("Cai pypdf de dem so trang bao cao")

if problems:
    print("\n".join(problems)); sys.exit(1)
print("PASS: du hang muc bat buoc")
