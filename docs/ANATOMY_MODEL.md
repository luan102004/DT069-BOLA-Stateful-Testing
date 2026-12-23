# Mô hình giải phẫu hệ thống kiểm soát truy cập API (áp dụng phương pháp của paper)

> Dựa trên phương pháp "anatomy" trong: Jones, Williams, Anthi, "The anatomy of an access control reader: a cybersecurity perspective", Journal of Cybersecurity 12(1), 2026, tyag008.  
> Áp dụng sang domain Web API (REST) — **KHÔNG phải tái lập số liệu**, chỉ tái lập phương pháp luận.

---

## 1. Ánh xạ 6 thành phần từ PACS sang API

Paper mô tả chuỗi vật lý:  
`Cardholder → Credential → Reader → ACU → Access Control Server → Admin Client`

Tương ứng cho **Damn Vulnerable RESTaurant API** (xác minh từ `app/` trong repo):

| Thành phần trong paper | Tương ứng trong API | Bằng chứng từ repo |
|---|---|---|
| **Cardholder** (người giữ thẻ) | Người dùng đã đăng nhập (vai trò: Chef, Employee, Customer) | `app/db/models.py` — `class UserRole(str, Enum)` |
| **Credential** (thẻ định danh) | JWT Bearer token trả về từ `POST /auth/token` | `app/apis/auth/auth.py` — `create_access_token()` |
| **Reader** (đọc định danh, chuyển ACU) | HTTP client gửi `Authorization: Bearer <token>` | OpenAPI spec — SecurityScheme `OAuth2PasswordBearer` |
| **ACU** (quyết định cấp quyền tại chỗ) | Hàm kiểm tra quyền trong từng endpoint handler | `app/apis/orders/crud.py` — thiếu `customer_id` filter (BOLA) |
| **Access Control Server** (nguồn sự thật) | Cơ sở dữ liệu PostgreSQL (bảng `users`, `orders`, `menu_items`) | `app/db/models.py` — SQLAlchemy models |
| **Admin Client** (quản trị hệ thống) | Endpoint `/admin/*` và `PUT /users/{user_id}/role` | `app/apis/admin/`, `app/apis/users/` |

---

## 2. Phân tích C/I/A cho từng thành phần

| Thành phần | Confidentiality (Bí mật) | Integrity (Toàn vẹn) | Availability (Sẵn sàng) |
|---|---|---|---|
| **Người dùng / Vai trò** | Mật khẩu được hash (bcrypt); nhưng không có rate-limit login → brute-force risk | Vai trò có thể bị leo thang qua `PUT /users/{id}/role` nếu thiếu authorization | N/A trực tiếp |
| **JWT Token** | Token không có refresh rotation; lifetime cố định | Token không có revocation list → nếu lộ, không thu hồi được | Token hết hạn → user phải đăng nhập lại |
| **HTTP Request / Reader layer** | Không có TLS trong lab local (HTTP) → sniffable trong LAN (chấp nhận được trong lab) | Không có request signing; token có thể bị replay | Không có rate limiting → DoS dễ dàng |
| **Endpoint handler / ACU** | **BOLA:** handler không kiểm tra `order.customer_id == current_user.id` → rò rỉ data | Attacker sửa/xoá object của người khác | Handler không có timeout → long-running query risk |
| **PostgreSQL / Server** | Chỉ truy cập qua ORM; không expose port trực tiếp ra ngoài | Foreign key constraints bảo vệ referential integrity | Container single-instance; không có replica |
| **Endpoint Admin** | `/admin/disk-stats`, `/admin/db-backup` cần Chef-only; nếu thiếu role check → info leak | `POST /admin/db-backup` có thể bị trigger tuỳ tiện | Backup có thể làm chậm hệ thống |

---

## 3. Luồng kiểm soát truy cập (chuỗi request)

```
[DT069 Tester]
      │
      │  POST /auth/token  {username, password}
      ▼
[FastAPI app]  ← RolesBasedAuthChecker (app/utils/auth.py)
      │
      │  JWT token  →  Bearer Header
      │
      ▼
[Endpoint handler]  ← ĐIỂM KIỂM TRA QUYỀN (ACU analog)
      │
      │  query(Order).filter(Order.id == order_id)   ← KHÔNG có .filter(Order.customer_id == user.id)
      ▼
[PostgreSQL]   →   Response 200 + data của victim  →  BOLA!
```

---

## 4. Bề mặt tấn công BOLA (object ID endpoints)

Dựa trên phân tích source code `app/apis/` và OpenAPI spec:

| Endpoint | Method | Object ID | Vai trò cần | BOLA risk | Bằng chứng |
|---|---|---|---|---|---|
| `/orders/{order_id}` | GET | `order_id` | Customer (own) | **HIGH** | `app/apis/orders/crud.py` thiếu ownership check |
| `/orders/{order_id}` | PUT | `order_id` | Customer (own) | HIGH | Như trên |
| `/orders/{order_id}` | DELETE | `order_id` | Customer (own) | HIGH | Như trên |
| `/orders/{order_id}/status` | GET | `order_id` | Customer (own) | HIGH | Status endpoint cũng thiếu check |
| `/menu/{item_id}` | PUT | `item_id` | Chef only | **VERTICAL** | `app/tests/vulns/level_1_*.py` |
| `/menu/{item_id}` | DELETE | `item_id` | Chef only | **VERTICAL** | `app/tests/vulns/level_1_*.py` |
| `/users/{user_id}/role` | PUT | `user_id` | Chef only | **CRITICAL** | `app/tests/vulns/level_3_*.py` |
| `/auth/profile` | PATCH | implicit | Self only | IDOR | `app/tests/vulns/level_2_*.py` |
| `/referral/claim/{code}` | POST | `code` | Customer | LOW | code guessable |

---

## 5. Tiêu chí bao gồm / loại trừ (theo phương pháp của paper)

**Bao gồm:**
- Endpoint nhận object ID trong path/query/body
- Endpoint liên quan đến tài nguyên thuộc sở hữu user (orders, profile, referrals)
- Endpoint có phân quyền theo vai trò (menu, users, admin)

**Loại trừ:**
- Endpoint public không cần xác thực: `GET /menu`, `GET /healthcheck`
- Endpoint chỉ trả metadata không nhạy cảm
- Tấn công ngoài phạm vi BOLA: SQL injection, XSS, DoS

---

*Ngày tạo: 2026-10-20 | Người tạo: DT069 nhóm | Dựa trên: app/ repository + paper taxonomy*
