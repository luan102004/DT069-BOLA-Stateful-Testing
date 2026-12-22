#!/usr/bin/env python3
"""
DT069 — Cross-platform Lab Setup (thay thế 00_setup_lab.sh)
Chạy trên Windows/Linux/macOS không cần bash.

Usage: python scripts/setup_lab.py
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen
from urllib.error import URLError


PROJECT_ROOT = Path(__file__).resolve().parent.parent
LAB_DIR = PROJECT_ROOT / "data" / "raw" / "Damn-Vulnerable-RESTaurant-API-Game"
MANIFEST_DIR = PROJECT_ROOT / "data" / "manifest"
RAW_DIR = PROJECT_ROOT / "data" / "raw"
API_URL = "http://127.0.0.1:8091"


def run_cmd(cmd: list[str], cwd: str = None) -> str:
    """Run a command and return output."""
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd)
    if result.returncode != 0:
        print(f"  [WARN] Command failed: {' '.join(cmd)}")
        print(f"         stderr: {result.stderr[:200]}")
    return result.stdout.strip()


def step_clone_repo() -> None:
    """Clone DVR repo nếu chưa có."""
    print("[1/5] Checking DVR repo...")
    if LAB_DIR.exists():
        print(f"      Repo already exists at {LAB_DIR}")
    else:
        print("      Cloning repo...")
        RAW_DIR.mkdir(parents=True, exist_ok=True)
        run_cmd([
            "git", "clone",
            "https://github.com/theowni/Damn-Vulnerable-RESTaurant-API-Game.git",
            str(LAB_DIR),
        ])
        if LAB_DIR.exists():
            print(f"      ✓ Cloned to {LAB_DIR}")
        else:
            print("      ✗ Clone failed! Check git and network.")
            return


def step_record_manifest() -> None:
    """Ghi commit hash, date, checksum."""
    print("[2/5] Recording manifest...")
    MANIFEST_DIR.mkdir(parents=True, exist_ok=True)

    commit = "UNKNOWN"
    if LAB_DIR.exists():
        commit = run_cmd(["git", "rev-parse", "HEAD"], cwd=str(LAB_DIR))

    clone_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    manifest = {
        "manifest_version": "1.0",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "repo_url": "https://github.com/theowni/Damn-Vulnerable-RESTaurant-API-Game",
        "repo_commit": commit,
        "repo_clone_date": clone_date,
        "license": "GPL-3.0",
        "api_base_url": API_URL,
    }

    out = MANIFEST_DIR / "manifest_generated.json"
    out.write_text(json.dumps(manifest, indent=2, ensure_ascii=False))
    print(f"      ✓ Manifest: {out}")
    print(f"      Commit: {commit[:12]}...")


def step_start_docker() -> None:
    """Start Docker containers."""
    print("[3/5] Starting Docker containers...")
    if not LAB_DIR.exists():
        print("      ✗ Repo not cloned. Cannot start Docker.")
        return

    # Check Docker available
    docker_ok = run_cmd(["docker", "--version"])
    if not docker_ok:
        print("      ✗ Docker not found. Install Docker Desktop first.")
        print("      → https://docs.docker.com/desktop/install/windows-install/")
        return

    # Try docker compose
    print("      Running docker compose up...")
    result = subprocess.run(
        ["docker", "compose", "up", "-d"],
        cwd=str(LAB_DIR),
        capture_output=True,
        text=True,
    )
    if result.returncode == 0:
        print("      ✓ Docker containers started.")
    else:
        print(f"      ✗ Docker compose failed: {result.stderr[:200]}")
        print("      Trying docker-compose (legacy)...")
        result2 = subprocess.run(
            ["docker-compose", "up", "-d"],
            cwd=str(LAB_DIR),
            capture_output=True,
            text=True,
        )
        if result2.returncode == 0:
            print("      ✓ Docker containers started (legacy compose).")
        else:
            print("      ✗ Docker compose failed. Start manually:")
            print(f"         cd {LAB_DIR}")
            print("         docker compose up -d")


def step_wait_api() -> None:
    """Đợi API sẵn sàng."""
    print("[4/5] Waiting for API...")
    max_wait = 60
    interval = 3
    deadline = time.monotonic() + max_wait

    while time.monotonic() < deadline:
        try:
            resp = urlopen(f"{API_URL}/healthcheck", timeout=3)
            if resp.status == 200:
                print(f"      ✓ API ready at {API_URL}")
                return
        except Exception:
            pass
        remaining = int(deadline - time.monotonic())
        print(f"      Waiting... ({remaining}s remaining)")
        time.sleep(interval)

    print(f"      ⚠ API not responding after {max_wait}s.")
    print(f"      If Docker is starting, wait and run this script again.")


def step_save_openapi() -> None:
    """Tải OpenAPI spec."""
    print("[5/5] Fetching OpenAPI spec...")
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    try:
        resp = urlopen(f"{API_URL}/openapi.json", timeout=10)
        data = resp.read()
        out = RAW_DIR / "openapi.json"
        out.write_bytes(data)
        sha = hashlib.sha256(data).hexdigest()
        print(f"      ✓ Saved: {out} ({len(data)} bytes)")
        print(f"      SHA-256: {sha[:16]}...")

        # Update manifest
        manifest_file = MANIFEST_DIR / "manifest_generated.json"
        if manifest_file.exists():
            manifest = json.loads(manifest_file.read_text())
            manifest["openapi_json_sha256"] = sha
            manifest_file.write_text(json.dumps(manifest, indent=2))
    except Exception as e:
        print(f"      ✗ Cannot fetch OpenAPI spec: {e}")
        print("      API may not be running yet.")


def main() -> None:
    print("=" * 50)
    print(" DT069 — Lab Setup (Cross-platform)")
    print("=" * 50)
    print()

    step_clone_repo()
    step_record_manifest()
    step_start_docker()
    step_wait_api()
    step_save_openapi()

    print()
    print("=" * 50)
    print(" Setup complete!")
    print(f" API URL: {API_URL}")
    print(" Next: python scripts/run_all.py")
    print("=" * 50)


if __name__ == "__main__":
    main()
