#!/usr/bin/env bash
# Tải, ghi manifest và dựng lab Damn Vulnerable RESTaurant (chỉ chạy cục bộ).
set -euo pipefail
cd "$(dirname "$0")/.."
LAB=data/raw/Damn-Vulnerable-RESTaurant-API-Game
[ -d "$LAB" ] || git clone https://github.com/theowni/Damn-Vulnerable-RESTaurant-API-Game.git "$LAB"
git -C "$LAB" rev-parse HEAD | tee data/manifest/lab_commit.txt
date -u +%F | tee data/manifest/download_date.txt
(cd "$LAB" && git archive HEAD | sha256sum) | tee data/manifest/lab_archive.sha256
# Khởi động theo hướng dẫn của repo (Ethical Hackers approach). Cần Docker + Docker Compose V2.
(cd "$LAB" && ./start_app.sh)
# TODO: chờ API sẵn sàng rồi lưu schema OpenAPI (FastAPI) để dùng cho Schemathesis
curl -fsS http://localhost:8091/openapi.json -o data/raw/openapi.json
sha256sum data/raw/openapi.json | tee data/manifest/openapi.sha256
# Dừng lab: (cd "$LAB" && ./stop_app.sh)
