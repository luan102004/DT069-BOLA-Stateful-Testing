# DT069 — Kiểm thử tự động có trạng thái phát hiện lỗ hổng BOLA trên RESTful API

Đồ án môn **An toàn và Bảo mật Hệ thống Thông tin (2026–2027)** — Trường Đại học Tài nguyên và Môi trường TP. Hồ Chí Minh (Khoa Công nghệ Thông tin).

## Thông tin đề tài

| Mục | Nội dung |
|-----|----------|
| **Mã đề tài** | DT069 |
| **Sinh viên thực hiện** | Lưu Gia Luân (Lớp: CNPM_1) |
| **Giảng viên hướng dẫn** | Thầy Phạm Trọng Huynh |
| **Bài báo tham chiếu** | Jones, P., Williams, L., & Anthi, E. (2026). *The anatomy of an access control reader: a cybersecurity perspective*. Journal of Cybersecurity, 12(1), tyag008, Oxford University Press (DOI: 10.1093/cybsec/tyag008) |
| **Hệ thống mục tiêu** | Damn Vulnerable RESTaurant API Game (FastAPI + PostgreSQL, Docker, GPL-3.0) |
| **Công cụ sử dụng** | Python >= 3.10, Pytest, Schemathesis, Requests, HTTPX, Hypothesis, Docker Compose |
| **Địa chỉ Lab cục bộ** | `http://127.0.0.1:8091` |

## Cấu trúc thư mục

| Thư mục / Tệp | Nội dung |
|---------------|----------|
| `src/dt069/` | Mã nguồn chính: `lab/` (API client), `modeling/` (UserRegistry, ObjectGraph), `generation/` (SequenceGenerator), `oracle/` (BolaOracle), `minimize/` (DeltaDebugger), `baselines/` (Schemathesis), `metrics/`, `runners/` |
| `tests/` | Bộ kiểm thử tự động Pytest: `unit/` (25 tests), `negative/` (6 tests), `integration/` |
| `fixed_version/` | 3 bản vá bảo mật (`fix_order_bola.patch`, `fix_menu_bola.patch`, `fix_profile_idor.patch`), `DIFF.patch` và `regression_tests/` |
| `data/` | `raw/openapi.json` (đặc tả OpenAPI), `processed/` (endpoints, đồ thị phụ thuộc, thống kê), `ground_truth/` (5 lỗ hổng BOLA đã xác minh), `manifest/` |
| `experiments/` | Cấu hình YAML (`configs/`), kết quả 20 lượt chạy JSON thô (`results/raw/`), bảng tổng hợp (`results/aggregated/summary.csv`, `stats_tests.csv`, `ablation.csv`) |
| `scripts/` | Các script chuẩn bị dữ liệu, chạy thực nghiệm, tổng hợp kết quả và sinh biểu đồ/sơ đồ |
| `docs/` | Mô hình giải phẫu, mô hình kẻ tấn công, mô hình đe dọa, đạo đức thực nghiệm, ghi chú bài báo và các hình ảnh gốc (`paper_notes/figures/`) |
| `slides/` | Slide trình bày và thư mục `slides/charts/` chứa toàn bộ biểu đồ, sơ đồ khối và ảnh chụp kết quả kiểm thử |
| `report/` | Báo cáo Markdown và bảng đối chiếu |
| `docker/` | Cấu hình và hướng dẫn chạy môi trường Docker |
| `demo/` | Kịch bản hướng dẫn demo |

## Hướng dẫn cài đặt và chạy chương trình

### 1. Cài đặt môi trường Python

```bash
git clone https://github.com/luan102004/DT069-BOLA-Stateful-Testing.git
cd DT069-BOLA-Stateful-Testing

python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

pip install -r requirements.txt
```

### 2. Chạy bộ kiểm thử đơn vị và kiểm thử phủ định (Offline — không cần Docker)

```bash
python -m pytest tests/unit tests/negative -v
```

Kết quả kiểm chứng hiện tại: **31 passed, 1 warning in 0.82s**.

### 3. Dựng môi trường Lab Docker (Tùy chọn khi chạy thực nghiệm trực tiếp)

Clone ứng dụng mục tiêu **Damn Vulnerable RESTaurant API Game** vào `data/raw/Damn-Vulnerable-RESTaurant-API-Game` và khởi chạy bằng Docker Compose:

```bash
git clone https://github.com/theowni/Damn-Vulnerable-RESTaurant-API-Game.git data/raw/Damn-Vulnerable-RESTaurant-API-Game
cd data/raw/Damn-Vulnerable-RESTaurant-API-Game
docker compose up -d --build
cd ../../..
```

API Lab sẽ chạy cục bộ tại `http://127.0.0.1:8091` (xem tài liệu Swagger tại `http://127.0.0.1:8091/docs`).

### 4. Chuẩn bị dữ liệu, chạy thực nghiệm và tổng hợp kết quả

```bash
# Bước 1: Trích xuất 21 endpoints và dựng đồ thị phụ thuộc
python scripts/01_prepare_data.py

# Bước 2: Chạy thực nghiệm 4 biến thể (V0-V3) x 5 random seeds
python scripts/02_run_experiments.py

# Bước 3: Tổng hợp số liệu và kiểm định thống kê Mann-Whitney U
python scripts/03_aggregate.py
```

### 5. Áp dụng bản vá bảo mật và chạy kiểm thử hồi quy (Regression Tests)

```bash
cd data/raw/Damn-Vulnerable-RESTaurant-API-Game
git apply ../../../fixed_version/patches/fix_order_bola.patch
git apply ../../../fixed_version/patches/fix_menu_bola.patch
git apply ../../../fixed_version/patches/fix_profile_idor.patch
docker compose up -d --build
cd ../../..

python -m pytest fixed_version/regression_tests/ -v
```

## Tóm tắt kết quả thực nghiệm (20 lượt chạy trên Docker API)

| Biến thể | Số lượt (n) | BOLA Findings | Precision | Recall | F1-Score | FPR (%) | Requests | RAM đỉnh (MB) |
|----------|-------------|---------------|-----------|--------|----------|---------|----------|---------------|
| V0: Baseline (Schemathesis) | 5 | 0.00 ± 0.00 | 0.00 | 0.00 | 0.00 | 0.00% | 8.0 | 34.60 |
| V1: Stateful Single-role | 5 | 1.00 ± 0.00 | 1.00 | 0.20 | 0.33 | 0.00% | 7.0 | 28.50 |
| V2: Stateful Multi-role | 5 | 1.00 ± 0.00 | 1.00 | 0.20 | 0.33 | 0.00% | 14.0 | 25.58 |
| V3: Stateful + Minimizer | 5 | 1.00 ± 0.00 | 1.00 | 0.20 | 0.33 | 0.00% | 14.0 | 22.30 |

## An toàn và đạo đức nghiên cứu

- Toàn bộ thực nghiệm chỉ diễn ra trên container Docker cục bộ (`127.0.0.1:8091`), không quét hay tấn công hệ thống thật bên ngoài.
- Tất cả tài khoản và đơn hàng dùng trong kiểm thử đều là dữ liệu giả lập (synthetic data).
- Không lưu trữ mật khẩu thật, API key, token hay thông tin bí mật trong mã nguồn hoặc repository.
