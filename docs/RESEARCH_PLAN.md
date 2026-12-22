# KẾ HOẠCH NGHIÊN CỨU — DT069

## Câu hỏi nghiên cứu

**RQ1 (Chính):** Liệu một framework stateful testing đa role có phát hiện được nhiều BOLA vulnerabilities hơn so với stateless fuzzing (Schemathesis) trên Damn Vulnerable RESTaurant API không?

**RQ2:** Tỷ lệ false positive của oracle BOLA có thể giữ dưới 20% trong điều kiện thực nghiệm lab không?

**RQ3:** Delta debugging có hiệu quả trong việc rút gọn failing test sequences xuống dạng minimal không?

---

## Giả thuyết

| # | Giả thuyết | Đo lường | Ngưỡng thành công |
|---|-----------|----------|------------------|
| H1 | Stateful > stateless về unique BOLA findings | So sánh count | Stateful ≥ stateless + 1 finding |
| H2 | Delta debugging giảm sequence length | % reduction | ≥ 30% reduction |
| H3 | FPR ≤ 20% | FP/(FP+TP) | ≤ 0.20 |

---

## Đối tượng đánh giá

**Target:** Damn Vulnerable RESTaurant API
- **Repo:** https://github.com/theowni/Damn-Vulnerable-RESTaurant-API-Game
- **Commit:** Ghi vào MANIFEST.md sau khi clone
- **Stack:** Python FastAPI + PostgreSQL + Docker
- **Roles xác minh từ source code:**
  - `Chef` — quản trị menu, reset password, xem orders
  - `Employee` — xem orders, giao hàng
  - `Customer` — tạo orders, profile, referrals
- **Port:** 8091 (bind 127.0.0.1)

---

## Ma trận thí nghiệm

| Experiment | Variant | Seeds | Metric |
|-----------|---------|-------|--------|
| EXP-01 | Baseline (Schemathesis stateless) | 42, 123, 7 | path_coverage, time, requests |
| EXP-02 | Stateful single-role | 42, 123, 7 | + unique_bola_findings, fpr |
| EXP-03 | Stateful multi-role | 42, 123, 7 | + cross_role_findings |
| EXP-04 | Ablation: no minimization | 42 | sequence_length_dist |
| EXP-05 | Fixed version regression | 42 | findings=0 (regression) |

---

## Threat model (preview — xem docs/threat_model/THREAT_MODEL.md)

- **Attacker model:** Authenticated user (Customer), mục tiêu: truy cập object của Customer khác hoặc leo thang lên Employee/Chef
- **Attack surface:** Tất cả endpoint có object ID trong path/query
- **Trust boundary:** HTTP request tới http://127.0.0.1:8091
- **Out of scope:** SQL injection, XSS, infrastructure attacks

---

## Timeline

| Giai đoạn | Công việc | Output |
|-----------|-----------|--------|
| 1 | Đọc paper, phiếu tái lập | REPRODUCTION_CARD.md |
| 2 | Clone repo, ghi manifest, EDA | MANIFEST.md, schema, thống kê |
| 3 | Môi trường, lock requirements | requirements.lock.txt |
| 4 | Threat model + tiêu chí thành công | THREAT_MODEL.md |
| 5 | Baseline + stateful tester | src/dt069/ |
| 6 | Chạy thực nghiệm ≥3 runs | experiments/results/ |
| 7 | Metrics + analysis + report | report/ |
| 8 | Đóng gói, demo, slide | demo/, slides/ |

---

## Tiêu chí dừng thực nghiệm sớm

- API server down/unreachable → retry 3 lần, log warning, continue with available results
- Experiment chạy quá 30 phút/run → timeout, log partial results
- Tất cả endpoints đã được test đủ 3 runs → done
