# PHIẾU TÁI LẬP PAPER — DT069

## Thông tin paper

| Trường | Giá trị |
|--------|---------|
| **Tiêu đề** | The anatomy of an access control reader: a cybersecurity perspective |
| **Tác giả** | Peter Jones, Lowri Williams, Eirini Anthi |
| **Đơn vị** | Cardiff University, UK |
| **Tạp chí** | Journal of Cybersecurity, Oxford University Press |
| **DOI** | 10.1093/cybsec/tyag008 |
| **Identifier** | tyag008 |
| **Năm** | 2026 (Q1 journal) |
| **Ngày đọc** | 2026-10-12 |
| **Truy cập** | DOI redirect trả về 403; nội dung tóm tắt qua Google Scholar / web search [CẦN XÁC MINH toàn văn] |

---

## 1. Bài toán và động lực

Paper giải quyết khoảng trống trong nghiên cứu về **physical access control systems (PACS)**: các thiết bị đọc thẻ (card readers) được triển khai tại điểm vào của tổ chức thường được sử dụng 7–10 năm, nhưng chưa có mô hình tổng thể nào phân tích toàn bộ các lớp công nghệ và attack surface của chúng.

**Bài toán cốt lõi:** Làm thế nào để đánh giá rủi ro của access control readers một cách có hệ thống, từ giao diện vật lý đến giao thức truyền thông?

**Mối liên hệ với DT069:** Framework taxonomy của paper (layers: credential → reader → ACU → server; attack vectors tại mỗi layer) được áp dụng sang domain Web API BOLA detection, trong đó:
- Credential ↔ JWT/Bearer token của user
- Reader ↔ API endpoint (resource-based URL)
- ACU (Access Control Unit) ↔ Authorization middleware của FastAPI
- Server ↔ Database (PostgreSQL)

---

## 2. Giả định của paper

1. Readers được coi là "trusted" nhưng thường không được kiểm tra đầy đủ về mặt an ninh mạng
2. Vòng đời sản phẩm dài (7–10 năm) làm lộ các lỗ hổng tồn đọng
3. Kẻ tấn công có thể có quyền truy cập vật lý vào reader
4. Giao thức Wiegand không có mã hóa → dễ bị replay attack
5. Mô hình phân tích "anatomy" đủ để tạo risk-assessment framework

---

## 3. Pipeline phương pháp

```
Bước 1: Inventory (liệt kê các thành phần reader)
    ↓
Bước 2: Taxonomy (phân loại theo layers: credential, reader, ACU, server)
    ↓
Bước 3: Attack vector mapping (ánh xạ attack vectors vào từng layer)
    ↓
Bước 4: Risk assessment (đánh giá xác suất + impact)
    ↓
Bước 5: Mitigation recommendations
```

**Áp dụng vào DT069:**
```
Bước 1: Inventory API endpoints + roles (Chef/Employee/Customer)
    ↓
Bước 2: Model users/objects (object ownership graph)
    ↓
Bước 3: Generate stateful test sequences (BOLA attack vectors)
    ↓
Bước 4: Oracle + False Positive filtering
    ↓
Bước 5: Minimize + Report findings
```

---

## 4. Dữ liệu và metric mục tiêu

| Metric | Paper | DT069 Target |
|--------|-------|-------------|
| Số layer phân tích | 4 (credential/reader/ACU/server) | 4 (adapted) |
| Số attack vector | N/A (hardware-specific) | ≥5 BOLA endpoint combinations |
| Coverage | N/A | Path coverage ≥ 70% |
| False Positive Rate | N/A | FPR ≤ 20% |
| Unique BOLA findings | N/A | Xác định từ thực nghiệm |

---

## 5. Kết quả mục tiêu tái lập

1. Mô hình anatomy 4-layer áp dụng vào API endpoints
2. Attack vector taxonomy (vertical BOLA: role escalation; horizontal BOLA: same-role cross-user)
3. Automated test framework với stateful sequence generation
4. Baseline comparison: stateless (Schemathesis) vs stateful (DT069 tester)
5. Minimized failing test cases (delta debugging)

---

## 6. Hạn chế và điểm cần tái lập — ≥5 hạn chế

| # | Hạn chế của paper | Cách DT069 giải quyết | Trạng thái |
|---|-------------------|----------------------|------------|
| L1 | Paper tập trung hardware; không có stateful test sequence cho software API | Xây dựng stateful sequence generator đa role | **Mới hoàn toàn** |
| L2 | Không có automated oracle để phân biệt BOLA thật vs false positive (object public/shared) | Bola oracle với FP filter: object visibility, caching, shared resources | **Mới hoàn toàn** |
| L3 | Không có multi-role cross-user testing framework | Model ≥2 accounts/role (Customer_A, Customer_B), cross-access testing | **Mở rộng** |
| L4 | Thiếu metric định lượng: path coverage, unique findings per time unit | Đo path coverage (%), unique BOLA findings (khử trùng), FPR, runtime | **Mở rộng** |
| L5 | Không có delta debugging/minimization của failing test sequences | Delta debugging: rút gọn sequence xuống minimum reproducing steps | **Mới hoàn toàn** |
| L6 | Không có baseline comparison (stateless vs stateful detection) | Schemathesis stateless baseline + DT069 stateful variant, so sánh trực tiếp | **Mới hoàn toàn** |
| L7 | Risk model chỉ định tính, không có CI/kiểm định thống kê | ≥3 runs, seed cố định, mean±std, confidence interval | **Mở rộng** |

---

## 7. Các giả thuyết nghiên cứu

**H1 (Chính):** Stateful testing đa role phát hiện nhiều BOLA findings hơn so với Schemathesis stateless baseline trên cùng target API.

**H2 (Phụ):** Delta debugging giúp giảm độ phức tạp sequence xuống ≤50% số bước gốc mà vẫn tái hiện được lỗi.

**H3 (Phụ):** False positive rate của oracle có thể giữ dưới 20% với filter object-visibility đơn giản.

---

## 8. Tiêu chí thành công (định nghĩa TRƯỚC khi chạy)

- [ ] Phát hiện ít nhất 2 BOLA vulnerabilities (khác endpoint/role combination)
- [ ] Stateful tester có path coverage cao hơn baseline ≥10%
- [ ] FPR ≤ 20%
- [ ] Mỗi failing case được minimize xuống ≤ N+2 bước (N = số bước tối thiểu lý thuyết)
- [ ] Kết quả consistent qua ≥3 runs (std của unique findings < 1)

---

## 9. Câu hỏi mở / CẦN XÁC MINH

- [CẦN XÁC MINH] Toàn văn paper tyag008 (DOI bị 403); nội dung dựa trên abstract và web summary
- [CẦN XÁC MINH] Metric chính xác của paper về số attack vectors được test
- Cần kiểm tra xem API có object cache không (ảnh hưởng FP rate)
