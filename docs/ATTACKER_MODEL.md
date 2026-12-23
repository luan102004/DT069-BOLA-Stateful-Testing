# Mô hình kẻ tấn công (BOLA) — DT069

> Tách riêng từ THREAT_MODEL.md theo yêu cầu bản prompt đầy đủ.  
> Phương pháp adapted từ phần "Attacker model" trong paper: Jones, Williams, Anthi (2026).

---

## 1. Định nghĩa kẻ tấn công

| Thuộc tính | Mô tả |
|---|---|
| **Loại** | Insider / Authenticated user (không phải external attacker) |
| **Năng lực** | Người dùng hợp lệ, có token JWT riêng, biết cấu trúc API (từ `/docs` hoặc reverse engineering) |
| **Kiến thức** | Biết hoặc có thể đoán/brute-force object ID (integer sequential ID trong DVRA) |
| **Vị trí** | Đã đăng nhập vào hệ thống; gửi HTTP request hợp lệ |
| **Mục tiêu chính** | Đọc, sửa, hoặc xoá object của người dùng khác |
| **Ngoài phạm vi** | Tấn công mật khẩu, SQL injection, XSS, DoS, khai thác hạ tầng Docker |

---

## 2. Ma trận kịch bản tấn công

| ID | Attacker | Token của | Thao tác | Target | Loại BOLA |
|---|---|---|---|---|---|
| **A1** | Customer_A | Customer_A | GET `/orders/{B_order_id}` | Order của Customer_B | **Horizontal BOLA** |
| **A2** | Customer_A | Customer_A | PUT `/orders/{B_order_id}` | Sửa order của Customer_B | Horizontal BOLA |
| **A3** | Customer_A | Customer_A | DELETE `/orders/{B_order_id}` | Xoá order của Customer_B | Horizontal BOLA |
| **A4** | Customer_A | Customer_A | GET `/orders/{B_order_id}/status` | Xem trạng thái order của B | Horizontal BOLA |
| **A5** | Customer_A | Customer_A | PATCH `/auth/profile` + body `user_id=B` | Sửa profile của Customer_B | Horizontal IDOR |
| **A6** | Customer_A | Customer_A | DELETE `/menu/{item_id}` | Xoá menu item (cần Chef) | **Vertical BOLA** |
| **A7** | Customer_A | Customer_A | PUT `/menu/{item_id}` | Sửa menu item (cần Chef) | Vertical BOLA |
| **A8** | Customer_A | Customer_A | PUT `/users/{user_id}/role` | Leo thang vai trò lên Chef | **Privilege Escalation** |
| **A9** | Unauthenticated | Không có | GET `/auth/profile` | Truy cập endpoint cần auth | Auth Bypass |

---

## 3. Giả định và ràng buộc

**Giả định:**
- Attacker có tài khoản hợp lệ (đã đăng ký qua `POST /auth/signup`)
- Object IDs là integer sequential (dễ enumerate: 1, 2, 3...)
- Attacker biết hoặc có thể tìm được ID của object thuộc user khác (qua `/orders`, side-channel)
- API chạy trong lab cục bộ (http://127.0.0.1:8091); không phải production

**Ràng buộc:**
- Chỉ test trong lab cục bộ — xem `docs/ETHICS_AND_SAFETY.md`
- Dữ liệu test là synthetic (tài khoản test, đơn hàng giả)
- Không brute-force password; token luôn hợp lệ (attacker đã đăng nhập thành công)

---

## 4. Phân loại BOLA (theo OWASP API Security Top 10 - API1:2023)

```
BOLA
├── Horizontal BOLA (IDOR): cùng vai trò, khác user
│   ├── A1–A5: Customer truy cập tài nguyên Customer khác
│   └── Điều kiện phát hiện: response 200 + chứa data của victim
│
└── Vertical BOLA: vai trò thấp truy cập endpoint vai trò cao
    ├── A6–A7: Customer thực hiện thao tác Chef-only
    ├── A8: Customer leo thang thành Chef
    └── Điều kiện phát hiện: response 200 thay vì 403 expected
```

---

## 5. Oracle phán định (tóm tắt)

| Response | Điều kiện thêm | Kết luận |
|---|---|---|
| 401 / 403 | — | True Negative (quyền được enforce) |
| 404 | Object không tồn tại | True Negative |
| 200 | Endpoint public (GET /menu, /healthcheck) | True Negative (FP prevention) |
| 200 | Attacker có vai trò ≥ vai trò cần thiết | True Negative |
| 200 | Attacker truy cập object của MÌNH | True Negative |
| 200 | Response chứa data của victim | **True Positive (BOLA!)** |
| 200 | Không rõ data của ai | Inconclusive (cần manual review) |

---

*Ngày tạo: 2026-10-20 | Người tạo: DT069 nhóm*
