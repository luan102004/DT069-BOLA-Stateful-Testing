"""
DT069 — Lab Manager
Quản lý vòng đời Docker lab, đăng ký accounts, và ghi manifest.
"""

from __future__ import annotations

import hashlib
import json
import logging
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional

from dt069.lab.api_client import ApiClient, UserCredentials

logger = logging.getLogger(__name__)

# ── Default lab accounts (tạo trong lab) ─────────────────────────────────────

DEFAULT_ACCOUNTS: List[Dict] = [
    # Chef account (thường là preseeded trong repo)
    {
        "username": "chef_admin",
        "password": "chef_password_2024",
        "role": "Chef",
        "label": "chef",
        "extra": {
            "first_name": "Gordon",
            "last_name": "Ramsay",
            "phone_number": "0900000001",
        },
    },
    # Employee account
    {
        "username": "employee_alice",
        "password": "emp_pass_2024",
        "role": "Employee",
        "label": "employee",
        "extra": {
            "first_name": "Alice",
            "last_name": "Smith",
            "phone_number": "0900000002",
        },
    },
    # Customer A (victim)
    {
        "username": "customer_alice",
        "password": "cust_pass_2024",
        "role": "Customer",
        "label": "customer_a",
        "extra": {
            "first_name": "Alice",
            "last_name": "Customer",
            "phone_number": "0900000003",
        },
    },
    # Customer B (attacker — same role as A)
    {
        "username": "customer_bob",
        "password": "cust_pass_2025",
        "role": "Customer",
        "label": "customer_b",
        "extra": {
            "first_name": "Bob",
            "last_name": "Attacker",
            "phone_number": "0900000004",
        },
    },
    # Customer C (additional horizontal BOLA test)
    {
        "username": "customer_carol",
        "password": "cust_pass_2026",
        "role": "Customer",
        "label": "customer_c",
        "extra": {
            "first_name": "Carol",
            "last_name": "Victim",
            "phone_number": "0900000005",
        },
    },
]


