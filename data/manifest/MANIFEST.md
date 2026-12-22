# Manifest dữ liệu — DT069

| Mục | Giá trị |
|---|---|
| **Nguồn** | https://github.com/theowni/Damn-Vulnerable-RESTaurant-API-Game |
| **Giấy phép** | GNU GPL v3.0 (xem file LICENSE trong repo) |
| **Điều khoản sử dụng** | Cố tình chứa lỗ hổng, chỉ dùng cục bộ cho học tập, không đưa lên máy chủ công khai |
| **Stack** | Python FastAPI + PostgreSQL, chạy bằng Docker |
| **Commit** | Xem `data/manifest/lab_commit.txt` (điền sau khi chạy `bash scripts/00_setup_lab.sh`) |
| **Ngày tải** | Xem `data/manifest/download_date.txt` (điền sau khi chạy setup) |
| **Checksum** | Xem `data/manifest/lab_archive.sha256` và `data/manifest/openapi.sha256` |
| **Ghi chú** | Repo ghi chú rằng writeup công bố trước 14/11/2024 có thể ứng với commit `8ab2e0a` (bản cũ hơn) |

## Dữ liệu dẫn xuất

| File | Mô tả | Nguồn | Script tạo |
|---|---|---|---|
| `data/raw/openapi.json` | OpenAPI spec lấy từ API đang chạy | GET http://127.0.0.1:8091/openapi.json | `scripts/00_setup_lab.sh` |
| `data/processed/endpoints.json` | Danh sách endpoint đã parse | `data/raw/openapi.json` | `scripts/01_prepare_data.py` |
| `data/processed/endpoint_graph.json` | Dependency graph | Source code analysis | `scripts/01_prepare_data.py` |
| `data/processed/data_quality.json` | Thống kê schema, endpoint count | OpenAPI spec | `scripts/01_prepare_data.py` |
| `data/ground_truth/bola_ground_truth.csv` | BOLA ground truth | Đọc `app/tests/vulns/` trong repo | Lập thủ công, xem file |

## Schema API (xác minh từ `app/db/models.py`)

**UserRole:**
```python
class UserRole(str, Enum):
    CHEF = "Chef"       # Quản trị menu, users, system
    EMPLOYEE = "Employee"  # Xem/giao orders
    CUSTOMER = "Customer"  # Tạo orders, profile, referrals
```

**Order:** `id: int, customer_id: int (FK→User), items: list, status: OrderStatus`

**MenuItem:** `id: int, name: str, price: float, description: str`

## Điều kiện sử dụng

- Repo được phép sử dụng cho học tập và nghiên cứu theo GPL-3.0
- **Không** được deploy lên máy chủ công khai
- Chỉ chạy trong lab cục bộ (container bind 127.0.0.1)
- DT069 chỉ tạo dữ liệu test synthetic

## Ngăn rò rỉ / deduplication

- Không áp dụng ML model → không có train-test split
- Oracle không điều chỉnh dựa trên kết quả đang đánh giá (independence)
- Seeds cố định và document trước khi chạy
- BOLA findings deduplicate theo `(endpoint_pattern, attacker_role, victim_role, finding_type)`
