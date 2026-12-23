# Ghi chú về độ lệch giữa paper và đề tài DT069

## Tóm tắt vấn đề

- **Đề tài DT069:** Phát hiện BOLA bằng stateful testing trên REST API (phần **mềm**).
- **Paper được gán:** Jones, Williams, Anthi, "The anatomy of an access control reader: a cybersecurity perspective", Journal of Cybersecurity 12(1), 2026, DOI 10.1093/cybsec/tyag008 — tổng quan có cấu trúc về đầu đọc kiểm soát ra vào **vật lý** (thẻ RFID, smart card, giao thức Wiegand/OSDP).
- **Hệ quả:** Paper **không có** dataset, thuật toán kiểm thử hay metric định lượng (path coverage, BOLA findings, false positives). Không thể "tái lập số liệu của paper".

## Thực tế về paper (xác minh ngày 2026-10-19)

- Đăng 17/03/2026, truy cập mở (CC BY), 22 trang
- Loại: structured technical review (tác giả nói rõ KHÔNG phải systematic literature review)
- Đối tượng: đầu đọc vật lý (thẻ 125kHz, smart card, mobile credential, Wiegand, OSDP)
- **Không có:** code, dataset, benchmark, API testing, BOLA, stateful test sequence

## Hướng xử lý đề xuất

**Tái lập CÓ CHỌN LỌC PHƯƠNG PHÁP LUẬN** (không phải số liệu):

| Giai đoạn trong paper | Áp dụng vào DT069 |
|---|---|
| (1) Tiêu chí phạm vi bao gồm/loại trừ | Tiêu chí chọn endpoint, vai trò, object có ID |
| (2) Mô hình "giải phẫu" hệ thống (6 layer) | Mô hình 6 thành phần API: User→Token→HTTP→Handler→DB→Admin |
| (3) Phân tích C/I/A từng thành phần | C/I/A cho Token, Handler (ACU), DB, Admin endpoint |
| (4) Mô hình kẻ tấn công | Kịch bản BOLA: horizontal (cùng role), vertical (khác role) |
| (5) Demonstrative application | Chạy framework test trên Damn Vulnerable RESTaurant API |

Chi tiết: xem `docs/ANATOMY_MODEL.md` và `docs/ATTACKER_MODEL.md`.

## Ràng buộc báo cáo

- **KHÔNG** nói "tái lập số liệu của paper"
- **PHẢI** nói "tái lập phương pháp luận của paper và áp dụng cho domain API"
- Mọi chỉ số (coverage, findings, FP, recall) là **của nhóm**, không phải của paper
- Phần [CẦN XÁC MINH]: toàn văn paper được truy cập qua OUP open access (CC BY)

## Câu hỏi đã/cần gửi giảng viên

1. Đề tài DT069 gán paper trên có đúng chủ đích không, hay cho phép dùng thêm tài liệu về API security/BOLA (ví dụ OWASP API Security Top 10)?
2. Có chấp nhận "tái lập phương pháp luận" thay cho tái lập số liệu không?
3. Quy định số trang/định dạng báo cáo, số người, hình thức nộp?

Xem mẫu email: `docs/EMAIL_GIANG_VIEN.md` | Phản hồi: ghi vào `docs/DECISION_LOG.md`
