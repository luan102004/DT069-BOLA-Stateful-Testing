# Đạo đức và an toàn — DT069

## Nguyên tắc cốt lõi

1. **Chỉ test lab cục bộ.** Toàn bộ thực nghiệm chỉ chạy trên container Docker bind `127.0.0.1:8091`, do nhóm dựng và sở hữu hoàn toàn. Không quét, không tấn công bất kỳ hệ thống nào khác ngoài lab này.

2. **Không đưa lab lên mạng công khai.** Repo DVR API có cảnh báo rõ: chỉ dùng cục bộ vì cố tình chứa lỗ hổng. Nhóm tuân thủ nghiêm ngặt điều này.

3. **Dữ liệu synthetic hoàn toàn.** Mọi tài khoản, đơn hàng, thực đơn trong lab đều là dữ liệu test giả. Không dùng dữ liệu cá nhân thật.

4. **Không lưu credential thật.** Token, mật khẩu test không được commit vào git. File `.gitignore` đã loại trừ `.env`, `*.token`.

5. **Mã nguồn open-source, giấy phép hợp lệ.** Lab target (DVR API) dùng GPL-3.0 — cho phép nghiên cứu/học tập. Toàn bộ tools sử dụng (Schemathesis, pytest, requests) có giấy phép tương thích.

6. **Không tuyên bố vượt giới hạn.** Báo cáo không tuyên bố phát hiện 0-day hoặc tấn công hệ thống thật; mục đích là học tập và nghiên cứu kiểm thử bảo mật API.

## Giới hạn phạm vi

| Được phép | Không được phép |
|---|---|
| Test BOLA trên http://127.0.0.1:8091 | Scan bất kỳ IP nào khác |
| Tạo tài khoản test (synthetic) | Dùng tài khoản thật |
| Đọc source code DVR API để lập ground truth | Tấn công infrastructure/database trực tiếp |
| Áp dụng patches vào fork local | Commit patches lên repo gốc mà không có issue/PR hợp lệ |
| Chia sẻ báo cáo học thuật | Công bố exploit cho hệ thống production |

## Xử lý dữ liệu sau thực nghiệm

- Log file không chứa token thật (mask bằng `***`)
- `experiments/` chỉ chứa JSON kết quả, không chứa payload nhạy cảm
- Trước khi nộp: chạy `git grep -r "token\|password\|secret"` để kiểm tra

*Ngày xác nhận: 2026-10-20 | Người xác nhận: DT069 nhóm*