class LabManager:
    """
    Quản lý toàn bộ vòng đời của lab:
    - Kiểm tra API availability
    - Đăng ký test accounts
    - Login và lưu tokens
    - Ghi manifest
    - Tải OpenAPI spec
    """

    def __init__(
        self,
        client: ApiClient,
        manifest_dir: Optional[Path] = None,
        data_dir: Optional[Path] = None,
    ) -> None:
        self.client = client
        self.manifest_dir = manifest_dir or Path("data/manifest")
        self.data_dir = data_dir or Path("data/raw")
        self._accounts: List[Dict] = []
        self._setup_done = False

    def wait_for_api(self, max_wait_seconds: int = 60, interval: int = 2) -> bool:
        """
        Đợi API sẵn sàng, retry theo interval.
        
        Returns:
            True nếu API available, False nếu timeout
        """
        logger.info("Waiting for API to be ready (max %ds)…", max_wait_seconds)
        deadline = time.monotonic() + max_wait_seconds
        while time.monotonic() < deadline:
            if self.client.healthcheck():
                logger.info("API is ready!")
                return True
            logger.debug("API not ready, retrying in %ds…", interval)
            time.sleep(interval)
        logger.error("API did not become ready within %ds", max_wait_seconds)
        return False

    def setup_accounts(self, accounts: Optional[List[Dict]] = None) -> Dict[str, str]:
        """
        Đăng ký và login tất cả test accounts.
        
        Returns:
            Dict mapping label → role
        """
        accounts = accounts or DEFAULT_ACCOUNTS
        results: Dict[str, str] = {}

        for acc in accounts:
            creds = UserCredentials(
                username=acc["username"],
                password=acc["password"],
                role=acc["role"],
                label=acc["label"],
            )
            # Try register (ignore if already exists)
            try:
                extra = acc.get("extra", {})
                register_payload = {
                    "username": creds.username,
                    "password": creds.password,
                    **extra,
                }
                resp = self.client.request(
                    "POST", "/auth/register", auth_label=None, json=register_payload
                )
                if resp.is_success:
                    logger.info("Registered account: %s (%s)", creds.label, creds.role)
                elif resp.status_code == 422:
                    logger.debug("Account %s already exists or validation error, proceeding to login", creds.label)
                else:
                    logger.warning(
                        "Register failed for %s: %d %s", creds.label, resp.status_code, resp.json_body
                    )
            except Exception as exc:
                logger.warning("Register error for %s: %s", creds.label, exc)

            # Login
            try:
                self.client.login(creds)
                results[creds.label] = creds.role
                self._accounts.append(acc)
            except Exception as exc:
                logger.error("Login failed for %s: %s", creds.label, exc)

        logger.info("Setup complete: %d accounts ready", len(results))
        return results

    def save_openapi_spec(self) -> Optional[Dict]:
        """Tải và lưu OpenAPI spec."""
        try:
            spec = self.client.get_openapi_spec()
            self.data_dir.mkdir(parents=True, exist_ok=True)
            out_file = self.data_dir / "openapi.json"
            out_file.write_text(json.dumps(spec, indent=2, ensure_ascii=False))
            logger.info("OpenAPI spec saved to %s", out_file)
            return spec
        except Exception as exc:
            logger.error("Cannot save OpenAPI spec: %s", exc)
            return None

    def write_manifest(
        self,
        repo_commit: str = "UNKNOWN",
        repo_clone_date: str = "UNKNOWN",
        extra: Optional[Dict] = None,
    ) -> Path:
        """Ghi manifest_generated.json với metadata đầy đủ."""
        self.manifest_dir.mkdir(parents=True, exist_ok=True)

        # Compute checksum của openapi.json nếu có
        openapi_path = self.data_dir / "openapi.json"
        openapi_sha256 = "NOT_COMPUTED"
        if openapi_path.exists():
            data = openapi_path.read_bytes()
            openapi_sha256 = hashlib.sha256(data).hexdigest()

        manifest = {
            "manifest_version": "1.0",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "repo_url": "https://github.com/theowni/Damn-Vulnerable-RESTaurant-API-Game",
            "repo_commit": repo_commit,
            "repo_clone_date": repo_clone_date,
            "license": "GPL-3.0",
            "api_base_url": self.client.base_url,
            "openapi_json_sha256": openapi_sha256,
            "test_accounts_count": len(self._accounts),
            "test_accounts": [
                {"label": a["label"], "role": a["role"]}
                for a in self._accounts
            ],
        }
        if extra:
            manifest.update(extra)

        out_file = self.manifest_dir / "manifest_generated.json"
        out_file.write_text(json.dumps(manifest, indent=2, ensure_ascii=False))
        logger.info("Manifest written to %s", out_file)
        return out_file

    def full_setup(
        self,
        accounts: Optional[List[Dict]] = None,
        repo_commit: str = "UNKNOWN",
        repo_clone_date: str = "UNKNOWN",
    ) -> bool:
        """
        Full lab setup sequence:
        1. Wait for API
        2. Setup accounts
        3. Save OpenAPI spec
        4. Write manifest
        
        Returns:
            True nếu thành công
        """
        if not self.wait_for_api():
            return False

        account_results = self.setup_accounts(accounts)
        if not account_results:
            logger.error("No accounts were set up successfully!")
            return False

        self.save_openapi_spec()
        self.write_manifest(
            repo_commit=repo_commit,
            repo_clone_date=repo_clone_date,
        )
        self._setup_done = True
        logger.info("Lab setup complete.")
        return True

    @property
    def is_ready(self) -> bool:
        return self._setup_done

    @staticmethod
    def get_repo_commit(repo_path: str = ".") -> str:
        """Lấy git commit hash hiện tại."""
        try:
            result = subprocess.run(
                ["git", "rev-parse", "HEAD"],
                cwd=repo_path,
                capture_output=True,
                text=True,
            )
            return result.stdout.strip()
        except Exception:
            return "UNKNOWN"
