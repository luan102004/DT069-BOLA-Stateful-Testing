# scripts/00_setup_lab.ps1 — Phiên bản Windows (PowerShell) của 00_setup_lab.sh
# Chạy: powershell -ExecutionPolicy Bypass -File scripts\00_setup_lab.ps1
# Yêu cầu: Git, Docker Desktop đang chạy

$ErrorActionPreference = "Stop"
$ROOT = Split-Path -Parent $PSScriptRoot
Set-Location $ROOT

$LAB = "data\raw\Damn-Vulnerable-RESTaurant-API-Game"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host " DT069 — Setup Lab (Windows PowerShell)" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

# 1. Clone hoặc cập nhật repo
if (-Not (Test-Path $LAB)) {
    Write-Host "[1/6] Cloning DVR API repo..." -ForegroundColor Yellow
    git clone https://github.com/theowni/Damn-Vulnerable-RESTaurant-API-Game.git $LAB
} else {
    Write-Host "[1/6] Repo da ton tai: $LAB" -ForegroundColor Green
}

# 2. Ghi commit hash vào manifest
Write-Host "[2/6] Ghi lab_commit.txt..." -ForegroundColor Yellow
$commit = git -C $LAB rev-parse HEAD
$commit | Out-File -FilePath "data\manifest\lab_commit.txt" -Encoding utf8 -NoNewline
Write-Host "    Commit: $commit" -ForegroundColor Green

# 3. Ghi ngày tải
Write-Host "[3/6] Ghi download_date.txt..." -ForegroundColor Yellow
(Get-Date -Format "yyyy-MM-dd") | Out-File -FilePath "data\manifest\download_date.txt" -Encoding utf8 -NoNewline

# 4. Tính SHA256 của thư mục lab (zip tạm)
Write-Host "[4/6] Tinh SHA256 lab archive..." -ForegroundColor Yellow
$tmpZip = [System.IO.Path]::GetTempFileName() + ".zip"
Compress-Archive -Path $LAB -DestinationPath $tmpZip -Force
$sha = (Get-FileHash -Path $tmpZip -Algorithm SHA256).Hash.ToLower()
"$sha  lab_archive.zip" | Out-File -FilePath "data\manifest\lab_archive.sha256" -Encoding utf8 -NoNewline
Remove-Item $tmpZip -Force
Write-Host "    SHA256: $sha" -ForegroundColor Green

# 5. Khởi động Docker lab
Write-Host "[5/6] Khoi dong Docker lab..." -ForegroundColor Yellow
Write-Host "    Kiem tra Docker co san sang..." -ForegroundColor Gray
$dockerOk = $false
try {
    docker info 2>&1 | Out-Null
    $dockerOk = $true
} catch {
    Write-Host "    [!] Docker chua chay. Mo Docker Desktop truoc." -ForegroundColor Red
}

if ($dockerOk) {
    Push-Location $LAB
    # DVR API dùng start_app.sh — trên Windows dùng docker compose trực tiếp
    if (Test-Path "docker-compose.yml") {
        docker compose down --volumes 2>&1 | Out-Null
        docker compose up -d
        Write-Host "    Docker compose up -d: OK" -ForegroundColor Green
    } elseif (Test-Path "docker-compose.yaml") {
        docker compose down --volumes 2>&1 | Out-Null
        docker compose up -d
        Write-Host "    Docker compose up -d: OK" -ForegroundColor Green
    } else {
        Write-Host "    [!] Khong tim thay docker-compose.yml trong $LAB" -ForegroundColor Red
        Write-Host "    Thu chay: cd $LAB; docker compose up -d" -ForegroundColor Gray
    }
    Pop-Location

    # Chờ API sẵn sàng (tối đa 60 giây)
    Write-Host "    Cho API san sang (toi da 60 giay)..." -ForegroundColor Gray
    $ready = $false
    for ($t = 0; $t -lt 60; $t++) {
        try {
            $r = Invoke-WebRequest -Uri "http://127.0.0.1:8091/healthcheck" -UseBasicParsing -TimeoutSec 2
            if ($r.StatusCode -eq 200) { $ready = $true; break }
        } catch {}
        Start-Sleep 2
    }

    if ($ready) {
        Write-Host "    [OK] API san sang tai http://127.0.0.1:8091" -ForegroundColor Green

        # 6. Lưu OpenAPI spec
        Write-Host "[6/6] Luu OpenAPI spec..." -ForegroundColor Yellow
        $openapi = Invoke-RestMethod -Uri "http://127.0.0.1:8091/openapi.json" -UseBasicParsing
        $openapi | ConvertTo-Json -Depth 20 | Out-File -FilePath "data\raw\openapi.json" -Encoding utf8
        $opSha = (Get-FileHash -Path "data\raw\openapi.json" -Algorithm SHA256).Hash.ToLower()
        "$opSha  openapi.json" | Out-File -FilePath "data\manifest\openapi.sha256" -Encoding utf8 -NoNewline
        Write-Host "    Saved: data\raw\openapi.json" -ForegroundColor Green
    } else {
        Write-Host "    [!] API chua san sang sau 60s. Kiem tra Docker." -ForegroundColor Red
        Write-Host "    Mo trinh duyet: http://127.0.0.1:8091/docs" -ForegroundColor Gray
    }
} else {
    Write-Host "[!] Bo qua buoc Docker. Chay tay: cd $LAB; docker compose up -d" -ForegroundColor Red
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host " Setup hoan tat!" -ForegroundColor Green
Write-Host " Tiep theo: powershell -File scripts\02_run_experiments.ps1" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
