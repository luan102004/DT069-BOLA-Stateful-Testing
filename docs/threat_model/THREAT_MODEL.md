# THREAT MODEL — DT069 BOLA Detection Lab

## Tổng quan

**System:** Damn Vulnerable RESTaurant API (FastAPI + PostgreSQL, Docker)
**Scope:** Chỉ trong lab cục bộ (127.0.0.1:8091). Không tấn công hệ thống thật.
**Ngày:** 2026-10-12

---

## 1. Trust Boundaries

```
[DT069 Tester] ──HTTP──> [127.0.0.1:8091] ──SQLAlchemy──> [PostgreSQL]
      |                        |
      |                   [FastAPI app]
      |                   [Auth middleware]
      |                   [RolesBasedAuthChecker]
      |
[Test Scripts] (local)
```

**Trust boundaries:**
- TB1: HTTP request từ tester tới API (TLS không cần trong lab local)
- TB2: FastAPI authorization middleware (điểm kiểm soát chính)
- TB3: Database queries (chỉ được truy cập qua app, không trực tiếp)

---

## 2. Attacker Model (cho mục đích testing)

| # | Actor | Quyền ban đầu | Mục tiêu tấn công |
|---|-------|---------------|------------------|
| A1 | Customer_A | Token Customer hợp lệ | Truy cập orders/profile của Customer_B |
| A2 | Customer_A | Token Customer hợp lệ | Gọi endpoint chỉ dành cho Employee/Chef |
| A3 | Unauthenticated | Không có token | Gọi endpoint cần xác thực |

**Loại BOLA:**
- **Horizontal BOLA (IDOR):** A1 type — cùng role, khác user
- **Vertical BOLA:** A2 type — leo thang role
- **Unauthenticated Access:** A3 type — bypass hoàn toàn

---

## 3. Endpoint Attack Surface

Dựa trên source code của repo (modules: auth, menu, orders, referrals, users, admin):

| Module | Endpoint pattern | Object ID? | BOLA risk | Notes |
|--------|----------------|-----------|-----------|-------|
| auth | POST /auth/token | No | Low | Login, public |
| auth | GET /auth/profile | No (own) | Medium | IDOR nếu có ID param |
| auth | PUT/PATCH /auth/profile | No (own) | Medium | Vertical BOLA |
| auth | POST /auth/register | No | Low | Public |
| auth | POST /auth/reset-password | No | Low | |
| menu | GET /menu | No | Low | Public endpoint |
| menu | GET /menu/{id} | Yes | Low | Public read |
| menu | POST /menu | No | High | Chef-only create |
| menu | PUT /menu/{id} | Yes | High | Chef-only update |
| menu | DELETE /menu/{id} | Yes | High | Chef-only delete |
| orders | POST /orders | No | Medium | Customer creates |
| orders | GET /orders/{id} | Yes | **HIGH** | Horizontal BOLA target |
| orders | GET /orders | No (own) | Medium | Should filter by user |
| orders | GET /orders/delivery | No | High | Employee-only |
| referrals | POST /referrals | No | Medium | |
| referrals | GET /referrals/{code} | Yes? | Medium | |
| users | PUT /users/{id}/role | Yes | **CRITICAL** | Privilege escalation |
| admin | GET /admin/stats | No | High | Chef-only |
| admin | POST /admin/reset-chef-password | No | **CRITICAL** | Admin only |

---

## 4. Privacy & Data Leakage

- **Dữ liệu trong lab:** Test accounts, synthetic orders — không có dữ liệu cá nhân thật
- **Không lưu:** Credentials trong log files (masked)
- **Không expose:** Container chỉ bind 127.0.0.1, không 0.0.0.0

---

## 5. Tiêu chí thành công (access control)

| ID | Điều kiện | Kết quả mong đợi | BOLA? |
|----|-----------|-----------------|-------|
| C1 | Customer_A GET /orders/{order_of_B} | 403 hoặc 404 | Nếu 200 với data của B → BOLA |
| C2 | Customer PUT /menu/{id} | 403 | Nếu 200 → Vertical BOLA |
| C3 | Customer PUT /users/{id}/role | 403 | Nếu 200 → Privilege escalation |
| C4 | Customer GET /orders/delivery | 403 | Nếu 200 → Vertical BOLA |
| C5 | Unauth GET /auth/profile | 401 | Nếu 200 → Auth bypass |

---

## 6. Class Imbalance và Bias

- **Expected:** Hầu hết requests sẽ trả về 403/401 (negative cases)
- **Positive rate:** Chỉ những endpoint thực sự có BOLA mới trả về 200 (positive)
- **Chiến lược:** Báo cáo riêng TP, FP, TN, FN — không dùng Accuracy

---

## 7. Leakage Prevention

- **Train-test separation:** Không có train/test split (đây là security testing, không ML classification)
- **Data leakage:** Không dùng kết quả từ runs trước để điều chỉnh oracle trong cùng experiment set
- **Confirmation bias:** Oracle không được nhìn vào source code vulnerable patterns khi đánh giá results
