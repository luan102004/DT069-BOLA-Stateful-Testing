# GHI CHÚ BÀI BÁO — tyag008

## Thông tin chung

- **Tên bài báo:** "The anatomy of an access control reader: a cybersecurity perspective"
- **Tên tiếng Việt:** "Giải phẫu đầu đọc kiểm soát truy cập: góc nhìn an ninh mạng"
- **Tác giả:** Peter Jones, Lowri Williams, Eirini Anthi (Đại học Cardiff)
- **DOI:** 10.1093/cybsec/tyag008
- **Tạp chí:** Journal of Cybersecurity, Oxford University Press
- **Ngày truy cập:** 12/10/2026 (truy cập mở CC BY)

---

## Tóm tắt nội dung

### Vấn đề nghiên cứu
Hệ thống kiểm soát truy cập vật lý (PACS) — các thiết bị đọc thẻ tại điểm vào — được sử dụng 7–10 năm. Chưa có mô hình toàn diện nào phân tích cấu trúc bên trong (anatomy) của đầu đọc, dẫn đến thiếu khung đánh giá rủi ro.

### Đóng góp chính
1. **Mô hình giải phẫu đầu tiên** toàn diện của đầu đọc kiểm soát truy cập hiện đại: ánh xạ các giao diện phần cứng, công nghệ nhúng, giao thức truyền thông.
2. **Khung đánh giá rủi ro** dựa trên các vector tấn công đã biết, ánh xạ vào từng tầng.
3. **Mô hình kẻ tấn công** thể hiện sự chồng chéo giữa bề mặt tấn công vật lý và kỹ thuật số.
4. **Đề xuất hướng nghiên cứu tương lai** để tăng cường bảo mật PACS.

### Kiến trúc các tầng (từ mô tả trong bài báo)
```
[Thẻ xác thực] → [Đầu đọc] → [Bộ điều khiển] → [Máy chủ trung tâm]
       ↑               ↑            ↑                 ↑
   Sao chép        Giả mạo      Wiegand/         Tấn công
   RFID/NFC       phần cứng      OSDP             mạng
```

### Vector tấn công theo tầng
| Tầng | Vector tấn công |
|------|-----------------|
| Thẻ xác thực | Sao chép thẻ (RFID/NFC), tấn công phát lại |
| Đầu đọc | Giả mạo vật lý, thao tác firmware |
| Bộ điều khiển (bus Reader-ACU) | Nghe lén/phát lại Wiegand (không mã hóa) |
| Máy chủ | Tấn công xen giữa mạng, rò rỉ dữ liệu |

---

## Phân tích ánh xạ sang kiểm thử BOLA trên Web API (DT069)

| Tầng PACS | Tương ứng Web API | Vector tấn công BOLA |
|-----------|-------------------|---------------------|
| Thẻ xác thực | JWT/Bearer token | Sử dụng token của người dùng X để truy cập đối tượng của người dùng Y |
| Đầu đọc | API endpoint (URL + phương thức) | Endpoint không kiểm tra quyền sở hữu đối tượng |
| Bộ điều khiển | Middleware xác thực (RolesBasedAuthChecker) | Middleware chỉ kiểm tra vai trò, không kiểm tra quyền sở hữu |
| Máy chủ | Cơ sở dữ liệu PostgreSQL | Truy vấn DB không lọc theo user_id |

### Khung phân loại cho DT069

Bài báo mô tả **mô hình giải phẫu 4 tầng** → DT069 áp dụng thành **khung kiểm thử 4 giai đoạn**:

1. **Giai đoạn 1 (Thẻ xác thực):** Đăng nhập, lấy token cho từng vai trò/người dùng
2. **Giai đoạn 2 (Khám phá Endpoint):** Phân tích OpenAPI spec, ánh xạ endpoint có object ID
3. **Giai đoạn 3 (Kiểm thử ủy quyền):** Kiểm thử truy cập chéo người dùng, truy cập chéo vai trò
4. **Giai đoạn 4 (Xác thực dữ liệu):** Kiểm tra nội dung phản hồi (có phải dữ liệu của nạn nhân không?)

---

## Hạn chế của bài báo liên quan đến DT069

1. **Phạm vi giới hạn ở phần cứng:** Bài báo không đề cập API/phần mềm. DT069 mở rộng khung sang lĩnh vực Web API.
2. **Không có kiểm thử tự động:** Bài báo là tổng quan/khung, không có công cụ kiểm thử tự động.
3. **Không có chuỗi có trạng thái:** Truy cập vật lý không có khái niệm "chuỗi yêu cầu".
4. **Không có lọc dương tính giả:** Không bàn về dương tính giả trong phát hiện tấn công.
5. **Không có tối thiểu hóa:** Không có khái niệm thu gọn kịch bản tấn công.
6. **Rủi ro đánh giá định tính:** Không có chỉ số định lượng như path coverage, FPR.
7. **Mô hình kẻ tấn công đơn:** Bài báo giả định kẻ tấn công có quyền vật lý; DT069 kiểm thử nhiều loại kẻ tấn công.

---

## Trích dẫn sử dụng trong báo cáo

> "Theo hiểu biết của chúng tôi, đây là bài báo đầu tiên trình bày các công nghệ khác nhau được tích hợp trong các sản phẩm này và sử dụng dữ liệu đó để đưa ra mô hình đầu tiên của đầu đọc kiểm soát truy cập hiện đại." [Jones và cộng sự, tyag008]

> "Nghiên cứu đánh giá các rủi ro an ninh mạng cụ thể liên quan đến từng thành phần và công nghệ có trong đầu đọc." [Jones và cộng sự, tyag008]

> "Tận dụng các vector tấn công đã biết, các tác giả chuyển đổi mô hình giải phẫu thành khung đánh giá rủi ro thực tiễn." [Jones và cộng sự, tyag008]

---

## Điểm tái lập trong DT069

| Điểm tái lập | Mô tả | File DT069 |
|--------------|-------|-----------|
| Phân loại 4 tầng | Điều chỉnh sang Web API | `src/dt069/modeling/object_graph.py` |
| Khung đánh giá rủi ro | Tự động hóa qua oracle | `src/dt069/oracle/bola_oracle.py` |
| Mô hình kẻ tấn công | Đa vai trò, đa người dùng | `src/dt069/modeling/user_model.py` |
| Ánh xạ vector tấn công | Tổ hợp endpoint + vai trò | `src/dt069/generation/sequence_generator.py` |
| Tối thiểu hóa (mới) | Delta debugging | `src/dt069/minimize/delta_debugger.py` |

---

*Ngày tạo: 12/10/2026 | Dự án: DT069 — An toàn Bảo mật HTTT 2026–2027*
