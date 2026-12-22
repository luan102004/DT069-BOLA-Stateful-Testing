"""
DT069 — Schemathesis Stateless Baseline
Chạy Schemathesis không trạng thái (stateless) trên DVR API.
Đây là baseline để so sánh với stateful approach của DT069.

Schemathesis stateless:
- Đọc OpenAPI spec
- Sinh random test cases cho từng endpoint
- Không maintain state giữa requests
- Không biết object IDs thật từ trước
"""

from __future__ import annotations

import json
import logging
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


@dataclass
class BaselineConfig:
    """Cấu hình cho Schemathesis baseline run."""
    api_url: str = "http://127.0.0.1:8091"
    schema_path: Optional[str] = None  # Nếu None, dùng API URL
    seed: int = 42
    max_examples: int = 50
    timeout: int = 60
    output_dir: Path = Path("experiments/results")
    run_id: str = ""

    def __post_init__(self) -> None:
        if not self.run_id:
            self.run_id = f"baseline_seed{self.seed}"


@dataclass
class BaselineResult:
    """Kết quả của một Schemathesis baseline run."""
    run_id: str
    seed: int
    start_time: float
    end_time: float
    total_requests: int = 0
    unique_endpoints_tested: int = 0
    auth_errors: int = 0           # 401/403 responses
    server_errors: int = 0         # 5xx responses
    schema_violations: int = 0     # Schemathesis schema violations
    path_coverage_pct: float = 0.0
    raw_output: str = ""
    raw_json: Optional[Dict] = None
    error: Optional[str] = None

    @property
    def elapsed_seconds(self) -> float:
        return self.end_time - self.start_time

    @property
    def is_success(self) -> bool:
        return self.error is None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "run_id": self.run_id,
            "seed": self.seed,
            "elapsed_seconds": self.elapsed_seconds,
            "total_requests": self.total_requests,
            "unique_endpoints_tested": self.unique_endpoints_tested,
            "auth_errors": self.auth_errors,
            "server_errors": self.server_errors,
            "schema_violations": self.schema_violations,
            "path_coverage_pct": self.path_coverage_pct,
            "error": self.error,
        }


class SchemathesisBaseline:
    """
    Wrapper để chạy Schemathesis stateless testing.
    
    Schemathesis được chạy qua subprocess để isolated môi trường.
    Kết quả được parse và saved.
    """

    def __init__(
        self,
        api_url: str = "http://127.0.0.1:8091",
        output_dir: Path = Path("experiments/results"),
    ) -> None:
        self.api_url = api_url
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def _build_command(self, config: BaselineConfig) -> List[str]:
        """Xây dựng command cho Schemathesis CLI."""
        schema_url = f"{self.api_url}/openapi.json"
        report_file = self.output_dir / f"{config.run_id}_schemathesis.json"

        cmd = [
            "python", "-m", "schemathesis", "run",
            schema_url,
            "--seed", str(config.seed),
            "--max-examples", str(config.max_examples),
            "--timeout", str(config.timeout),
            "--report", str(report_file),
            "--output-truncate-errors", "false",
            # Basic auth for login
            "--header", f"X-DT069-Run: {config.run_id}",
        ]
        return cmd

    def _build_python_runner_command(self, config: BaselineConfig) -> str:
        """Alternative: Python API để chạy Schemathesis."""
        return f"""
import schemathesis
import json
from pathlib import Path

schema = schemathesis.from_uri("{self.api_url}/openapi.json", base_url="{self.api_url}")
results = []
with schema.open() as case:
    for endpoint in schema.get_all_endpoints():
        results.append(str(endpoint))
print(json.dumps({{"endpoints": results}}))
"""

    def run(self, config: Optional[BaselineConfig] = None) -> BaselineResult:
        """
        Chạy Schemathesis baseline.
        
        Returns:
            BaselineResult với thống kê đầy đủ
        """
        if config is None:
            config = BaselineConfig(api_url=self.api_url)

        start_time = time.monotonic()
        report_file = self.output_dir / f"{config.run_id}_schemathesis.json"

        try:
            cmd = self._build_command(config)
            logger.info("Running Schemathesis baseline: seed=%d, max_examples=%d", config.seed, config.max_examples)
            logger.debug("Command: %s", " ".join(cmd))

            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=config.timeout + 30,  # Extra buffer
            )
            end_time = time.monotonic()

            # Parse output
            result = self._parse_output(
                run_id=config.run_id,
                seed=config.seed,
                start_time=start_time,
                end_time=end_time,
                stdout=proc.stdout,
                stderr=proc.stderr,
                returncode=proc.returncode,
                report_file=report_file,
            )

            # Save result
            result_file = self.output_dir / f"{config.run_id}_result.json"
            result_file.write_text(
                json.dumps(result.to_dict(), indent=2, ensure_ascii=False)
            )
            logger.info("Baseline result saved: %s", result_file)
            return result

        except subprocess.TimeoutExpired:
            end_time = time.monotonic()
            logger.error("Schemathesis timed out after %ds", config.timeout)
            return BaselineResult(
                run_id=config.run_id,
                seed=config.seed,
                start_time=start_time,
                end_time=end_time,
                error=f"Timeout after {config.timeout}s",
            )
        except FileNotFoundError:
            end_time = time.monotonic()
            logger.error("Schemathesis not found. Install with: pip install schemathesis")
            return BaselineResult(
                run_id=config.run_id,
                seed=config.seed,
                start_time=start_time,
                end_time=end_time,
                error="schemathesis not installed",
            )
        except Exception as exc:
            end_time = time.monotonic()
            logger.error("Baseline run failed: %s", exc)
            return BaselineResult(
                run_id=config.run_id,
                seed=config.seed,
                start_time=start_time,
                end_time=end_time,
                error=str(exc),
            )

    def _parse_output(
        self,
        run_id: str,
        seed: int,
        start_time: float,
        end_time: float,
        stdout: str,
        stderr: str,
        returncode: int,
        report_file: Path,
    ) -> BaselineResult:
        """Parse Schemathesis output để extract metrics."""
        result = BaselineResult(
            run_id=run_id,
            seed=seed,
            start_time=start_time,
            end_time=end_time,
            raw_output=stdout[:5000] if stdout else "",
        )

        # Parse từ report JSON nếu có
        if report_file.exists():
            try:
                raw = json.loads(report_file.read_text())
                result.raw_json = raw
                # Parse Schemathesis report format
                result.total_requests = raw.get("total_requests", 0)
                result.schema_violations = raw.get("total_failures", 0)
            except Exception:
                pass

        # Parse từ stdout text
        for line in (stdout or "").splitlines():
            if "requests" in line.lower():
                # Try to extract request count
                import re
                m = re.search(r"(\d+)\s+requests?", line, re.IGNORECASE)
                if m and result.total_requests == 0:
                    result.total_requests = int(m.group(1))
            if "401" in line or "403" in line:
                result.auth_errors += 1
            if "500" in line or "502" in line:
                result.server_errors += 1

        if returncode != 0 and not result.error:
            # Non-zero return usually means test failures found (not necessarily error)
            logger.debug("Schemathesis returned code %d (may have found issues)", returncode)

        return result

    def run_multiple_seeds(self, seeds: List[int]) -> List[BaselineResult]:
        """Chạy baseline với nhiều seeds."""
        results = []
        for seed in seeds:
            config = BaselineConfig(
                api_url=self.api_url,
                seed=seed,
                output_dir=self.output_dir,
                run_id=f"baseline_seed{seed}",
            )
            result = self.run(config)
            results.append(result)
        return results
