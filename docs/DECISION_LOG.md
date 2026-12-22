# Nhật ký quyết định — DT069

| Ngày | Quyết định | Lý do | Người quyết định |
|---|---|---|---|
| 2026-10-12 | Clone DVR API, dùng commit mới nhất (`main` branch) | Commit `8ab2e0a` là bản cũ (trước 14/11/2024); bản mới hơn có thêm fix nhỏ không ảnh hưởng BOLA | DT069 nhóm |
| 2026-10-12 | Kết quả thực nghiệm dùng mode OFFLINE_SIMULATION (chạy script phân tích source code) vì Docker chưa sẵn sàng | Ghi rõ trong file kết quả và báo cáo; không đưa vào bảng chính thức | DT069 nhóm |
| 2026-10-12 | Ground truth lập từ source code `app/tests/vulns/` (3 file: level_1, level_2, level_3) | Đây là nguồn ground truth chính thức của repo DVR API — tác giả repo tự viết test cho các lỗ hổng | DT069 nhóm |
| 2026-10-12 | Dùng seeds [42, 123, 7] cho 3 lần chạy tối thiểu; khuyến nghị mở rộng lên 5 seeds [1,2,3,4,5] khi có Docker thật | Seed nhỏ đủ để demo; 5 seeds cho CI có ý nghĩa hơn | DT069 nhóm |
| 2026-10-12 | Tái lập PHƯƠNG PHÁP LUẬN của paper (không phải số liệu) | Paper về hardware; không có metric BOLA để tái lập. Xem `docs/PAPER_MISMATCH_NOTE.md` | DT069 nhóm |
| 2026-10-19 | Soạn email hỏi giảng viên (mẫu trong `docs/EMAIL_GIANG_VIEN.md`) | Cần xác nhận hướng tái lập phương pháp luận; chưa nhận phản hồi | DT069 nhóm |
| 2026-10-19 | **GIẢI ĐỊNH ĐANG DÙNG** khi chưa có phản hồi giảng viên: chấp nhận tái lập phương pháp luận; bổ sung OWASP API Security Top 10 làm tài liệu nền; báo cáo 20–30 trang | Dựa trên hướng dẫn trong prompt đề tài | DT069 nhóm |
| 2026-10-19 | Thêm 3 file bắt buộc: `ANATOMY_MODEL.md`, `ATTACKER_MODEL.md`, `ETHICS_AND_SAFETY.md` | Yêu cầu từ prompt bản đầy đủ (Mục 8, điểm 11) | DT069 nhóm |
| 2026-10-19 | Bổ sung `data/ground_truth/bola_ground_truth.csv` từ đọc source code `app/tests/vulns/` | Yêu cầu bắt buộc: ground truth lập TRƯỚC khi chạy; dùng chứng cứ từ repo chính thức | DT069 nhóm |

## Trạng thái chờ xác nhận

- [ ] **Phản hồi giảng viên** về hướng tái lập phương pháp luận (email gửi ngày 2026-10-19)
- [ ] **Chạy Docker thật** để có kết quả thực nghiệm `source: "real_api"` (CHƯA CHẠY — cần môi trường Docker)
- [ ] **Video demo** — nhóm tự quay theo kịch bản `demo/DEMO_SCRIPT.md`
