#!/usr/bin/env bash
# Chạy ma trận thí nghiệm: baseline + stateful variants, >= 3 seeds.
# Yêu cầu: API đang chạy tại http://127.0.0.1:8091
set -euo pipefail
cd "$(dirname "$0")/.."

export PYTHONPATH="src:$PYTHONPATH"

echo "========================================"
echo " DT069 — Experiment Matrix Runner"
echo "========================================"

# Kiểm tra API available
if ! curl -fsS http://127.0.0.1:8091/healthcheck > /dev/null 2>&1; then
    echo "[ERROR] API not reachable at http://127.0.0.1:8091"
    echo "        Run 'bash scripts/00_setup_lab.sh' first."
    exit 1
fi

echo "[✓] API is reachable."

# Tạo thư mục output
mkdir -p experiments/{results,logs,artifacts,configs}

# Lưu config trước khi chạy (không sửa sau khi có kết quả)
CONFIG_SNAPSHOT="experiments/configs/run_config_$(date -u +%Y%m%d_%H%M%S).json"
cat > "$CONFIG_SNAPSHOT" << 'EOF'
{
    "seeds": [42, 123, 7],
    "api_url": "http://127.0.0.1:8091",
    "variants": ["baseline", "stateful_single", "stateful_multi"],
    "max_examples_baseline": 30,
    "timeout_seconds": 300,
    "run_minimizer": true
}
EOF
echo "[✓] Config snapshot saved: $CONFIG_SNAPSHOT"

# Chạy experiments qua Python runner
echo ""
echo "[RUN] Starting experiment matrix..."
python -c "
import sys, json, time
sys.path.insert(0, 'src')

from dt069.runners.experiment_runner import ExperimentRunner
from dt069.utils.logging_utils import setup_logging
from pathlib import Path

setup_logging(log_dir=Path('experiments/logs'), run_id='matrix', verbose=False)

runner = ExperimentRunner(
    api_url='http://127.0.0.1:8091',
    results_dir=Path('experiments/results'),
    logs_dir=Path('experiments/logs'),
    artifacts_dir=Path('experiments/artifacts'),
)

if not runner.setup_lab():
    print('[ERROR] Lab setup failed!')
    sys.exit(1)

print('[✓] Lab setup complete.')
print('')

summary = runner.run_full_matrix(
    seeds=[42, 123, 7],
    run_baseline=True,
    run_stateful=True,
)

runner.close()

print('')
print('========================================')
print(' Experiment matrix complete!')
print(f' Results dir: experiments/results/')
print('========================================')
print(json.dumps(summary, indent=2))
"

echo ""
echo "[✓] All experiments finished."
echo "    Run 'python scripts/03_aggregate.py' next."
