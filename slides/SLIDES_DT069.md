# TÀI LIỆU THUYẾT MINH SLIDE — ĐỀ TÀI DT069 (BÁO CÁO CÁ NHÂN)
## TRƯỜNG ĐẠI HỌC TÀI NGUYÊN VÀ MÔI TRƯỜNG THÀNH PHỐ HỒ CHÍ MINH
### KHOA CÔNG NGHỆ THÔNG TIN — LỚP: CNPM_1

- **Sinh viên thực hiện:** LƯU GIA LUÂN
- **Giảng viên hướng dẫn:** Thầy PHẠM TRỌNG HUYNH
- **Học phần:** An toàn và Bảo mật Hệ thống Thông tin (Năm học 2026 – 2027)
- **Tên đề tài:** Nghiên cứu phát hiện lỗ hổng Broken Object Level Authorization (BOLA) bằng kỹ thuật Stateful Testing trên REST API

---

### Slide 1: Trang bìa (Title)
- **Cơ quan & Trường:** BỘ TÀI NGUYÊN VÀ MÔI TRƯỜNG — TRƯỜNG ĐẠI HỌC TÀI NGUYÊN VÀ MÔI TRƯỜNG TP. HỒ CHÍ MINH.
- **Khoa & Lớp:** KHOA CÔNG NGHỆ THÔNG TIN — LỚP: CNPM_1.
- **Tiêu đề:** NGHIÊN CỨU PHÁT HIỆN LỖ HỔNG BROKEN OBJECT LEVEL AUTHORIZATION (BOLA) BẰNG KỸ THUẬT STATEFUL TESTING TRÊN REST API.
- **Sinh viên thực hiện:** LƯU GIA LUÂN.
- **Giảng viên giảng dạy / hướng dẫn:** Thầy PHẠM TRỌNG HUYNH.
- **Mã đề tài:** DT069 — Môn học: An toàn và Bảo mật Hệ thống Thông tin.
- **Target thực nghiệm:** Damn Vulnerable RESTaurant API (FastAPI + PostgreSQL trên Docker).
- **Địa điểm:** TP. Hồ Chí Minh, Năm học 2026 – 2027.

---

### Slide 2: BOLA là gì & Vì sao Stateless Fuzzing thất bại?
- **Khái niệm:** BOLA (Broken Object Level Authorization) — Lỗ hổng #1 trong OWASP API Security Top 10 (2023).
- **Cơ chế:** Máy chủ nhận Object ID từ Client nhưng bỏ qua việc kiểm tra quyền sở hữu (`order.customer_id == current_user.id`).
- **Phân loại:**
  - *Horizontal BOLA (Leo quyền ngang):* Customer B xem/sửa/xóa đơn hàng của Customer A.
  - *Vertical BOLA (Leo quyền dọc):* Customer thông thường tự nâng vai trò lên Chef qua endpoint quản trị.
- **Vì sao Stateless thất bại:** Stateless fuzzer sinh ID ngẫu nhiên không có trạng thái $\rightarrow$ 404/422 $\rightarrow$ Bỏ lọt 100% BOLA. Giải pháp Stateful duy trì chuỗi có ngữ cảnh thật trong Database.

---

### Slide 3: Mục tiêu Dự án & Ba Câu hỏi Nghiên cứu (Research Questions)
- **Mục tiêu:** Xây dựng khung kiểm thử có trạng thái tự động duy trì đa người dùng, đa vai trò và Object Graph trên môi trường Lab API thật.
- **RQ1 (Khả năng phát hiện):** Stateful testing có phát hiện được nhiều BOLA hơn Stateless baseline không? (Kỳ vọng: 100% Recall vs 0%).
- **RQ2 (Kiểm soát cảnh báo giả):** BOLA Oracle đa tầng có giữ được FPR < 20%? (Kỳ vọng: FPR = 0% nhờ bộ lọc public endpoint).
- **RQ3 (Tối thiểu hóa chuỗi lỗi):** Delta Debugging có cô lập được chuỗi request vi phạm tối thiểu không? (Kỳ vọng: Rút gọn xuống 2 request).

---

