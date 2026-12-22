# DEMO GUIDE — DT069

## Chuẩn bị

```bash
# 1. Cài dependencies
pip install -r requirements.lock.txt

# 2. Start DVR API (cần Docker)
bash scripts/00_setup_lab.sh
# Đợi API sẵn sàng tại http://127.0.0.1:8091

# 3. Verify
curl http://127.0.0.1:8091/healthcheck
```

## Demo 1: Chạy unit tests (offline)

```bash
# Không cần API server
python -m pytest tests/unit/ tests/negative/ -v
# Expected: 31 passed
```

## Demo 2: Prepare data

```bash
python scripts/01_prepare_data.py
# Output:
# [1/3] Parsing OpenAPI spec...
# [2/3] Computing data quality stats...
# [3/3] Building endpoint dependency graph...
# ✓ Data preparation complete.
```

## Demo 3: Chạy stateful tester (cần API)

```bash
# Chạy 1 seed nhanh
python -m dt069.runners.run_experiment --seed 42 --variant stateful_multi --verbose
# Output: BOLA findings, coverage, timing
```

## Demo 4: Full experiment matrix

```bash
bash scripts/02_run_experiments.sh
# Chạy baseline + stateful × 3 seeds
# ~5-10 phút tùy máy
```

## Demo 5: Tổng hợp kết quả

```bash
python scripts/03_aggregate.py
# Output: bảng so sánh trong report/tables/experiment_comparison.md
```

## Demo 6: Fixed version

```bash
# Áp dụng patches
cd data/raw/Damn-Vulnerable-RESTaurant-API-Game
git apply ../../../fixed_version/patches/fix_order_bola.patch
git apply ../../../fixed_version/patches/fix_menu_bola.patch
git apply ../../../fixed_version/patches/fix_profile_idor.patch
docker compose up --build -d
cd ../../../

# Chạy regression tests
python -m pytest fixed_version/regression_tests/ -v
# Expected: 3 passed (BOLA biến mất)
```

## Demo 7: Swagger UI

Mở trình duyệt tại: http://127.0.0.1:8091/docs

Minh họa:
1. Login với Customer A → nhận token
2. Tạo order (POST /orders) → ghi lại order_id
3. Login với Customer B → nhận token khác
4. Thử GET /orders/{order_id_của_A} → xem có trả về 200 không (BOLA!)

## Ghi chú an toàn

- ⚠️ Chỉ chạy trong lab cục bộ (127.0.0.1)
- ⚠️ Không deploy lên server thật
- ⚠️ Dữ liệu test hoàn toàn synthetic
