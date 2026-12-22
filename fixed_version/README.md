# Fixed Version — BOLA Patches cho Damn Vulnerable RESTaurant API

## Mô tả

Thư mục này chứa các bản vá (patches) cho BOLA vulnerabilities được phát hiện
trong quá trình thực nghiệm. Mỗi patch được đặt dưới dạng diff để áp dụng lên
source code gốc của repo.

## Bước sử dụng

```bash
# Từ thư mục root của repo DVR đã clone
cd data/raw/Damn-Vulnerable-RESTaurant-API-Game

# Áp dụng từng patch
git apply ../../../fixed_version/patches/fix_order_bola.patch
git apply ../../../fixed_version/patches/fix_menu_bola.patch
git apply ../../../fixed_version/patches/fix_profile_idor.patch

# Rebuild container
docker compose up --build -d

# Chạy regression tests
cd ../../../
python -m pytest fixed_version/regression_tests/ -v
```

## Danh sách Patches

| Patch | Vulnerability | Mô tả fix |
|-------|-------------|-----------|
| `fix_order_bola.patch` | GET /orders/{id} — Horizontal BOLA | Thêm check `order.customer_id == current_user.id` |
| `fix_menu_bola.patch` | DELETE /menu/{id} — Vertical BOLA | Thêm role check `required_roles=[Chef]` thực thi đúng |
| `fix_profile_idor.patch` | PATCH /auth/profile — IDOR | Loại bỏ user_id từ request body, dùng token user ID |

## Verification

Sau khi áp dụng patches:
1. Chạy lại stateful tester → BOLA findings phải = 0 cho endpoints đã vá
2. Chạy regression tests → tất cả phải PASS
3. Chạy functional tests của repo gốc → không regression
