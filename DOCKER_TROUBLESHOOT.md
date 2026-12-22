# HƯỚNG DẪN CHẠY LAB DOCKER — DT069 (Windows)
# Cập nhật: 2026-10-20

## Vấn đề đang gặp
Docker pull bị lỗi `EOF` khi tải image `postgres:15.4-alpine` từ registry.  
Nguyên nhân phổ biến: MTU mismatch giữa Docker và mạng (VPN, proxy, ISP).

## Bước 1 đã làm: Cấu hình daemon.json (MTU=1400, DNS=8.8.8.8)
File: `%APPDATA%\Docker\daemon.json`
```json
{
  "dns": ["8.8.8.8", "1.1.1.1"],
  "mtu": 1400,
  "max-concurrent-downloads": 3,
  "max-download-attempts": 5
}
```

## Bước 2: Khởi động lại Docker Desktop
Sau khi khởi động lại Docker Desktop, thử lại:
```powershell
docker pull postgres:15.4-alpine
```

## Nếu vẫn EOF — Thử các cách sau:

### Cách A: Dùng mirror registry
Thêm vào daemon.json:
```json
{
  "registry-mirrors": ["https://mirror.gcr.io", "https://hub-mirror.c.163.com"]
}
```

### Cách B: Pull bằng tag khác (không dùng alpine)
Sửa docker-compose.yml của DVR API:
```
db:
  image: postgres:15  ← bỏ -alpine
```

### Cách C: Tắt VPN (nếu đang dùng)
VPN thường đổi MTU → EOF khi download layer lớn.

### Cách D: Thử dùng `docker pull --disable-content-trust`
```powershell
$env:DOCKER_CONTENT_TRUST=0
docker pull postgres:15.4-alpine
```

## Sau khi pull thành công, chạy tiếp:
```powershell
# Build và khởi động lab
cd e:\DT069\data\raw\Damn-Vulnerable-RESTaurant-API-Game
docker compose down --volumes
docker compose up -d --build

# Chờ API (mở trình duyệt kiểm tra)
Start-Process "http://127.0.0.1:8091/docs"

# Chạy thực nghiệm
cd e:\DT069
python scripts\02_run_experiments.py

# Tổng hợp kết quả
python scripts\03_aggregate.py

# Kiểm tra
python scripts\check_deliverables.py
```
