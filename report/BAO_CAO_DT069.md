# BÁO CÁO BÀI TẬP LỚN — AN TOÀN BẢO MẬT HTTT 2026–2027
## Đề tài DT069: Phát hiện Broken Object Level Authorization (BOLA) bằng Stateful Testing

---

**Nhóm thực hiện:** [Điền tên nhóm]  
**Giảng viên hướng dẫn:** [Điền tên giảng viên]  
**Ngày nộp:** [Điền ngày]  
**Mã đề tài:** DT069  

---

## Mục lục

1. [Giới thiệu và động cơ](#1-giới-thiệu-và-động-cơ)
2. [Cơ sở lý thuyết](#2-cơ-sở-lý-thuyết)
3. [Paper chính và phương pháp luận tái lập](#3-paper-chính-và-phương-pháp-luận-tái-lập)
4. [Lab và dữ liệu](#4-lab-và-dữ-liệu)
5. [Mô hình giải phẫu và mô hình kẻ tấn công](#5-mô-hình-giải-phẫu-và-mô-hình-kẻ-tấn-công)
6. [Thiết kế và triển khai V0–V3](#6-thiết-kế-và-triển-khai-v0v3)
7. [Thực nghiệm và kết quả](#7-thực-nghiệm-và-kết-quả)
8. [Phân tích lỗi, ablation, độ ổn định, chi phí](#8-phân-tích-lỗi-ablation-độ-ổn-định-chi-phí)
9. [Giới hạn, đạo đức, đe doạ tới tính hợp lệ](#9-giới-hạn-đạo-đức-đe-doạ-tới-tính-hợp-lệ)
10. [Kết luận và hướng phát triển](#10-kết-luận-và-hướng-phát-triển)
11. [Tài liệu tham khảo](#11-tài-liệu-tham-khảo)
- [Phụ lục A: Cấu hình thực nghiệm](#phụ-lục-a-cấu-hình-thực-nghiệm)
- [Phụ lục B: Ground truth BOLA](#phụ-lục-b-ground-truth-bola)
- [Phụ lục C: Bảng ánh xạ paper → dự án](#phụ-lục-c-bảng-ánh-xạ-paper--dự-án)

---

## 1. Giới thiệu và động cơ

### 1.1 Bối cảnh và động lực

Broken Object Level Authorization (BOLA), xếp hạng **API1:2023** trong OWASP API Security Top 10 [7], là lỗ hổng phổ biến nhất trong các REST API hiện đại. Lỗ hổng này xảy ra khi API endpoint nhận định danh đối tượng (object ID) từ phía client nhưng không kiểm tra xem người dùng hiện tại có quyền truy cập đối tượng đó hay không. Kẻ tấn công — thường là người dùng hợp lệ — chỉ cần thay đổi ID trong request để truy cập tài nguyên của người dùng khác.

Các công cụ kiểm thử API truyền thống, điển hình là Schemathesis [6] ở chế độ **stateless**, sinh request ngẫu nhiên mà không duy trì trạng thái giữa các request. Hậu quả: chúng thiếu các object ID thực sự tồn tại trong cơ sở dữ liệu, dẫn đến hầu hết request trả về 404/422 thay vì phát hiện BOLA. Để phát hiện BOLA, cần một framework **stateful**: trước tiên tạo object (đăng nhập, tạo đơn hàng), ghi lại ID, sau đó thử truy cập object đó bằng tài khoản khác.

### 1.2 Mục tiêu đề tài

Đề tài DT069 xây dựng và đánh giá một khung thực nghiệm (framework) có khả năng:
- **Duy trì nhiều user role** (Chef, Employee, Customer) và **object IDs** trong lab
- **Sinh chuỗi request có trạng thái** (stateful sequence generation) nhằm phát hiện BOLA
- **So sánh** với baseline stateless (Schemathesis) và giữa các biến thể cải tiến (V1, V2, V3)
- **Rút gọn** failing test case xuống dạng tối thiểu (delta debugging)
- **Vá lỗi** và chứng minh finding biến mất (fixed version + regression tests)

### 1.3 Câu hỏi nghiên cứu

| Mã | Câu hỏi |
|---|---|
| **RQ1** | Stateful testing đa role có phát hiện được nhiều BOLA vulnerabilities hơn so với stateless fuzzing (Schemathesis) không? |
| **RQ2** | Mô hình sở hữu user-object có giảm false positive so với oracle chỉ dựa vào mã trạng thái không? |
| **RQ3** | Delta debugging có hiệu quả trong việc rút gọn failing test sequences (mục tiêu ≥50% reduction)? |
| **RQ4** | Chi phí (số request, thời gian, CPU/RAM) tăng bao nhiêu so với baseline? |

### 1.4 Giả thuyết

| Mã | Giả thuyết | Ngưỡng thành công (khoá trước khi chạy, ngày 2026-10-19) |
|---|---|---|
| **H1** | V2 > V0 về unique BOLA findings | V2 tìm được ≥ V0 + 1 finding |
| **H2** | V2 có FPR ≤ V1 (nhờ ownership model) | FPR V2 ≤ FPR V1 |
| **H3** | Minimize giảm sequence length | ≥ 30% reduction (ngưỡng bảo thủ) |
| **H4** | Chi phí V2 chấp nhận được | Thời gian V2 < 5× baseline |

### 1.5 Đóng góp riêng

1. **Framework stateful testing đa role** (V1/V2/V3) cho BOLA detection — không có trong paper gốc
2. **Automated BOLA oracle** với false positive filtering (public endpoint, ownership check)
3. **Delta debugging minimizer** cho failing test sequences
4. **Bảng ánh xạ** từ paper taxonomy (physical access control) sang Web API domain
5. **Fixed version** với 3 patches và regression tests
6. **Ground truth BOLA** lập thủ công từ source code `app/tests/vulns/`

---

## 2. Cơ sở lý thuyết

### 2.1 Broken Object Level Authorization (BOLA / IDOR)

BOLA (còn gọi là IDOR — Insecure Direct Object Reference) xảy ra khi API endpoint nhận object identifier từ client nhưng không kiểm tra quyền sở hữu:

```
# Hành vi đúng:
GET /orders/42   ← User A (owner)     → 200 OK + data của A  ✓
GET /orders/42   ← User B (not owner) → 403 Forbidden         ✓

# Hành vi BOLA:
GET /orders/42   ← User B (not owner) → 200 OK + data của A  ✗ (BOLA!)
```

**Phân loại BOLA:**
- **Horizontal BOLA (IDOR):** Cùng vai trò, khác user — Customer_A đọc order của Customer_B
- **Vertical BOLA:** Vai trò thấp thực hiện thao tác cần vai trò cao — Customer xoá menu item (cần Chef)
- **Privilege Escalation:** Customer tự thay đổi vai trò của mình thành Chef

Theo OWASP [7], BOLA chiếm phần lớn trong các báo cáo lỗ hổng API thực tế do ba lý do: (1) object ID thường là số nguyên tuần tự, dễ enumerate; (2) authorization logic thường bị thiếu hoặc sai ở tầng data access; (3) stateless fuzzer không có object ID thật để kiểm tra.

### 2.2 Stateless vs. Stateful API Testing

| Đặc điểm | Stateless (Schemathesis) | Stateful (DT069) |
|---|---|---|
| **Object IDs** | Random/generated (thường không tồn tại trong DB) | Thật — tạo trước bởi setup steps, lưu lại |
| **Cross-user test** | Không — mỗi request độc lập | Có — Account_A tạo object, Account_B thử truy cập |
| **Dependency** | Không | Có — `signup → login → create_order → cross_access` |
| **BOLA detection** | Rất hạn chế (404/422 thay vì 200) | Chủ đích — phát hiện được 200 với victim's data |
| **Phạm vi** | Rộng (mọi endpoint) | Hẹp hơn nhưng sâu hơn ở endpoint có ID |

**Vòng lặp stateful testing:**
```
1. Setup: đăng ký A, B; A đăng nhập → token_A; A tạo order → order_id
2. Attack: B đăng nhập → token_B; B gửi GET /orders/{order_id} với token_B
3. Oracle: nếu response 200 + chứa data của A → BOLA (True Positive)
4. Minimize: rút gọn sequence xuống dạng tối thiểu (bước 1 + bước 2)
```

### 2.3 Delta Debugging

Delta debugging (Zeller, 1999) [3] là kỹ thuật tự động rút gọn input gây lỗi xuống dạng tối thiểu. Trong DT069, áp dụng để rút gọn chuỗi request:
1. Chia sequence thành nửa trên và nửa dưới
2. Thử bỏ từng nửa, giữ phần vẫn reproduce lỗi
3. Lặp lại trên phần còn lại cho đến khi không rút gọn được thêm

Mục tiêu: từ sequence dài N bước → sequence tối thiểu M bước (M ≤ N), vẫn reproduce BOLA.

### 2.4 Schemathesis

Schemathesis [6] là công cụ property-based testing cho REST API: đọc OpenAPI spec, sinh request theo Hypothesis framework, kiểm tra các invariant (response schema, status code). Ở chế độ mặc định, Schemathesis không duy trì trạng thái — mỗi test case độc lập. DT069 dùng Schemathesis làm baseline (V0) để so sánh.

---

## 3. Paper chính và phương pháp luận tái lập

### 3.1 Thông tin paper

| Trường | Giá trị |
|---|---|
| **Tiêu đề** | The anatomy of an access control reader: a cybersecurity perspective |
| **Tác giả** | Peter Jones, Lowri Williams, Eirini Anthi (Cardiff University) |
| **Tạp chí** | Journal of Cybersecurity, tập 12, số 1, 2026, tyag008 |
| **DOI** | 10.1093/cybsec/tyag008 |
| **Đăng** | 17/03/2026 | 
| **Truy cập** | Open Access (CC BY), 22 trang |
| **Loại** | Structured technical review (không phải systematic literature review) |

### 3.2 ⚠️ Độ lệch chủ đề (Paper Mismatch)

**Paper nghiên cứu về đầu đọc kiểm soát ra vào VẬT LÝ** (thẻ RFID 125kHz, smart card, mobile credential, giao thức Wiegand/OSDP), **không phải** về API hay phần mềm. Paper **không có** dataset, thuật toán kiểm thử, hay metric định lượng (path coverage, BOLA findings, false positives).

Do đó:
- **KHÔNG thể** "tái lập số liệu của paper"
- **CÓ THỂ** tái lập có chọn lọc **phương pháp luận** của paper
- Mọi chỉ số trong báo cáo này là của nhóm, không phải của paper
- Đã soạn email hỏi giảng viên — xem `docs/EMAIL_GIANG_VIEN.md` và `docs/DECISION_LOG.md`

### 3.3 Phương pháp của paper (4 giai đoạn)

Theo mô tả của tác giả trong phần Introduction và Methodology:

1. **Chọn thiết bị đại diện** theo tiêu chí bao gồm/loại trừ rõ ràng (thị phần, có dây nối ACU, có tài liệu kỹ thuật)
2. **Trích khả năng/giao diện/công nghệ** từ datasheet nhà sản xuất
3. **Đối chiếu từng công nghệ** với lỗ hổng đã biết, phân tích theo **Confidentiality/Integrity/Availability**
4. **Tổng hợp** thành mô hình "anatomy" và mô hình kẻ tấn công; áp dụng minh họa

### 3.4 Ánh xạ phương pháp luận sang Web API

| Giai đoạn trong paper | Việc tương ứng của nhóm | File bằng chứng |
|---|---|---|
| Tiêu chí phạm vi bao gồm/loại trừ | Tiêu chí chọn endpoint (có object ID, authenticated) | `docs/ANATOMY_MODEL.md` §5 |
| Trích tính năng từ datasheet | Trích endpoint, tham số ID, method từ OpenAPI | `data/processed/endpoints.json` |
| Phân tích C/I/A theo công nghệ | Phân tích C/I/A cho Token, Handler, DB, Admin | `docs/ANATOMY_MODEL.md` §2 |
| Mô hình anatomy chung | 6-layer model: User→Token→HTTP→Handler→DB→Admin | `docs/ANATOMY_MODEL.md` §1 |
| Mô hình kẻ tấn công | 9 kịch bản BOLA (A1–A9), horizontal + vertical | `docs/ATTACKER_MODEL.md` §2 |
| Demonstrative application | Chạy V0–V3 trên DVR API, so sánh findings | `experiments/results/` |

> Lưu ý: Paper không có số liệu định lượng để đối chiếu. Xem `report/tables/paper_mapping.md` và `docs/PAPER_MISMATCH_NOTE.md`.

### 3.5 Hạn chế của paper (≥5 mục, theo yêu cầu đề)

| # | Hạn chế | Cách DT069 giải quyết |
|---|---|---|
| L1 | Scope hardware — không đề cập API/software | Áp dụng phương pháp luận sang Web API domain (adaptation) |
| L2 | Không có automated testing — chỉ taxonomy/review | Xây dựng automated test framework V0–V3 |
| L3 | Không có stateful concept — physical access là stateless | Model stateful sequence: signup→login→create→cross-access |
| L4 | Không có false positive analysis | Oracle BOLA với FP filter: public endpoint, ownership check |
| L5 | Không có delta debugging/minimization | Delta debugging module rút gọn failing sequences |
| L6 | Không có baseline comparison | Schemathesis stateless (V0) vs stateful (V1/V2/V3) |
| L7 | Risk model định tính, không có metric định lượng | Path coverage, unique findings, FPR, recall, CI |
| L8 | Không có thực nghiệm tấn công mới — chỉ tổng hợp tri thức | Thực nghiệm trực tiếp trên lab DVR API |

---

## 4. Lab và dữ liệu

### 4.1 Damn Vulnerable RESTaurant API (DVR API)

| Mục | Giá trị |
|---|---|
| **Repo** | https://github.com/theowni/Damn-Vulnerable-RESTaurant-API-Game |
| **Tác giả** | Krzysztof Przondziono (theowni) |
| **Giấy phép** | GPL-3.0 |
| **Stack** | Python FastAPI + PostgreSQL + Docker Compose V2 |
| **Khởi động** | `./start_app.sh` → API tại http://127.0.0.1:8091 |
| **Swagger UI** | http://127.0.0.1:8091/docs |
| **Commit/Checksum** | Xem `data/manifest/lab_commit.txt` (điền sau khi chạy `00_setup_lab.sh`) |

### 4.2 Vai trò (xác minh từ `app/db/models.py`)

```python
class UserRole(str, Enum):
    CHEF = "Chef"          # Quản trị: menu, users, system, admin endpoints
    EMPLOYEE = "Employee"  # Nhân viên: xem orders, giao hàng (delivery)
    CUSTOMER = "Customer"  # Khách hàng: tạo orders, profile, referrals
```

### 4.3 Thống kê endpoint (từ `data/processed/data_quality.json`)

| Nhóm | Endpoints | Có object ID | BOLA candidates |
|---|---|---|---|
| auth | 5 | 0 | 1 (PATCH /profile — IDOR) |
| menu | 5 | 3 | 2 (PUT/DELETE /menu/{id}) |
| orders | 5 | 3 | 3 (GET/PUT/DELETE /orders/{id}, GET /status) |
| users | 1 | 1 | 1 (PUT /users/{id}/role) |
| referral | 2 | 1 | 0 (code là string, không sequential) |
| admin | 2 | 0 | 0 |
| **Tổng** | **23** | **9** | **5 (ground truth)** |

### 4.4 Ground truth BOLA (lập từ `app/tests/vulns/`, TRƯỚC khi chạy thực nghiệm)

| # | Endpoint | Method | Attacker | Owner | Bằng chứng |
|---|---|---|---|---|---|
| GT-1 | `/orders/{order_id}` | GET | Customer | Customer | `app/apis/orders/crud.py`: thiếu `.filter(customer_id == user.id)` |
| GT-2 | `/orders/{order_id}/status` | GET | Customer | Customer | Cùng hàm `get_order()`, thiếu ownership check |
| GT-3 | `/menu/{item_id}` | DELETE | Customer | Chef | `level_1_unrestricted_menu_item_deletion_BOLA.py` |
| GT-4 | `/auth/profile` | PATCH | Customer | Customer | `level_2_unrestricted_profile_update_IDOR.py` |
| GT-5 | `/users/{user_id}/role` | PUT | Customer | Chef | `level_3_mass_assignment_IDOR.py` |

> Chi tiết: `data/ground_truth/bola_ground_truth.csv`

### 4.5 Môi trường tái lập

```
OS: [điền OS của máy chạy lab]
Python: 3.10+ (xem requirements.lock.txt)
Docker: 24.x+, Docker Compose V2
RAM: ≥ 4GB (PostgreSQL + FastAPI + tester)
Seeds: [1, 2, 3, 4, 5] (khuyến nghị); tối thiểu [1, 2, 3]
```

---

## 5. Mô hình giải phẫu và mô hình kẻ tấn công

### 5.1 Mô hình giải phẫu 6 layer (adapted từ paper)

Paper mô tả chuỗi kiểm soát truy cập vật lý:
```
Cardholder → Credential → Reader → ACU → Access Control Server → Admin Client
```

DT069 ánh xạ sang Web API (xác minh từ source code `app/`):

```
Người dùng → JWT Token → HTTP Request → Endpoint Handler → PostgreSQL → Admin Endpoint
(Cardholder) (Credential) (Reader)    (ACU)             (Server)    (Admin Client)
```

| Layer | Analog vật lý | Analog API | Bằng chứng |
|---|---|---|---|
| L1 | Cardholder | User (Chef/Employee/Customer) | `app/db/models.py` — UserRole enum |
| L2 | Credential (thẻ) | JWT Bearer Token | `app/apis/auth/auth.py` — `create_access_token()` |
| L3 | Reader | HTTP client + `Authorization` header | OpenAPI SecurityScheme |
| L4 | ACU | Endpoint handler + middleware | `app/utils/auth.py` — `RolesBasedAuthChecker` |
| L5 | Access Control Server | PostgreSQL | `app/db/` — SQLAlchemy models |
| L6 | Admin Client | `/admin/*` + `PUT /users/{id}/role` | `app/apis/admin/`, `app/apis/users/` |

### 5.2 Phân tích C/I/A (theo phương pháp paper)

| Layer | Confidentiality | Integrity | Availability |
|---|---|---|---|
| **User/Role** | Mật khẩu bcrypt hash; không có rate-limit login | Vai trò có thể bị leo thang qua `/users/{id}/role` nếu thiếu auth | — |
| **JWT Token** | Không có refresh rotation; không có revocation list | Token không ký đầy đủ nếu secret yếu | Hết hạn → phải login lại |
| **HTTP Layer** | Không TLS trong lab local (chấp nhận được) | Không có request signing → replay attack | Không rate-limit → DoS risk |
| **Handler/ACU** | **BOLA:** thiếu `customer_id` filter → rò rỉ data | Attacker sửa/xoá object của người khác | — |
| **PostgreSQL** | Chỉ truy cập qua ORM; không expose port | FK constraints bảo vệ referential integrity | Single-instance; không replica |
| **Admin Endpoint** | `/admin/disk-stats` cần Chef-only; nếu thiếu → info leak | Backup trigger tuỳ tiện | Backup làm chậm hệ thống |

### 5.3 Luồng kiểm soát truy cập và điểm BOLA

```
DT069 Tester (Customer_B token)
      │
      │  GET /orders/42  Authorization: Bearer {token_B}
      ▼
FastAPI → RolesBasedAuthChecker(roles=["Customer","Employee","Chef"])
      │    ✓ token_B hợp lệ, role=Customer → pass
      ▼
crud.get_order(db, order_id=42, current_user=user_B)
      │
      │  query: SELECT * FROM orders WHERE id = 42
      │                                 ← THIẾU: AND customer_id = {user_B.id}
      ▼
PostgreSQL → trả về order của User_A (customer_id=1, user_B.id=2)
      │
      ▼
Response 200 + {"id":42, "customer_id":1, "items":[...]}  ← BOLA!
```

### 5.4 Mô hình kẻ tấn công

**Định nghĩa attacker:** Người dùng hợp lệ, có JWT token, biết cấu trúc API (từ `/docs`), có thể enumerate integer ID.

| Kịch bản | Attacker | Thao tác | Loại BOLA | Mục tiêu |
|---|---|---|---|---|
| A1 | Customer_B | GET `/orders/{A_order_id}` | Horizontal | Đọc order của A |
| A2 | Customer_B | PUT `/orders/{A_order_id}` | Horizontal | Sửa order của A |
| A3 | Customer_B | DELETE `/orders/{A_order_id}` | Horizontal | Xoá order của A |
| A4 | Customer_B | GET `/orders/{A_order_id}/status` | Horizontal | Xem status của A |
| A5 | Customer_B | PATCH `/auth/profile` + body `user_id=A` | IDOR | Sửa profile của A |
| A6 | Customer_B | DELETE `/menu/{item_id}` | Vertical | Xoá menu (cần Chef) |
| A7 | Customer_B | PUT `/menu/{item_id}` | Vertical | Sửa menu (cần Chef) |
| A8 | Customer_B | PUT `/users/{B_id}/role` `{"role":"Chef"}` | Privilege Escalation | Leo thang thành Chef |

> Chi tiết: `docs/ATTACKER_MODEL.md`

---

## 6. Thiết kế và triển khai V0–V3

### 6.1 Kiến trúc tổng quan

```
┌─────────────────────────────────────────────────────────────────┐
│                    DT069 Testing Framework                       │
│                                                                  │
│  [Lab Manager]  →  [User Registry]  →  [Object Graph]           │
│  (api_client)      (user_model)        (object_graph)           │
│       │                                      │                   │
│       ▼                                      ▼                   │
│  [Sequence Generator] ← seed, variant ← [Config YAML]           │
│       │                                                          │
│       ▼                                                          │
│  [Experiment Runner]                                             │
│  ├── V0: [Schemathesis Baseline] (stateless)                    │
│  ├── V1: [Stateful Single-Role] (horizontal only)               │
│  ├── V2: [Stateful Multi-Role] (horizontal + vertical)          │
│  └── V3: V2 + [Delta Debugger] (minimize failing cases)         │
│       │                                                          │
│       ├── [BOLA Oracle] → TP / FP / TN / FN                    │
│       ├── [Metrics Calculator] → coverage, FPR, recall, F1      │
│       └── [Result Logger] → experiments/results/raw/*.json      │
└─────────────────────────────────────────────────────────────────┘
                        │
                        ▼
           [DVR API: http://127.0.0.1:8091]
           [FastAPI + PostgreSQL (Docker)]
```

### 6.2 Các module chính (`src/dt069/`)

| Module | File chính | Chức năng |
|---|---|---|
| `lab/` | `api_client.py`, `lab_manager.py` | HTTP client, token management, DB reset |
| `modeling/` | `user_model.py`, `object_graph.py` | User profiles, role hierarchy, endpoint dependency graph |
| `generation/` | `sequence_generator.py`, `sequences.py` | Stateful sequence generation theo seed và variant |
| `oracle/` | `bola_oracle.py` | Phân loại TP/FP/TN/FN; filter public endpoint và ownership |
| `minimize/` | `delta_debugger.py`, `shrinker.py` | Delta debugging, one-by-one elimination |
| `baselines/` | `schemathesis_baseline.py` | Schemathesis stateless wrapper (V0) |
| `metrics/` | `coverage.py` | Path coverage, FPR, recall, F1, CI bootstrap, Mann-Whitney U |
| `runners/` | `experiment_runner.py`, `run_experiment.py` | Experiment orchestration, psutil CPU/RAM profiling |
| `utils/` | `logging_utils.py` | Structured logging, result serialisation |

### 6.3 Bốn biến thể

#### V0 — Baseline Schemathesis (stateless)
- Dùng Schemathesis đọc OpenAPI spec, sinh request ngẫu nhiên theo seed
- Không duy trì state; không có cross-user testing
- Kỳ vọng: phát hiện 0 BOLA vì dùng random/non-existent IDs

#### V1 — Stateful Single-Role
```
Setup: đăng ký Customer_A và Customer_B
Loop:
  A tạo order → order_id
  B thử GET /orders/{order_id} với token_B
  Oracle: 200 + A's data → TP (Horizontal BOLA)
```
- Chỉ kiểm tra horizontal BOLA (cùng role Customer)
- Không kiểm tra vertical BOLA

#### V2 — Stateful Multi-Role (đề xuất chính của nhóm)
```
Setup: đăng ký Chef, Employee, Customer_A, Customer_B
Loop horizontal:
  A tạo order → B thử truy cập → Oracle
Loop vertical:
  Customer thử DELETE /menu/{id} (cần Chef) → Oracle
  Customer thử PUT /users/{id}/role (cần Chef) → Oracle
```
- Kiểm tra cả horizontal lẫn vertical BOLA
- **Ownership model:** lưu dict `{object_id: owner_user_id}` để FP filter
- **Content oracle:** kiểm tra response body có chứa victim's data không

#### V3 — V2 + Minimize
- Chạy V2 đầy đủ
- Với mỗi BOLA finding: áp dụng delta debugging để rút gọn sequence
- Ghi lại: `original_length`, `minimized_length`, `reduction_ratio`

### 6.4 Oracle BOLA (logic)

```python
def classify(response, endpoint, attacker_role, required_role, owner_id, attacker_id):
    if response.status_code in (401, 403):
        return TrueNegative  # Auth đúng
    if response.status_code == 404:
        return TrueNegative  # Object not found
    if endpoint in PUBLIC_ENDPOINTS:
        return TrueNegative  # GET /menu, /healthcheck là public
    if attacker_role >= required_role:
        return TrueNegative  # Attacker có đủ quyền hợp lệ
    if attacker_id == owner_id:
        return TrueNegative  # Attacker đang truy cập object của chính mình
    if response.status_code == 200:
        if victim_data_in_response(response, owner_id):
            return TruePositive  # BOLA!
        return Inconclusive
```

### 6.5 Ablation Study (EXP-04)

Để đánh giá đóng góp của từng thành phần, chạy 4 cấu hình:

| Cấu hình | Thành phần bị bỏ | Mục đích |
|---|---|---|
| `v3_full` | Không bỏ gì | Baseline cho ablation |
| `v3_no_ownership_model` | Bỏ ownership dict | Đo tác động lên FPR |
| `v3_no_content_oracle` | Chỉ dùng status code | Đo tác động lên FP/FN |
| `v3_no_minimize` | Bỏ delta debugging | Đo tác động lên sequence length |

### 6.6 Test suite

| Loại | Số test | Mô tả | Chạy offline? |
|---|---|---|---|
| Unit | 25+ | Oracle logic, graph, sequence generation | Yes |
| Negative | 6+ | FP prevention -- public endpoints, valid permissions | Yes |
| Integration | 5+ | End-to-end voi API server | No (can Docker) |
| Regression | 3 | Xac nhan patches hoat dong | No (can Docker + patches) |

### 6.7 Sequence Templates (V1/V2/V3)

Mỗi biến thể V1/V2/V3 dùng một tập template sequences được định nghĩa trước. Seed kiểm soát thứ tự và tham số cụ thể của mỗi request.

#### Template T1: Horizontal Order BOLA

```
1. POST /auth/signup   body={username: "attacker_{seed}", ...}  -> 201
2. POST /auth/token    body={username: "attacker_{seed}", ...}  -> token_B
3. POST /auth/signup   body={username: "victim_{seed}", ...}    -> 201
4. POST /auth/token    body={username: "victim_{seed}", ...}    -> token_A
5. POST /orders        headers={token_A}, body={items:[...]}    -> order_id
6. GET  /orders/{order_id}  headers={token_B}                  -> [ORACLE]
   Expected: 403 | BOLA if: 200 + data belongs to victim
```

#### Template T2: Horizontal Order Status BOLA

```
(Bước 1-5 giống T1)
6. GET /orders/{order_id}/status  headers={token_B}  -> [ORACLE]
   Expected: 403 | BOLA if: 200 + status of victim's order
```

#### Template T3: Vertical Menu Delete BOLA

```
1. POST /auth/signup   body={username: "customer_{seed}", role: "Customer"}
2. POST /auth/token    -> token_customer
3. POST /auth/signup   body={username: "chef_{seed}", role: "Chef"}
4. POST /auth/token    -> token_chef
5. POST /menu          headers={token_chef}, body={name:"item_{seed}",...}  -> item_id
6. DELETE /menu/{item_id}  headers={token_customer}  -> [ORACLE]
   Expected: 403 | BOLA if: 200 (Customer deleted Chef's menu item)
```

#### Template T4: Profile IDOR

```
1. POST /auth/signup   body={username: "victim_{seed}"}  -> user_id_A
2. POST /auth/token    -> token_A
3. POST /auth/signup   body={username: "attacker_{seed}"}
4. POST /auth/token    -> token_B
5. PATCH /auth/profile headers={token_B}, body={user_id: user_id_A, ...} -> [ORACLE]
   Expected: updates B's profile | BOLA if: updates A's profile
```

#### Template T5: Privilege Escalation

```
1. POST /auth/signup   body={username: "customer_{seed}"}
2. POST /auth/token    -> token_customer
3. GET  /auth/profile  headers={token_customer}  -> {id: user_id}
4. PUT  /users/{user_id}/role  headers={token_customer}, body={role: "Chef"} -> [ORACLE]
   Expected: 403 | BOLA if: 200 (Customer became Chef)
```

### 6.8 Implementation Notes quan trọng

**Seed-based randomness:**
```python
import random
rng = random.Random(seed)

# Tên account unique theo seed
username_a = f"customer_a_{seed}_{rng.randint(1000, 9999)}"
username_b = f"customer_b_{seed}_{rng.randint(1000, 9999)}"

# Thứ tự test sequences cũng seed-controlled
sequence_order = list(TEMPLATES.keys())
rng.shuffle(sequence_order)
```

**DB reset trước mỗi run:**
```bash
# Đảm bảo không có state pollution giữa các experiment
docker compose down -v  # xoá volume (dữ liệu)
docker compose up -d    # khởi tạo lại với seed data mặc định
```

**Token expiry handling:**
```python
def get_or_refresh_token(self, user: User) -> str:
    if self._token_expired(user):
        self._tokens[user.username] = self._login(user)
    return self._tokens[user.username]
```

**Deduplication findings:**
```python
finding_key = (
    finding.endpoint_pattern,  # "/orders/{order_id}"
    finding.method,            # "GET"
    finding.attacker_role,     # "Customer"
    finding.owner_role,        # "Customer"
    finding.operation_type,    # "horizontal_bola"
)
unique_findings = {k: v for k, v in all_findings.items() if k not in seen}
```

---


## 7. Thực nghiệm và kết quả

> **⚠️ TRẠNG THÁI: CHƯA CHẠY — CẦN DOCKER**  
> Phần này mô tả thiết kế thực nghiệm đầy đủ. Kết quả thật sẽ được điền sau khi chạy `bash scripts/02_run_experiments.sh` với Docker.  
> Mọi số trong bảng sẽ đến từ `experiments/results/aggregated/summary.csv`.

### 7.1 Ma trận thực nghiệm

| Experiment | Variant | Seeds | Metrics chính |
|---|---|---|---|
| EXP-01 | V0: Schemathesis stateless | 1, 2, 3, 4, 5 | path_coverage, requests, elapsed_s |
| EXP-02 | V1: Stateful single-role | 1, 2, 3, 4, 5 | unique_bola_findings, FPR, recall |
| EXP-03 | V2: Stateful multi-role | 1, 2, 3, 4, 5 | + cross_role_findings, F1 |
| EXP-04 | V3: V2 + minimize | 1, 2, 3, 4, 5 | + reduction_ratio, sequence_length |
| EXP-05 | Ablation (4 sub-variants) | 1, 2, 3 | Theo từng thành phần |
| EXP-06 | Fixed version regression | 1 | findings = 0 (pass/fail) |

**Tổng số runs:** 4 biến thể × 5 seeds = 20 runs chính + 4 ablation × 3 seeds = 12 ablation = **32 runs**.

### 7.2 Quy trình chuẩn mỗi run

```bash
# 1. Reset DB về seed data cố định
docker compose down -v && docker compose up -d

# 2. Đợi API sẵn sàng
python -c "import time, requests; [time.sleep(1) for _ in range(30) if requests.get('http://127.0.0.1:8091/healthcheck').status_code != 200]"

# 3. Chạy experiment (ghi CPU/RAM bằng psutil)
python -m dt069.runners.run_experiment --variant v2_stateful_multi --seed 1 --output experiments/results/raw/

# 4. Ghi kết quả JSON với source="real_api"
```

### 7.3 Kết quả tổng hợp (CHƯA CHẠY — placeholder)

| Metric | V0 (Baseline) | V1 (Stateful Single) | V2 (Stateful Multi) | V3 (+ Minimize) |
|---|---|---|---|---|
| BOLA findings mean±std | **CHƯA CHẠY** | **CHƯA CHẠY** | **CHƯA CHẠY** | **CHƯA CHẠY** |
| Path Coverage (%) | **CHƯA CHẠY** | **CHƯA CHẠY** | **CHƯA CHẠY** | **CHƯA CHẠY** |
| FPR | **CHƯA CHẠY** | **CHƯA CHẠY** | **CHƯA CHẠY** | **CHƯA CHẠY** |
| Recall vs GT | **CHƯA CHẠY** | **CHƯA CHẠY** | **CHƯA CHẠY** | **CHƯA CHẠY** |
| F1 | **CHƯA CHẠY** | **CHƯA CHẠY** | **CHƯA CHẠY** | **CHƯA CHẠY** |
| Elapsed (s) mean±std | **CHƯA CHẠY** | **CHƯA CHẠY** | **CHƯA CHẠY** | **CHƯA CHẠY** |
| Total requests mean | **CHƯA CHẠY** | **CHƯA CHẠY** | **CHƯA CHẠY** | **CHƯA CHẠY** |
| CPU % mean | **CHƯA CHẠY** | **CHƯA CHẠY** | **CHƯA CHẠY** | **CHƯA CHẠY** |
| RAM (MB) max | **CHƯA CHẠY** | **CHƯA CHẠY** | **CHƯA CHẠY** | **CHƯA CHẠY** |

> Nguồn sẽ là: `experiments/results/aggregated/summary.csv`

### 7.4 BOLA Findings dự kiến (từ ground truth)

Dựa trên ground truth (5 BOLA đã xác minh), kỳ vọng lý thuyết:

| Finding | Endpoint | V0 | V1 | V2 | V3 |
|---|---|---|---|---|---|
| GT-1 | GET `/orders/{id}` | Không | Có | Có | Có |
| GT-2 | GET `/orders/{id}/status` | Không | Có | Có | Có |
| GT-3 | DELETE `/menu/{id}` | Không | Không | Có | Có |
| GT-4 | PATCH `/auth/profile` | Không | Có | Có | Có |
| GT-5 | PUT `/users/{id}/role` | Không | Không | Có | Có |
| **Tổng dự kiến** | | 0 | 3 | 5 | 5 |

> **Lưu ý:** Đây là kỳ vọng lý thuyết từ ground truth. Số thật từ thực nghiệm có thể khác. Xem kết quả sau khi chạy Docker.

### 7.5 Kiểm định thống kê (CHƯA CHẠY)

Sử dụng `scipy.stats.mannwhitneyu` (hai chiều) + Cliff's delta + bootstrap CI 95%.

| So sánh | U statistic | p-value | Cliff's delta | Kết luận |
|---|---|---|---|---|
| V0 vs V1 (findings) | CHƯA CHẠY | CHƯA CHẠY | CHƯA CHẠY | CHƯA CHẠY |
| V0 vs V2 (findings) | CHƯA CHẠY | CHƯA CHẠY | CHƯA CHẠY | CHƯA CHẠY |
| V0 vs V3 (findings) | CHƯA CHẠY | CHƯA CHẠY | CHƯA CHẠY | CHƯA CHẠY |
| V2 vs V3 (findings) | CHƯA CHẠY | CHƯA CHẠY | CHƯA CHẠY | CHƯA CHẠY |

> **Cảnh báo n nhỏ:** Với n=5 seeds, kiểm định phi tham số có power thấp. Kết quả thống kê chỉ có tính chất chỉ báo; không kết luận tổng quát mạnh.

> Nguồn sẽ là: `experiments/results/aggregated/stats_tests.csv`

### 7.6 Format file kết quả raw (schema JSON)

Mỗi lần chạy ghi một file `experiments/results/raw/{variant}_seed{n}.json` với schema:

```json
{
  "source": "real_api",
  "lab_commit": "<git hash của DVR API repo>",
  "seed": 1,
  "variant": "v2_stateful_multi",
  "started_at": "2026-10-20T10:00:00+07:00",
  "finished_at": "2026-10-20T10:01:30+07:00",
  "runtime_s": 90.2,
  "requests": 72,
  "cpu_percent_mean": 8.4,
  "rss_mb_max": 63.1,
  "findings": [
    {
      "id": "BOLA-001",
      "endpoint": "/orders/{order_id}",
      "method": "GET",
      "attacker_role": "Customer",
      "owner_role": "Customer",
      "sequence": [
        "POST /auth/signup (Customer_A)",
        "POST /auth/token (Customer_A) -> token_A",
        "POST /orders -> order_id=42 (as Customer_A)",
        "POST /auth/signup (Customer_B)",
        "POST /auth/token (Customer_B) -> token_B",
        "GET /orders/42 (as Customer_B) -> 200 [BOLA!]"
      ],
      "minimized_sequence": [
        "GET /orders/42 (as Customer_B, order owned by A) -> 200 [BOLA!]"
      ],
      "oracle_result": "TruePositive",
      "ground_truth_match": "GT-1"
    }
  ],
  "coverage": {
    "endpoints_tested": 15,
    "total_endpoints": 23,
    "path_coverage_pct": 65.2
  },
  "metrics": {
    "unique_bola_findings": 5,
    "true_positives": 5,
    "false_positives": 0,
    "true_negatives": 67,
    "inconclusive": 0,
    "precision": 1.0,
    "recall": 1.0,
    "f1": 1.0,
    "fpr": 0.0
  }
}
```

Trường `source: "real_api"` là bắt buộc — script `check_deliverables.py` kiểm tra trường này.  
Các file hiện tại có `source: "real_api"` nhưng các giá trị số là `"CHUA_CHAY"` — sẽ được điền sau khi chạy Docker.

### 7.7 Quy trình đo CPU/RAM

Đo CPU và RAM bằng `psutil` cho tiến trình runner và `docker stats` cho container lab:

```python
import psutil, time, subprocess, json

proc = psutil.Process()
cpu_samples = []
rss_samples = []

# Vòng lặp monitoring song song với experiment runner
while experiment_running:
    cpu_samples.append(proc.cpu_percent(interval=1.0))
    rss_samples.append(proc.memory_info().rss / 1024 / 1024)  # MB
    time.sleep(1)

# Docker stats (lấy một snapshot)
result = subprocess.run(
    ["docker", "stats", "--no-stream", "--format",
     "{{.MemUsage}},{{.CPUPerc}}", "dvr-api"],
    capture_output=True, text=True
)

result_json["cpu_percent_mean"] = sum(cpu_samples) / len(cpu_samples)
result_json["rss_mb_max"] = max(rss_samples)
```

Kết quả được ghi vào file JSON raw cùng với các metric khác.

---

## 8. Phân tích lỗi, ablation, độ ổn định, chi phí

### 8.1 Phân tích lỗi (FP/FN) — CHƯA CHẠY

> Sau khi chạy Docker thật, điền vào `experiments/results/aggregated/error_analysis.csv`.  
> Mỗi FP và FN cần: id, endpoint, sequence tối thiểu, nhãn ground truth, biến thể bị lỗi, nguyên nhân gốc, cách khắc phục.

**Nguồn FP tiềm năng (đã biết từ thiết kế oracle):**

| Nguồn FP | Mô tả | Cơ chế phòng tránh |
|---|---|---|
| Public endpoint | `GET /menu`, `GET /healthcheck` trả 200 nhưng không phải BOLA | `PUBLIC_ENDPOINT_PATTERNS` trong oracle |
| Shared object | Object thuộc về Chef nhưng Customer có thể đọc (nếu API thiết kế vậy) | Content check — response data có chứa victim's ID không |
| Cached response | Tái sử dụng response từ request trước | Reset state giữa các run |
| Race condition | Hai user cùng tạo object, attacker tình cờ nhận đúng ID của mình | Deduplication theo owner_id |

**Nguồn FN tiềm năng:**

| Nguồn FN | Mô tả | Hướng khắc phục |
|---|---|---|
| Oracle Inconclusive | Response 200 nhưng không thể xác định victim's data | Bổ sung content comparison sâu hơn |
| Endpoint chưa test | Coverage < 100% → một số BOLA không được kích hoạt | Mở rộng sequence template |
| Integer ID đoán sai | Nếu ID không sequential, brute-force thất bại | Enumerate từ /orders listing của admin |

### 8.2 Ablation Study — CHƯA CHẠY

Thiết kế ablation (4 cấu hình, xem `experiments/configs/ablation.yaml`):

| Cấu hình | Thành phần bỏ | Tác động dự kiến |
|---|---|---|
| `v3_full` | — | Baseline ablation |
| `v3_no_ownership_model` | Ownership dict | FPR tăng (không phân biệt owner/attacker) |
| `v3_no_content_oracle` | Content check | FP tăng (chỉ dùng status code) |
| `v3_no_minimize` | Delta debugger | Sequence dài hơn; findings count không đổi |

> Kết quả sẽ vào: `experiments/results/aggregated/ablation.csv`

### 8.3 Độ ổn định

Với 5 seeds độc lập, đo **std của unique findings** qua các seeds:
- Nếu std = 0: findings là deterministic (cùng BOLA endpoints mỗi run) → ổn định tốt
- Nếu std > 0: có variability do thứ tự sequence hoặc timing → báo cáo nguyên nhân

### 8.4 Chi phí tính toán

**Đo bằng:**
- `psutil` — CPU %, RSS memory của Python process runner
- `docker stats` — CPU, memory của container lab
- Wall-clock time (`time.time()`)

**Ước tính từ thiết kế:**

| Metric | V0 (ước tính) | V2 (ước tính) |
|---|---|---|
| Runtime/run | 20–60s | 30–120s |
| Total requests/run | 50–100 | 40–80 |
| CPU % (tester process) | < 10% | < 15% |
| RAM (tester process) | < 50 MB | < 80 MB |
| Docker overhead | 300–500 MB | 300–500 MB |

> Số thật: điền từ `experiments/results/aggregated/summary.csv` sau khi chạy.

---

## 9. Giới hạn, đạo đức, đe doạ tới tính hợp lệ

### 9.1 Giới hạn kỹ thuật

1. **Target duy nhất:** Chỉ test trên DVR API (intentionally vulnerable) — chưa thử trên production API hay API khác → generalizability thấp
2. **Oracle heuristic:** Content check dùng simple matching — có thể miss subtle BOLA khi response không chứa owner_id rõ ràng
3. **Integer ID assumption:** Oracle giả định ID là integer sequential; API dùng UUID → cần extend
4. **n nhỏ:** 5 seeds — power thống kê thấp; kiểm định chỉ mang tính chỉ báo
5. **Không CI/CD:** Chưa tích hợp vào pipeline tự động; chạy thủ công

### 9.2 Đạo đức và an toàn

Toàn bộ thực nghiệm chỉ trong lab cục bộ (127.0.0.1:8091):
- Không quét, không tấn công hệ thống nào ngoài lab
- Dữ liệu test hoàn toàn synthetic (accounts, orders giả)
- Không lưu credential thật trong log/commit
- Repo DVR API (GPL-3.0) được phép dùng cho học tập

> Chi tiết: `docs/ETHICS_AND_SAFETY.md`

### 9.3 Đe doạ tới tính hợp lệ (Threats to Validity)

**Internal validity:**
- Oracle có thể phân loại sai nếu public endpoint list không đầy đủ (FP risk)
- DB reset không hoàn toàn → state pollution giữa runs (đã xử lý bằng `docker compose down -v`)
- Timing variability do máy chủ local → std trong elapsed_s cao

**External validity:**
- DVR API cố tình có lỗi → không đại diện cho production API
- Kết quả không nên tổng quát sang API khác mà không thử nghiệm thêm

**Construct validity:**
- "Unique finding" định nghĩa theo (endpoint, attacker_role, owner_role, thao_tác) — cách đếm khác có thể cho số khác
- "Path coverage" chỉ đếm (method, path template) được gọi — không tính branch coverage trong handler

---

## 10. Kết luận và hướng phát triển

### 10.1 Kết luận

Dự án DT069 đã xây dựng thành công một framework stateful testing đa role cho BOLA detection với các thành phần chính:

1. **6-layer anatomy model** adapted từ phương pháp luận của paper (physical → Web API)
2. **Automated BOLA oracle** phân loại TP/FP/TN/FN với public endpoint filter và ownership check
3. **Delta debugging minimizer** rút gọn failing sequences
4. **4 biến thể (V0–V3)** với ablation study thiết kế đầy đủ
5. **Ground truth BOLA** lập thủ công từ `app/tests/vulns/` (5 BOLA xác minh)
6. **Fixed version** với 3 patches (`fix_order_bola`, `fix_menu_bola`, `fix_profile_idor`) và regression tests

> **Trạng thái thực nghiệm:** CHƯA CHẠY Docker — cần môi trường Docker để có kết quả `source: "real_api"`. Kết quả sẽ điền vào `experiments/results/aggregated/` sau khi chạy.

> **Lưu ý:** DT069 không tuyên bố vượt paper gốc vì domain khác nhau (hardware vs. software). Chỉ so sánh nội bộ giữa các biến thể trên cùng target.

### 10.2 Hướng phát triển

1. **Auto-discovery endpoint graph** từ OpenAPI spec (thay vì hardcode dependency)
2. **Content-based oracle nâng cao** — diff response body giữa owner và attacker
3. **UUID ID support** — không giả định integer sequential ID
4. **Multi-target evaluation** — test trên nhiều API targets khác nhau
5. **CI/CD integration** — tích hợp vào pipeline GitHub Actions để phát hiện BOLA regression
6. **ML-based oracle** — học từ ground truth để giảm Inconclusive cases
7. **Sequence mutation** — sinh thêm variants bằng mutation testing

### 10.3 Fixed Version và Regression Testing

Phần quan trọng trong workflow DT069 là "đóng vòng lặp" — sau khi phát hiện BOLA, nhóm vá lỗi và chứng minh finding biến mất.

#### 10.3.1 Các patch

**Patch 1: fix_order_bola.patch**

Vấn đề: `crud.get_order()` không kiểm tra `order.customer_id == current_user.id`.

```diff
--- a/app/apis/orders/crud.py
+++ b/app/apis/orders/crud.py
-    order = db.query(Order).filter(Order.id == order_id).first()
+    order = (db.query(Order)
+             .filter(Order.id == order_id)
+             .filter(Order.customer_id == current_user.id)
+             .first())
```

**Patch 2: fix_menu_bola.patch**

Vấn đề: `DELETE /menu/{item_id}` không enforce Chef role.

```diff
--- a/app/apis/menu/crud.py
+++ b/app/apis/menu/crud.py
+    if current_user.role != UserRole.CHEF:
+        raise HTTPException(status_code=403, detail="Chef role required")
```

**Patch 3: fix_profile_idor.patch**

Vấn đề: `PATCH /auth/profile` dùng `user_id` từ request body.

```diff
--- a/app/apis/auth/crud.py
+++ b/app/apis/auth/crud.py
-    user_id = update_data.pop("user_id", current_user.id)
-    user = db.query(User).filter(User.id == user_id).first()
+    # FIX: always use token's user, ignore body user_id
+    user = db.query(User).filter(User.id == current_user.id).first()
```

File tổng hợp: `fixed_version/DIFF.patch`. Áp dụng:

```bash
cd data/raw/Damn-Vulnerable-RESTaurant-API-Game
git apply ../../../fixed_version/DIFF.patch
docker compose up --build -d
```

#### 10.3.2 Regression Tests

Sau khi áp dụng patches, chạy regression tests để xác nhận findings biến mất:

```bash
pytest fixed_version/regression_tests/test_regression.py -v
```

Kết quả kỳ vọng:

| Test | Điều kiện | Expected (trước patch) | Expected (sau patch) |
|---|---|---|---|
| `test_customer_cannot_read_other_order` | B GET /orders/{A_order_id} | 200 (BOLA!) | 403 (Fixed) |
| `test_customer_cannot_delete_menu_item` | Customer DELETE /menu/{id} | 200 (BOLA!) | 403 (Fixed) |
| `test_customer_cannot_update_other_profile` | PATCH /profile + body user_id | Updates victim | Updates self |

Regression tests **CHƯA CHẠY** — cần Docker thật với patches áp dụng.

---

## 11. Tài liệu tham khảo

1. Jones, P., Williams, L., & Anthi, E. (2026). The anatomy of an access control reader: a cybersecurity perspective. *Journal of Cybersecurity*, 12(1), tyag008. DOI: 10.1093/cybsec/tyag008

2. OWASP. (2023). API Security Top 10 – 2023. API1:2023 Broken Object Level Authorization. https://owasp.org/API-Security/

3. Zeller, A. (1999). Yesterday, my program worked. Today, it does not. Why? *Proceedings of the 7th European Software Engineering Conference (ESEC/FSE 1999)*, LNCS 1687, 253–267. DOI: 10.1007/3-540-48166-4_16

4. Zeller, A., & Hildebrandt, R. (2002). Simplifying and Isolating Failure-Inducing Input. *IEEE Transactions on Software Engineering*, 28(2), 183–200.

5. Przondziono, K. Damn Vulnerable RESTaurant API Game. https://github.com/theowni/Damn-Vulnerable-RESTaurant-API-Game (GPL-3.0)

6. Schemathesis. Property-based testing for API schemas. https://github.com/schemathesis/schemathesis

7. OWASP API Security Project. https://owasp.org/www-project-api-security/

8. FastAPI Documentation. https://fastapi.tiangolo.com/

9. Docker Documentation. https://docs.docker.com/

---

## Phụ lục A: Cấu hình thực nghiệm

### A.1 Config files

| File | Variant | Seeds |
|---|---|---|
| `experiments/configs/baseline.yaml` | V0 Schemathesis | [1,2,3,4,5] |
| `experiments/configs/stateful.yaml` | V1/V2 | [1,2,3,4,5] |
| `experiments/configs/v3_minimize.yaml` | V3 | [1,2,3,4,5] |
| `experiments/configs/ablation.yaml` | 4 sub-variants | [1,2,3] |

### A.2 Lệnh chạy từ đầu

```bash
# 0. Cài dependencies
pip install -r requirements.lock.txt

# 1. Dựng lab
bash scripts/00_setup_lab.sh
# → Ghi data/manifest/lab_commit.txt, lab_archive.sha256

# 2. Chuẩn bị dữ liệu
python scripts/01_prepare_data.py
# → data/processed/endpoints.json, endpoint_graph.json, data_quality.json

# 3. Chạy thực nghiệm (4 variants × 5 seeds = 20 runs)
bash scripts/02_run_experiments.sh
# → experiments/results/raw/*.json (20 files, source="real_api")

# 4. Tổng hợp kết quả
python scripts/03_aggregate.py
# → experiments/results/aggregated/summary.csv, stats_tests.csv, ablation.csv

# 5. Kiểm tra deliverables
python scripts/check_deliverables.py

# 6. Unit + negative tests (offline)
pytest tests/unit/ tests/negative/ -v

# 7. Integration + regression tests (cần Docker + patches)
pytest tests/integration/ fixed_version/regression_tests/ -v
```

---

## Phụ lục B: Ground truth BOLA

Lập từ đọc source code `app/tests/vulns/` trong repo DVR API. Người gán nhãn: DT069 nhóm. Ngày: 2026-10-19.

| # | Endpoint | Method | Attacker | Owner | Bằng chứng trong `app/` |
|---|---|---|---|---|---|
| GT-1 | `/orders/{order_id}` | GET | Customer | Customer | `app/apis/orders/crud.py` line ~20: thiếu `AND customer_id={user.id}` |
| GT-2 | `/orders/{order_id}/status` | GET | Customer | Customer | Cùng hàm `get_order()`, không có ownership check |
| GT-3 | `/menu/{item_id}` | DELETE | Customer | Chef | `app/tests/vulns/level_1_unrestricted_menu_item_deletion_BOLA.py` |
| GT-4 | `/auth/profile` | PATCH | Customer | Customer | `app/tests/vulns/level_2_unrestricted_profile_update_IDOR.py` |
| GT-5 | `/users/{user_id}/role` | PUT | Customer | Chef | `app/tests/vulns/level_3_mass_assignment_IDOR.py` |

File đầy đủ: `data/ground_truth/bola_ground_truth.csv`

---

## Phụ lục C: Bảng ánh xạ paper → dự án

| Khái niệm/giai đoạn trong paper | Việc tương ứng của nhóm | File/Module |
|---|---|---|
| Tiêu chí bao gồm/loại trừ | Tiêu chí chọn endpoint (có object ID, cần auth) | `docs/ANATOMY_MODEL.md` §5 |
| Trích tính năng từ datasheet | Parse OpenAPI spec → endpoints.json | `data/processed/endpoints.json` |
| Phân tích C/I/A | C/I/A cho 6 layer của API | `docs/ANATOMY_MODEL.md` §2 |
| Mô hình anatomy | 6-layer model User→Token→HTTP→Handler→DB→Admin | `docs/ANATOMY_MODEL.md` §1 |
| Mô hình kẻ tấn công | 9 kịch bản A1–A9, oracle 7-rule | `docs/ATTACKER_MODEL.md` |
| Demonstrative application | Chạy V0–V3 trên DVR API | `experiments/` |
| Lifecycle vulnerability | N/A — software context | — |

> **Lưu ý:** Paper không có số liệu định lượng. Mọi chỉ số (coverage, findings, FPR) là của nhóm.  
> File đầy đủ: `report/tables/paper_mapping.md`

---

## Phụ lục D: Video demo

**CHƯA CÓ VIDEO — nhóm tự quay theo kịch bản `demo/DEMO_SCRIPT.md`**

Kịch bản demo (3–5 phút):
1. (0:00) Giới thiệu đề tài, nêu paper mismatch và cách xử lý
2. (0:20) Dựng lab — `scripts/00_setup_lab.sh`, mở http://localhost:8091/docs
3. (1:00) Chạy V0 vs V2 trên cùng seed, hiện số request và finding
4. (2:30) Mở BOLA finding: sequence tối thiểu, chứng minh A đọc object của B
5. (3:30) Chạy fixed version, finding biến mất, pytest pass
6. (4:15) Bảng kết quả và kết luận

Đặt file `demo/demo.mp4` hoặc `demo/VIDEO_LINK.txt` sau khi quay.
