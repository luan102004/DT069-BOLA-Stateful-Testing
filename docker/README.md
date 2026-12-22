# Docker
Lab dùng Dockerfile và docker-compose.yml có sẵn trong repo gốc (theowni/Damn-Vulnerable-RESTaurant-API-Game),
được clone vào data/raw/ bởi scripts/00_setup_lab.sh. Không tự viết lại compose cho lab.
Nếu cần chạy công cụ của nhóm trong container, đặt Dockerfile/compose của nhóm ở thư mục này.
Yêu cầu: Docker và Docker Compose V2. API mặc định: http://localhost:8091 (Swagger /docs, Redoc /redoc).
Chỉ chạy cục bộ, không đưa lên máy chủ công khai.
