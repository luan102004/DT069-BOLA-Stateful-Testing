# TÀI LIỆU THAM KHẢO BÀI BÁO GỐC — tyag008
# Jones, Williams, Anthi (2026)
# "Giải phẫu đầu đọc kiểm soát truy cập: góc nhìn an ninh mạng"

## Thông tin bài báo

- **Tên bài báo:** The anatomy of an access control reader: a cybersecurity perspective
- **Tên tiếng Việt:** Giải phẫu đầu đọc kiểm soát truy cập: góc nhìn an ninh mạng
- **Tác giả:** Peter Jones, Lowri Williams, Eirini Anthi (Đại học Cardiff, Vương quốc Anh)
- **Tạp chí:** Journal of Cybersecurity, Tập 12, Số 1, 2026, tyag008
- **Nhà xuất bản:** Oxford University Press (OUP)
- **DOI:** [10.1093/cybsec/tyag008](https://doi.org/10.1093/cybsec/tyag008)
- **Ngày xuất bản:** 17/03/2026
- **Số trang:** 22
- **Giấy phép:** CC BY (Truy cập mở)
- **Đường dẫn trực tuyến:** https://academic.oup.com/cybersecurity/article/12/1/tyag008/8526453
- **Ngày truy cập:** 12/10/2026

---

## Tóm tắt (Abstract — nguyên văn tiếng Anh)

> Access control readers are the first line of defence for organizations to restrict access to their facilities to the people who are supposed to be there. Such readers represent a major investment for organizations and are replaced every 7–10 years. The choice of reader and credential made at the time the system was designed and installed may be vulnerable to an array of attacks, such as credential cloning and data transmission exploits, which would allow a threat actor to pass through an entrance undetected. Once the threat actor has entered the building, the people and/or assets that the organization are responsible for are at risk. Access control readers have a number of interfaces based on different technologies that may be attacked to learn more about the configuration and other features of the device. This information may then be used to craft an attack on a real system. To the best of our knowledge, this is the first paper that outlines the various technologies incorporated into these products and draws upon this data to present the first model of the contemporary access control reader. The model is then further developed by considering the cybersecurity implications of each of the technologies found in an access control reader. Finally, based on known attack vectors, the model may be used as a risk assessment framework for readers and credentials. From this foundation, a series of further research topics are then proposed.

## Tóm tắt (dịch tiếng Việt)

> Đầu đọc kiểm soát truy cập là tuyến phòng thủ đầu tiên giúp tổ chức hạn chế quyền ra vào cơ sở chỉ cho những người được phép. Các đầu đọc này đại diện cho khoản đầu tư lớn và thường được thay thế mỗi 7–10 năm. Lựa chọn đầu đọc và thẻ xác thực tại thời điểm hệ thống được thiết kế và lắp đặt có thể dễ bị tấn công bởi nhiều hình thức, như sao chép thẻ xác thực và khai thác lỗ hổng truyền dữ liệu, cho phép kẻ tấn công đi qua cửa ra vào mà không bị phát hiện. Khi kẻ tấn công đã vào bên trong tòa nhà, con người và/hoặc tài sản mà tổ chức chịu trách nhiệm bảo vệ sẽ gặp rủi ro. Đầu đọc kiểm soát truy cập có nhiều giao diện dựa trên các công nghệ khác nhau có thể bị tấn công để tìm hiểu cấu hình và các tính năng khác của thiết bị. Thông tin này sau đó có thể được sử dụng để thiết kế cuộc tấn công vào hệ thống thực. Theo hiểu biết của chúng tôi, đây là bài báo đầu tiên trình bày các công nghệ khác nhau được tích hợp trong các sản phẩm này và sử dụng dữ liệu đó để đưa ra mô hình đầu tiên của đầu đọc kiểm soát truy cập hiện đại. Mô hình sau đó được phát triển thêm bằng cách xem xét các tác động an ninh mạng của từng công nghệ có trong đầu đọc. Cuối cùng, dựa trên các vector tấn công đã biết, mô hình có thể được sử dụng như một khung đánh giá rủi ro cho đầu đọc và thẻ xác thực. Từ nền tảng này, một loạt chủ đề nghiên cứu tiếp theo được đề xuất.

---

## Cấu trúc bài báo (12 phần)

### Phần 1. Giới thiệu (Introduction)
- Lịch sử khóa và chìa khóa hơn 4.000 năm → hệ thống kiểm soát truy cập điện tử hiện đại (PACS)
- Đầu tư vốn lớn, chu kỳ thay thế 7–10 năm
- Nguy cơ: đầu đọc có thể bị tấn công mà tổ chức không hay biết

### Phần 2. Thông tin nền tảng (Background Information)
- Kiến trúc PACS: Đầu đọc → Bộ điều khiển truy cập (ACU) → Máy chủ
- Các loại thẻ xác thực: thẻ tần số thấp 125kHz, thẻ thông minh (MIFARE, DESFire), thẻ di động (BLE/NFC)
- Giao thức truyền dữ liệu: Wiegand (không mã hóa), OSDP (mã hóa AES-128)

### Phần 3. Công trình liên quan (Related Work)
- Nghiên cứu về bảo mật RFID, lỗ hổng thẻ thông minh
- Khai thác phân tán khóa MIFARE Classic
- Tấn công khôi phục khóa iCLASS
- Hack phần cứng hệ thống kiểm soát ra vào tòa nhà

### Phần 4. Phương pháp và phạm vi khảo sát (Methodology and Scope of Review)
- Phương pháp: tổng quan kỹ thuật có cấu trúc (KHÔNG phải tổng quan hệ thống văn bản)
- Phạm vi: khảo sát datasheets, linh kiện, các điểm lỗi đã biết
- Tiêu chí bao gồm/loại trừ cho các công nghệ được xem xét

### Phần 5. Khảo sát bảng thông số kỹ thuật (Data Sheet Review)
- Phân tích thông số kỹ thuật từ nhà sản xuất
- Các tính năng phần cứng tiêu chuẩn
- So sánh đầu đọc từ nhiều hãng sản xuất

### Phần 6. Khảo sát công nghệ và an ninh mạng (Technology and Cybersecurity Review)
- RFID tần số thấp (125kHz): HID Prox, EM4100 — dễ sao chép
- RFID tần số cao (13.56MHz): MIFARE Classic (đã bị phá mã), DESFire EV2/EV3
- Giao diện Wiegand: không mã hóa, dễ bị nghe lén/phát lại
- OSDP v2: mã hóa AES-128, xác thực hai chiều
- Thẻ xác thực di động BLE/NFC: công nghệ mới, chưa đánh giá đầy đủ
- Giao thức dự phòng: RS-485, TCP/IP

### Phần 7. Giải phẫu chức năng của đầu đọc kiểm soát truy cập (ĐÓNG GÓP CHÍNH)
- **Mô hình giải phẫu đầu tiên** toàn diện của đầu đọc kiểm soát truy cập hiện đại
- Ánh xạ các giao diện phần cứng, công nghệ nhúng, giao thức truyền thông

**Chuỗi chức năng (6 thành phần):**
```
[Người giữ thẻ] → [Thẻ xác thực] → [Đầu đọc] → [Bộ điều khiển] → [Máy chủ] → [Quản trị viên]
```

**Các tầng và chức năng:**

| Tầng | Chức năng | Công nghệ | Bề mặt tấn công |
|------|-----------|-----------|-----------------|
| Thẻ xác thực (Credential) | Mang thông tin định danh | RFID, thẻ thông minh, di động | Sao chép, phát lại |
| Đầu đọc (Reader) | Đọc thẻ, chuyển dữ liệu đến ACU | Phần cứng, firmware | Giả mạo vật lý, nghe lén |
| Bộ điều khiển (ACU) | Quyết định cấp/từ chối quyền | Wiegand/OSDP | Tấn công giao thức |
| Máy chủ (Server) | Nguồn dữ liệu chính thức | Mạng, cơ sở dữ liệu | Nghe lén mạng, rò rỉ dữ liệu |
| Quản trị (Admin) | Quản trị hệ thống | Giao diện web, serial | Truy cập trái phép |

### Phần 8. Mô hình kẻ tấn công (Attacker Model)
- **Đối tượng đe dọa:** người trong tổ chức, kẻ tấn công bên ngoài, nhà nước tài trợ
- **Năng lực:** truy cập vật lý, công cụ điện tử, khai thác phần mềm
- **Đường dẫn tấn công:**
  - Sao chép thẻ xác thực (nhân bản thẻ RFID/NFC)
  - Nghe lén Wiegand (tấn công xen giữa trên bus dữ liệu)
  - Giả mạo đầu đọc (thao tác vật lý)
  - Trích xuất firmware và dịch ngược
  - Tấn công chuyển tiếp (mở rộng tầm đọc)
  - Tấn công vét cạn (thẻ tần số thấp)

### Phần 9. Ứng dụng minh họa khung đề xuất (Demonstrative Application)
- Áp dụng mô hình giải phẫu vào đánh giá rủi ro thực tế
- Đánh giá tổ hợp đầu đọc + thẻ xác thực cụ thể
- Xếp hạng mức độ rủi ro theo từng tầng

### Phần 10. Kết luận (Conclusion)
- Trình bày mô hình giải phẫu đầu tiên toàn diện
- Xác định bề mặt tấn công ẩn trong phần cứng bảo mật vật lý
- Mô hình có thể dùng làm khung đánh giá rủi ro

### Phần 11. Hướng phát triển (Future Work)
- Nghiên cứu tấn công chuyển tiếp/kênh phụ mới
- Đánh giá bảo mật thẻ xác thực di động
- Tích hợp AI/ML vào phát hiện bất thường cho PACS
- Tăng cường bảo mật triển khai OSDP

### Phần 12. Đóng góp tác giả, Xung đột lợi ích, Tài trợ, Tài liệu tham khảo

---

## Đóng góp chính của bài báo

1. **Mô hình giải phẫu đầu tiên** toàn diện của đầu đọc kiểm soát truy cập hiện đại
2. **Khung đánh giá rủi ro** ánh xạ các vector tấn công vào từng tầng
3. **Mô hình kẻ tấn công** thể hiện sự chồng chéo giữa bề mặt tấn công vật lý và số
4. **Đề xuất hướng nghiên cứu tương lai** để tăng cường PACS

---

## Hạn chế của bài báo (quan trọng cho đề tài DT069)

| # | Hạn chế | Ảnh hưởng đến DT069 |
|---|---------|---------------------|
| 1 | Chỉ nghiên cứu phần cứng PACS | DT069 phải điều chỉnh sang phần mềm/API |
| 2 | Không có kiểm thử tự động | DT069 xây dựng framework kiểm thử tự động |
| 3 | Không có chuỗi kiểm thử có trạng thái | DT069 thiết kế stateful test sequences |
| 4 | Không có lọc dương tính giả | DT069 xây oracle phân loại TP/FP/TN |
| 5 | Không có tối thiểu hóa | DT069 sử dụng delta debugging |
| 6 | Đánh giá rủi ro chỉ định tính | DT069 có các chỉ số định lượng |
| 7 | Chỉ một mô hình kẻ tấn công | DT069 kiểm thử đa vai trò + đa người dùng |

---

## Ánh xạ từ bài báo sang DT069 (ánh xạ 6 tầng)

| Tầng PACS (Bài báo) | Tương ứng Web API (DT069) | Vai trò trong kiểm thử BOLA |
|---|---|---|
| **Người giữ thẻ (Cardholder)** | Người dùng (Chef, Employee, Customer) | Chủ thể — tạo token, sở hữu đối tượng |
| **Thẻ xác thực (Credential)** | JWT Bearer Token | Phương tiện xác thực — hoán đổi token giữa người dùng |
| **Đầu đọc (Reader)** | API Endpoint (URL + phương thức) | Điểm truy cập — nơi kiểm tra quyền sở hữu đối tượng |
| **Bộ điều khiển (ACU)** | Middleware xác thực (RolesBasedAuthChecker) | Quyết định cấp quyền — nơi BOLA xảy ra |
| **Máy chủ (Server)** | Cơ sở dữ liệu PostgreSQL | Nguồn dữ liệu chính — truy vấn thiếu lọc user_id |
| **Quản trị (Admin Client)** | Endpoint quản trị (/admin/*, /users/*) | Mục tiêu BOLA dọc (vertical) |

---

## So sánh thông số bài báo và đề tài DT069

| Tiêu chí | Bài báo (Jones và cộng sự, 2026) | Đề tài DT069 |
|---|---|---|
| **Loại nghiên cứu** | Tổng quan kỹ thuật có cấu trúc | Thực nghiệm định lượng |
| **Lĩnh vực** | Kiểm soát truy cập vật lý (phần cứng) | Bảo mật Web API (phần mềm) |
| **Đối tượng nghiên cứu** | Đầu đọc PACS thương mại | Damn Vulnerable RESTaurant API |
| **Phương pháp** | Phân tích datasheet + đánh giá chuyên gia | Kiểm thử tự động có trạng thái |
| **Mô hình** | Giải phẫu PACS 6 tầng | Giải phẫu API 6 thành phần (điều chỉnh) |
| **Mô hình kẻ tấn công** | Vật lý + điện tử | BOLA: ngang (horizontal) + dọc (vertical) |
| **Tập dữ liệu** | Không có | 5 điểm BOLA ground truth |
| **Kiểm thử tự động** | Không có | Framework Python + Docker |
| **Chỉ số đo lường** | Không có (chỉ định tính) | Số BOLA, recall, precision, FPR, coverage |
| **Kiểm định thống kê** | Không có | Mann-Whitney U (p=0.009), Cliff's delta (-1.0), CI 95% |
| **Kết quả** | Phân loại + khuyến nghị | 20 thực nghiệm, 3 bản vá, 31 test |
| **Khả năng tái lập** | Không áp dụng | Seeds cố định, Docker, mã nguồn mở |

---

## Trích dẫn chính (từ tóm tắt bài báo)

> "Theo hiểu biết của chúng tôi, đây là bài báo đầu tiên trình bày các công nghệ khác nhau được tích hợp trong các sản phẩm này và sử dụng dữ liệu đó để đưa ra mô hình đầu tiên của đầu đọc kiểm soát truy cập hiện đại."

> "Mô hình sau đó được phát triển thêm bằng cách xem xét các tác động an ninh mạng của từng công nghệ có trong đầu đọc kiểm soát truy cập."

> "Dựa trên các vector tấn công đã biết, mô hình có thể được sử dụng như một khung đánh giá rủi ro cho đầu đọc và thẻ xác thực."

---

*Tài liệu này tóm tắt đầy đủ bài báo gốc từ thông tin công khai (tóm tắt, mục lục, tổng hợp trên web).*
*PDF bài báo: xem tại https://doi.org/10.1093/cybsec/tyag008 (Truy cập mở CC BY)*
*Ngày tạo: 12/10/2026 | Dự án: DT069 — An toàn Bảo mật HTTT 2026–2027*