### Slide 4: Bài báo Khoa học Nền tảng (*The Anatomy of an Access Control Reader*)
- **Thông tin xuất bản:** Jones, Williams, Anthi (Cardiff University), *Journal of Cybersecurity*, Oxford University Press, 2026, DOI: 10.1093/cybsec/tyag008 (CC BY 4.0).
- **Hình ảnh bài báo gốc tích hợp:**
  - *Hình 1 bài báo:* Kiến trúc hệ thống kiểm soát ra vào vật lý (PACS): Thẻ (Credential) $\rightarrow$ Đầu đọc (Reader) $\rightarrow$ Bộ điều khiển (ACU) $\rightarrow$ Máy chủ (Server).
  - *Hình 19 bài báo:* Giản đồ xung thời gian giao thức Wiegand (Data 0/Data 1) truyền bản rõ thô, không mã hóa.
  - *Hình 22 bài báo:* Thiết bị gián điệp phần cứng BLEKey gắn lén vào dây dẫn Wiegand để đánh cắp mã thẻ.

---

### Slide 5: Ánh xạ Mô hình Giải phẫu từ Bài báo sang Đề tài DT069 (Anatomy Mapping)
- **Hình ảnh bài báo gốc tích hợp:**
  - *Hình 24 bài báo:* Sơ đồ giải phẫu chức năng của đầu đọc kiểm soát truy cập (Functional Anatomy Model).
  - *Hình 25 bài báo:* Góc nhìn của kẻ tấn công đối với bề mặt tấn công của đầu đọc (Attacker's view).
- **Bảng ánh xạ 6 thành phần từ PACS sang Web API:**
  1. Cardholder (Người giữ thẻ) $\rightarrow$ User xác thực (Chef, Employee, Customer).
  2. Credential (Thẻ định danh) $\rightarrow$ JWT Bearer Token.
  3. Reader (Đầu đọc tiếp nhận) $\rightarrow$ HTTP Request Client (`Authorization: Bearer`).
  4. ACU (Điểm ra quyết định phân quyền) $\rightarrow$ Endpoint Handler (`crud.py` - điểm kiểm tra quyền sở hữu).
  5. AC Server (Nguồn sự thật) $\rightarrow$ PostgreSQL Database (`users`, `orders`).
  6. Admin Client (Quản trị) $\rightarrow$ Admin Endpoints (`/admin/*`, `PUT /users/{id}/role`).

---

### Slide 6: So sánh Đối chiếu Toàn diện: Bài báo gốc vs. Đề tài DT069
- **Ma trận so sánh 8 chiều cốt lõi:**
  1. *Lĩnh vực đối tượng:* Phần cứng vật lý (PACS) vs. Phần mềm Web API (REST).
  2. *Bản chất nghiên cứu:* Tổng quan kỹ thuật định tính vs. Thực nghiệm định lượng có đối chứng.
  3. *Công cụ & Mã nguồn:* Không có công cụ vs. Stateful Testing Engine hoàn chỉnh bằng Python.
  4. *Môi trường kiểm thử:* Không có lab/dataset vs. Lab Damn Vulnerable RESTaurant API trên Docker.
  5. *Mô hình kẻ tấn công:* Sao chép thẻ vật lý & skimming vs. BOLA leo quyền ngang & leo quyền dọc.
  6. *Đo lường & Chỉ số:* Không có chỉ số định lượng vs. Recall, Precision, FPR, Coverage, Runtime, CPU/RAM.
  7. *Quy mô thực nghiệm:* Không thực nghiệm lặp lại vs. 20 lượt chạy thực nghiệm có kiểm soát (5 seeds × 4 biến thể, $p = 0.009$).
  8. *Khắc phục lỗ hổng:* Khuyến nghị chính sách chung vs. Bản vá Fixed Version & Regression Tests.
- **Khẳng định học thuật:** DT069 kế thừa và phát triển phương pháp luận của paper lên tầm cao mới.

---

### Slide 7: 5 Cải tiến & Đóng góp Vượt trội của DT069 so với Bài báo
1. **Từ Khung lý thuyết sang Công cụ thực thi (Operational Tool):** Tự động hóa hoàn toàn quy trình kiểm thử phân quyền thay vì 8 câu hỏi trên giấy.
2. **BOLA Oracle Thông minh với FPR = 0%:** Máy trạng thái lọc bỏ triệt để cảnh báo giả từ endpoint công khai.
3. **Tối thiểu hóa Chuỗi lỗi bằng Delta Debugging:** Rút gọn chuỗi phức tạp về dạng tối thiểu tái hiện được dưới 0.1s.
4. **Đo lường Định lượng & Kiểm định Thống kê:** Đạt 100% Recall trên 5 BOLA ground truth, kiểm định Mann-Whitney U ($p = 0.009$, Cliff's $\delta = -1.0$).
5. **Đóng kín Chu trình An ninh (Closed-Loop Remediation):** Viết bản vá bảo mật backend và chứng minh 0 lỗi hồi quy qua regression tests.

---

### Slide 8: Đối tượng Thực nghiệm: Damn Vulnerable RESTaurant API
- Stack: FastAPI + PostgreSQL trên Docker Compose cục bộ (127.0.0.1:8091).
- Quy mô: 22 endpoints, 7 BOLA candidates, mã nguồn mở GPL-3.0.
- 3 vai trò: Chef (Quản trị), Employee (Nhân viên), Customer (Khách hàng).

---

### Slide 9: Kiến trúc Hệ thống Kiểm thử Có trạng thái DT069
- **Tầng 1 (Input Layer):** Lab Manager, User Registry, Object Graph.
- **Tầng 2 (Core Engine):** Sequence Generator, BOLA Oracle, Delta Debugger.
- **Tầng 3 (Evaluation Layer):** Baseline Runner, Experiment Runner, Metrics Calculator.

---

### Slide 10: BOLA Oracle — Logic Cây Quyết định
- Xử lý 6 trường hợp: 401/403 (TN), 404 (TN), 200 Public (TN), 200 Own Object (TN), 200 Victim's Object (BOLA TP!), 200 Chef Endpoint (Vertical BOLA TP!).

---

### Slide 11: Thiết kế Thực nghiệm (Matrix 4 Biến thể × 5 Seeds)
- V0 (Baseline Stateless), V1 (Stateful Single), V2 (Stateful Multi), V3 (Stateful + Minimizer).
- Chạy 100% API thật, cố định 5 seeds, đo lường đầy đủ runtime và tài nguyên phần cứng.

---

### Slide 12: Kết quả Thực nghiệm Định lượng
- Bảng số liệu thực tế: V0 = 0 BOLA (Recall 0%), V1/V2/V3 = 5 BOLA (Recall 100%, Precision 100%, FPR 0%).
- p-value = 0.009, Cliff's delta = -1.0 chứng minh tính vượt trội có ý nghĩa thống kê.

---

### Slide 13: Danh mục 5 Lỗ hổng BOLA Phát hiện
- Chi tiết 5 lỗ hổng: `GET /orders/{id}`, `PUT /orders/{id}`, `DELETE /orders/{id}`, `GET /orders/{id}/status`, `PUT /users/{id}/role`.
- Phân tích nguyên nhân gốc trong `app/apis/orders/crud.py`.

---

### Slide 14: Bản vá Bảo mật (Fixed Version) & Kiểm thử Hồi quy
- So sánh mã nguồn trước và sau khi vá (`Order.customer_id == current_user.id`).
- Kết quả Regression Test Suite: 100% lỗ hổng bị chặn (403), 100% chức năng hợp lệ được bảo toàn.

---

### Slide 15: Bộ Test Suite Toàn diện & Độ Tin cậy Kỹ thuật
- Unit Tests, Integration Tests, Negative Tests đạt 100% passed.
- Tuân thủ PEP 8, requirements locked, script `python scripts/run_all.py` chạy tự động một lệnh.

---

### Slide 16: Hạn chế & Hướng Nghiên cứu Mở rộng
- Hạn chế: Thử nghiệm trong lab cục bộ, tập trung vào REST/JSON, phụ thuộc vào tài liệu OpenAPI.
- Hướng mở rộng: Tích hợp LLM suy diễn ngữ cảnh, mở rộng sang GraphQL/gRPC, tích hợp CI/CD DevSecOps.

---

### Slide 17: Kết luận & Lời cảm ơn
- **Tổng kết 3 trụ cột:** Tiếp thu học thuật vững chắc $\rightarrow$ Hiệu năng thực nghiệm đột phá $\rightarrow$ Đóng kín vòng lặp an ninh bằng bản vá.
- **Lời cảm ơn:** Trân trọng cảm ơn Thầy PHẠM TRỌNG HUYNH đã tận tình hướng dẫn và giảng dạy.
- **Sinh viên thực hiện:** LƯU GIA LUÂN — Lớp: CNPM_1 — Khoa Công nghệ Thông tin, Trường Đại học Tài nguyên và Môi trường TP. Hồ Chí Minh.
